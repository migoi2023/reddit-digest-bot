#!/usr/bin/env python3
"""
Reddit Digest Bot — Personal, read-only, low-volume script.
Aggregates posts and comments from multiple subreddits into daily summaries.
"""

import os
import sys
import yaml
import json
from datetime import datetime, timezone
from pathlib import Path

try:
    import praw
except ImportError:
    print("Error: praw not installed. Run: pip install praw pyyaml")
    sys.exit(1)


def load_config(path="config.yaml"):
    """Load configuration from YAML file."""
    if not os.path.exists(path):
        print(f"Config file not found: {path}")
        print("Copy config.example.yaml to config.yaml and fill in your credentials.")
        sys.exit(1)

    with open(path) as f:
        return yaml.safe_load(f)


def init_reddit(config):
    """Initialize Reddit API client."""
    rc = config["reddit"]
    return praw.Reddit(
        client_id=rc["client_id"],
        client_secret=rc["client_secret"],
        user_agent=rc["user_agent"],
    )


def fetch_posts(reddit, subreddit_name, config):
    """Fetch hot and new posts from a subreddit."""
    subreddit = reddit.subreddit(subreddit_name)
    posts = []
    seen_ids = set()
    max_posts = config["filters"]["max_posts_per_subreddit"]

    for post in subreddit.hot(limit=max_posts):
        if post.id not in seen_ids and post.score >= config["filters"]["min_score"]:
            posts.append(post)
            seen_ids.add(post.id)

    for post in subreddit.new(limit=max_posts):
        if post.id not in seen_ids and post.score >= config["filters"]["min_score"]:
            posts.append(post)
            seen_ids.add(post.id)

    return posts


def fetch_comments(post, max_comments=5):
    """Fetch top comments from a post."""
    post.comments.replace_more(limit=0)
    comments = []
    for comment in post.comments[:max_comments]:
        if comment.score > 5 and comment.body:
            comments.append({
                "author": str(comment.author) if comment.author else "[deleted]",
                "score": comment.score,
                "body": comment.body[:500],
            })
    return comments


def score_post(post):
    """Calculate relevance score for a post."""
    return (post.upvote_ratio * post.score) + (post.num_comments * 2)


def generate_digest(all_posts, config):
    """Generate markdown digest from collected posts."""
    now = datetime.now(timezone.utc)
    digest_path = Path(f"digest/{now.strftime('%Y-%m-%d')}.md")
    digest_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# Reddit Digest — {now.strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        f"*Aggregated from {len(config['subreddits'])} subreddits*",
        "",
        "---",
        "",
    ]

    # Sort by score descending
    all_posts.sort(key=lambda p: score_post(p), reverse=True)

    for i, post in enumerate(all_posts, 1):
        max_comments = config["filters"]["max_comments_per_post"]
        comments = fetch_comments(post, max_comments)
        flair = post.link_flair_text or ""
        flair_tag = f" [{flair}]" if flair else ""

        lines.extend([
            f"## {i}. {post.title}{flair_tag}",
            "",
            f"- **Subreddit:** r/{post.subreddit.display_name}",
            f"- **Score:** {post.score} (↑{int(post.upvote_ratio * 100)}%)",
            f"- **Comments:** {post.num_comments}",
            f"- **Author:** u/{post.author}" if post.author else "- **Author:** [deleted]",
            f"- **Link:** <https://reddit.com{post.permalink}>",
            "",
        ])

        if post.selftext:
            # Truncate long selftext
            text = post.selftext[:300]
            lines.append(f"> {text.replace(chr(10), chr(10)+'> ')}")
            lines.append("")

        if comments:
            lines.append("**Top comments:**")
            for c in comments:
                lines.append(f"- u/{c['author']} (+{c['score']}): _{c['body']}_")
            lines.append("")

        lines.append("---")
        lines.append("")

    with open(digest_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"✅ Digest saved to {digest_path}")
    return digest_path


def main():
    config = load_config()
    reddit = init_reddit(config)

    print(f"🚀 Starting digest run at {datetime.now(timezone.utc).isoformat()}")
    all_posts = []

    for sub in config["subreddits"]:
        print(f"  📥 Fetching r/{sub}...")
        try:
            posts = fetch_posts(reddit, sub, config)
            all_posts.extend(posts)
            print(f"     → {len(posts)} posts collected")
        except Exception as e:
            print(f"     ❌ Error: {e}")

    print(f"\n📊 Total: {len(all_posts)} posts from {len(config['subreddits'])} subreddits")
    digest_path = generate_digest(all_posts, config)
    print(f"✅ Done at {datetime.now(timezone.utc).isoformat()}")


if __name__ == "__main__":
    main()
