# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Reddit Digest Bot is a single-file Python script that fetches posts from configured subreddits via the Reddit API (PRAW) and produces a dated markdown digest file. It is read-only — it never writes to Reddit.

## Setup

```bash
pip install -r requirements.txt
cp config.example.yaml config.yaml   # then fill in Reddit API credentials
python digest.py
```

`config.yaml` is gitignored. Credentials come from a [Reddit app](https://www.reddit.com/prefs/apps) (script type). The `digest/` output directory is also gitignored.

## Running

```bash
python digest.py
```

Produces `digest/YYYY-MM-DD.md`. The script runs once and exits — there is no built-in scheduler. Use cron or systemd to call it on a schedule (the `schedule.interval_hours` config key is present but not yet implemented).

## No Tests or Linting

There is no test suite, no linter, and no CI configuration in this repository.

## Architecture

All logic lives in `digest.py`. The execution flow is linear:

1. `load_config()` reads `config.yaml`
2. `init_reddit()` creates a PRAW `Reddit` read-only client
3. `main()` iterates subreddits, calling `fetch_posts()` for each
4. `fetch_posts()` pulls both `hot` and `new` listings, deduplicates by post ID, and drops posts below `filters.min_score`
5. `score_post()` ranks posts: `(upvote_ratio × score) + (num_comments × 2)`
6. `fetch_comments()` grabs the top N comments (truncated to 500 chars each)
7. `generate_digest()` writes the sorted, formatted markdown file to `digest/`

## Configuration Schema

| Key | Purpose |
|-----|---------|
| `reddit.client_id/secret/user_agent` | PRAW auth |
| `subreddits` | List of subreddit names to fetch |
| `filters.min_score` | Minimum post score to include |
| `filters.max_posts_per_subreddit` | Cap per subreddit fetch |
| `filters.max_comments_per_post` | Top comments to include per post |
| `schedule.interval_hours` | Defined but unused — for future scheduler |
