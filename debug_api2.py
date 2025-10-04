#!/usr/bin/env python3
"""Test different NewsAPI endpoints"""

import requests
import json

with open('config.json', 'r') as f:
    config = json.load(f)

api_key = config['newsapi']['api_key']

print("=" * 70)
print("Testing NewsAPI Endpoints")
print("=" * 70)

# Test 1: Top headlines from India
print("\n1. Top Headlines - India (all categories)")
response = requests.get(
    "https://newsapi.org/v2/top-headlines",
    params={'apiKey': api_key, 'country': 'in', 'pageSize': 10}
)
data = response.json()
print(f"   Status: {data.get('status')}")
print(f"   Total: {data.get('totalResults', 0)}")
print(f"   Returned: {len(data.get('articles', []))}")

# Test 2: Everything endpoint with India query
print("\n2. Everything - India keyword")
response = requests.get(
    "https://newsapi.org/v2/everything",
    params={
        'apiKey': api_key,
        'q': 'India',
        'sortBy': 'popularity',
        'language': 'en',
        'pageSize': 10
    }
)
data = response.json()
print(f"   Status: {data.get('status')}")
print(f"   Total: {data.get('totalResults', 0)}")
print(f"   Returned: {len(data.get('articles', []))}")

if data.get('articles'):
    print("\n   Sample Articles:")
    for i, article in enumerate(data['articles'][:3], 1):
        print(f"   {i}. {article.get('title', 'N/A')[:70]}")
        print(f"      Image: {'✓' if article.get('urlToImage') else '✗'}")

# Test 3: US news (to verify API works)
print("\n3. Top Headlines - US (verification)")
response = requests.get(
    "https://newsapi.org/v2/top-headlines",
    params={'apiKey': api_key, 'country': 'us', 'pageSize': 5}
)
data = response.json()
print(f"   Status: {data.get('status')}")
print(f"   Total: {data.get('totalResults', 0)}")
print(f"   Returned: {len(data.get('articles', []))}")

print("\n" + "=" * 70)
