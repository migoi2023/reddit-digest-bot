# Reddit Digest Bot

A personal, read-only Python script that aggregates posts and comments from multiple subreddits into a daily summary digest.

## Features

- Fetches hot and new posts from configurable subreddits
- Extracts top comments from high-scoring posts
- Filters and deduplicates content
- Generates organized markdown digest
- Read-only — never posts, comments, or votes

## Requirements

- Python 3.8+
- Reddit API credentials (client_id + client_secret)

## Installation

```bash
git clone https://github.com/migoi2023/reddit-digest-bot.git
cd reddit-digest-bot
pip install -r requirements.txt
```

## Configuration

Edit `config.yaml`:

```yaml
reddit:
  client_id: "YOUR_CLIENT_ID"
  client_secret: "YOUR_CLIENT_SECRET"
  user_agent: "RedditDigestBot/1.0 (by YOUR_USERNAME)"

subreddits:
  - python
  - programming
  - rust
  - ExperiencedDevs
  - startups
  - SaaS

schedule:
  interval_hours: 6

filters:
  min_score: 50
  max_posts_per_subreddit: 25
  max_comments_per_post: 5
```

## Usage

```bash
python digest.py
```

## Output

Generates `digest/YYYY-MM-DD.md` with organized post summaries.

## License

MIT
