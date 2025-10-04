#!/usr/bin/env python3
"""Check how many news articles are available in last 2 days"""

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
print("CHECKING AVAILABLE NEWS IN LAST 2 DAYS")
print("=" * 70)

total_articles = 0
total_with_images = 0

for category in config['newsapi']['categories'].keys():
    print(f"\n📰 Category: {category.upper()}")
    print("-" * 70)

    # Fetch raw articles
    articles = fetcher.fetch_news(category, days_back=2)
    print(f"   Total fetched: {len(articles)}")

    # Filter articles with images
    filtered = fetcher.filter_articles(articles)
    print(f"   With images: {len(filtered)}")

    total_articles += len(articles)
    total_with_images += len(filtered)

    # Show first 3 articles
    if filtered:
        print(f"\n   Sample articles:")
        for i, article in enumerate(filtered[:3], 1):
            title = article['title'][:80]
            desc = article.get('description', 'No description')[:80] if article.get('description') else 'No description'
            pub_date = article.get('publishedAt', 'Unknown')[:10]

            print(f"   {i}. {title}...")
            print(f"      Desc: {desc}...")
            print(f"      Date: {pub_date}")
            print()

print("=" * 70)
print(f"TOTAL SUMMARY")
print("=" * 70)
print(f"Total articles fetched: {total_articles}")
print(f"Articles with images: {total_with_images}")
print(f"Articles filtered out: {total_articles - total_with_images}")
print("=" * 70)
