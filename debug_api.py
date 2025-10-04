#!/usr/bin/env python3
"""Quick debug script to test NewsAPI"""

import requests
import json

# Load config
with open('config.json', 'r') as f:
    config = json.load(f)

api_key = config['newsapi']['api_key']
url = "https://newsapi.org/v2/top-headlines"

# Test with entertainment category
params = {
    'apiKey': api_key,
    'country': 'in',
    'category': 'entertainment',
    'pageSize': 10
}

print(f"Testing NewsAPI with key: {api_key[:10]}...")
print(f"URL: {url}")
print(f"Params: {params}\n")

try:
    response = requests.get(url, params=params, timeout=10)
    print(f"Status Code: {response.status_code}")

    data = response.json()
    print(f"\nAPI Response Status: {data.get('status')}")

    if data['status'] == 'ok':
        print(f"Total Results: {data.get('totalResults', 0)}")
        print(f"Articles Returned: {len(data.get('articles', []))}")

        if data.get('articles'):
            print("\n--- First Article ---")
            article = data['articles'][0]
            print(f"Title: {article.get('title', 'N/A')}")
            print(f"Source: {article.get('source', {}).get('name', 'N/A')}")
            print(f"Has Image: {'Yes' if article.get('urlToImage') else 'No'}")
            print(f"Description: {article.get('description', 'N/A')[:100]}...")
    else:
        print(f"API Error: {data.get('message', 'Unknown error')}")
        print(f"Code: {data.get('code', 'N/A')}")

except Exception as e:
    print(f"Error: {e}")
