"""
Query the Elasticsearch 'tweets' index for tweets matching a keyword.

Usage:
    python fetch.py <keyword> [--size N]

Configuration is read from a .env file (see .env.example).
"""

import os
import sys

from dotenv import load_dotenv
from elasticsearch import Elasticsearch

load_dotenv()

ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
ES_API_KEY = os.getenv("ES_API_KEY", "")
ES_INDEX = "tweets"


def get_es_client() -> Elasticsearch:
    if ES_API_KEY:
        return Elasticsearch(ES_HOST, api_key=ES_API_KEY)
    return Elasticsearch(ES_HOST)


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python fetch.py <keyword> [--size N]")
        sys.exit(1)

    keyword = sys.argv[1]
    size = 100
    if "--size" in sys.argv:
        idx = sys.argv.index("--size")
        size = int(sys.argv[idx + 1])

    es = get_es_client()

    resp = es.search(
        index=ES_INDEX,
        query={"match": {"keyword": keyword}},
        size=size,
        sort=[{"created_at": {"order": "desc"}}],
    )

    total = resp["hits"]["total"]["value"]
    hits = resp["hits"]["hits"]

    print(f"{total} tweet(s) found for '{keyword}' (showing {len(hits)}):\n")

    for hit in hits:
        src = hit["_source"]
        print(f"  Author ID : {src.get('author_id', 'N/A')}")
        print(f"  Keyword   : {src.get('keyword')}")
        print(f"  Tweet     : {src.get('text')}")
        print(f"  Date      : {src.get('created_at', 'N/A')}")
        print()


if __name__ == "__main__":
    main()
