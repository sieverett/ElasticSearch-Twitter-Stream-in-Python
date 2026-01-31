"""
Stream tweets from the X (Twitter) API v2 filtered stream and index them into Elasticsearch.

Usage:
    python load.py <keyword>

Requires a Bearer Token from the X Developer Portal and a running Elasticsearch instance.
Configuration is read from a .env file (see .env.example).
"""

import os
import sys
from datetime import datetime, timezone

import tweepy
from dotenv import load_dotenv
from elasticsearch import Elasticsearch

load_dotenv()

BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")
ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
ES_API_KEY = os.getenv("ES_API_KEY", "")
ES_INDEX = "tweets"


def get_es_client() -> Elasticsearch:
    """Return an Elasticsearch client, using an API key when provided."""
    if ES_API_KEY:
        return Elasticsearch(ES_HOST, api_key=ES_API_KEY)
    return Elasticsearch(ES_HOST)


def ensure_index(es: Elasticsearch) -> None:
    """Create the tweets index with an explicit mapping if it doesn't exist."""
    if not es.indices.exists(index=ES_INDEX):
        es.indices.create(
            index=ES_INDEX,
            mappings={
                "properties": {
                    "created_at": {"type": "date"},
                    "author_id": {"type": "keyword"},
                    "username": {"type": "keyword"},
                    "name": {"type": "text"},
                    "text": {"type": "text"},
                    "keyword": {"type": "keyword"},
                }
            },
        )
        print(f"Created index '{ES_INDEX}'")


class TweetStreamer(tweepy.StreamingClient):
    """Custom StreamingClient that indexes each matching tweet into Elasticsearch."""

    def __init__(self, bearer_token: str, es: Elasticsearch, keyword: str, **kwargs):
        super().__init__(bearer_token, **kwargs)
        self.es = es
        self.keyword = keyword

    def on_tweet(self, tweet: tweepy.Tweet) -> None:
        doc = {
            "created_at": tweet.created_at.isoformat() if tweet.created_at else datetime.now(timezone.utc).isoformat(),
            "author_id": tweet.author_id,
            "text": tweet.text,
            "keyword": self.keyword,
        }
        self.es.index(index=ES_INDEX, document=doc)
        print(f"[+] Indexed tweet {tweet.id} for keyword '{self.keyword}'")

    def on_includes(self, includes: dict) -> None:
        pass  # Could be extended to store user profile data, media, etc.

    def on_errors(self, errors: list) -> None:
        for error in errors:
            print(f"[!] Stream error: {error}")

    def on_connection_error(self) -> None:
        print("[!] Connection error – reconnecting …")

    def on_request_error(self, status_code: int) -> None:
        print(f"[!] Request error (HTTP {status_code})")
        if status_code == 429:
            print("    Rate limited. The client will back off automatically.")


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python load.py <keyword>")
        sys.exit(1)

    keyword = sys.argv[1]

    if not BEARER_TOKEN:
        print("Error: TWITTER_BEARER_TOKEN is not set. See .env.example.")
        sys.exit(1)

    es = get_es_client()
    ensure_index(es)

    streamer = TweetStreamer(BEARER_TOKEN, es, keyword)

    # Remove any old rules so we start fresh
    existing_rules = streamer.get_rules()
    if existing_rules.data:
        rule_ids = [rule.id for rule in existing_rules.data]
        streamer.delete_rules(rule_ids)
        print(f"Deleted {len(rule_ids)} existing rule(s)")

    # Add a rule for the requested keyword (matches tweets containing the keyword)
    streamer.add_rules(tweepy.StreamRule(keyword))
    print(f"Streaming tweets matching '{keyword}' — press Ctrl+C to stop.\n")

    try:
        streamer.filter(
            tweet_fields=["created_at", "author_id", "text"],
        )
    except KeyboardInterrupt:
        print("\nStream stopped.")
        streamer.disconnect()


if __name__ == "__main__":
    main()
