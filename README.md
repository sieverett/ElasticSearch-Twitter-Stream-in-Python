# Elasticsearch Twitter/X Stream in Python

Stream tweets from the [X (Twitter) API v2](https://developer.x.com/en/docs/twitter-api) filtered stream and index them into [Elasticsearch](https://www.elastic.co/elasticsearch) for search and analysis.

## Prerequisites

- **Python 3.9+**
- **Elasticsearch 8.x** running locally (or remotely)
- **X Developer account** with a project that has a **Bearer Token** (see [X Developer Portal](https://developer.x.com/en/portal/dashboard))

## Setup

1. **Install Elasticsearch**

   Download from <https://www.elastic.co/downloads/elasticsearch>, extract, and start it:

   ```bash
   cd elasticsearch-<version>/bin
   ./elasticsearch          # Linux / macOS
   elasticsearch.bat        # Windows
   ```

   Verify at <http://localhost:9200>.

2. **Install Python dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure credentials**

   Copy the example env file and fill in your tokens:

   ```bash
   cp .env.example .env
   ```

   Edit `.env`:

   ```
   TWITTER_BEARER_TOKEN=your_bearer_token_here
   ES_HOST=http://localhost:9200
   ES_API_KEY=              # optional, for authenticated ES clusters
   ```

## Usage

### Stream tweets

```bash
python load.py <keyword>
```

This connects to the X API v2 filtered stream, matches tweets containing `<keyword>`, and indexes them into the `tweets` Elasticsearch index. Press **Ctrl+C** to stop.

### Fetch tweets

```bash
python fetch.py <keyword> [--size N]
```

Queries the `tweets` index for all documents matching the keyword. Results are sorted newest-first. Use `--size` to control how many results are returned (default 100).

## Project Structure

```
load.py            – Stream & index tweets
fetch.py           – Query & display indexed tweets
requirements.txt   – Python dependencies
.env.example       – Template for environment variables
.gitignore         – Git ignore rules
```

## How It Works

1. **`load.py`** uses Tweepy's `StreamingClient` (Twitter API v2) to open a real-time filtered stream. A `StreamRule` is created for the provided keyword. Each incoming tweet is indexed into Elasticsearch using the `elasticsearch-py` 8.x client.

2. **`fetch.py`** queries the same Elasticsearch index with a `match` query on the `keyword` field and prints results sorted by date descending.
