#!/usr/bin/env python3
"""Check dates of fetched news"""

import sys
import json
from datetime import datetime

sys.path.insert(0, 'src')
from news_fetcher import NewsFetcher

# Load config
with open('config.json', 'r') as f:
    config = json.load(f)

# Create fetcher
fetcher = NewsFetcher(config)

print("=" * 70)
print("Checking News Article Dates")
print("=" * 70)
print(f"Today: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
print("=" * 70)

# Fetch articles
articles = fetcher.get_viral_news(num_articles=10)

if articles:
    print(f"\nFound {len(articles)} articles:\n")
    for i, article in enumerate(articles, 1):
        published = article.get('publishedAt', 'Unknown')

        # Parse date
        if published != 'Unknown':
            try:
                pub_date = datetime.fromisoformat(published.replace('Z', '+00:00'))
                days_ago = (datetime.now(pub_date.tzinfo) - pub_date).days
                date_str = f"{pub_date.strftime('%Y-%m-%d %H:%M')} ({days_ago} days ago)"
            except:
                date_str = published
        else:
            date_str = 'Unknown'

        print(f"{i}. [{article.get('category', 'N/A').upper()}]")
        print(f"   Title: {article['title'][:60]}...")
        print(f"   Published: {date_str}")
        print(f"   Source: {article['source']['name']}")
        print()
else:
    print("\nNo articles found!")

print("=" * 70)
