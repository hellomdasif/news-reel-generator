"""
News Fetcher Module
Fetches trending/viral news from NewsAPI based on categories and filters
"""

import requests
import random
from typing import List, Dict, Optional
from datetime import datetime, timedelta


class NewsFetcher:
    """Handles fetching and filtering news from NewsAPI"""

    def __init__(self, config: dict):
        self.config = config
        self.api_key = config['newsapi']['api_key']
        self.country = config['newsapi']['country']
        self.categories = config['newsapi']['categories']
        self.page_size = config['newsapi']['page_size']
        self.days_back = config['newsapi'].get('days_back', 1)
        self.base_url = "https://newsapi.org/v2/everything"

    def fetch_news(self, category: str, days_back: int = 1) -> List[Dict]:
        """Fetch news for a specific category"""
        # Build search query based on category - focusing on viral/trending content
        category_keywords = {
            'entertainment': 'वायरल बॉलीवॉड OR ट्रेंडिंग सेलिब्रिटी OR ब्रेकिंग फिल्म OR मनोरंजन',
            'sports': 'वायरल क्रिकेट OR ट्रेंडिंग आईपीएल OR खेल भारत OR ब्रेकिंग मैच',
            'technology': 'वायरल टेक OR ट्रेंडिंग तकनीक OR भारत स्टार्टअप OR नया एआई',
            'general': 'वायरल भारत OR ट्रेंडिंग समाचार OR ब्रेकिंग न्यूज़ OR चर्चा'
        }

        query = category_keywords.get(category, f'वायरल भारत {category}')

        # Calculate date range for recent news
        from datetime import datetime, timedelta
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days_back)

        params = {
            'apiKey': self.api_key,
            'q': query,
            'language': 'hi',
            'sortBy': 'publishedAt',  # Sort by most recent first
            'from': from_date.strftime('%Y-%m-%d'),
            'to': to_date.strftime('%Y-%m-%d'),
            'pageSize': self.page_size
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data['status'] == 'ok':
                return data['articles']
            else:
                print(f"API Error for {category}: {data.get('message', 'Unknown error')}")
                return []

        except requests.exceptions.RequestException as e:
            print(f"Request failed for {category}: {str(e)}")
            return []

    def filter_articles(self, articles: List[Dict]) -> List[Dict]:
        """Filter articles - remove those without images and duplicates"""
        filtered = []
        seen_titles = set()

        for article in articles:
            # Skip if no image
            if not article.get('urlToImage'):
                continue

            # Skip if no title or description
            if not article.get('title') or not article.get('description'):
                continue

            # Skip duplicates
            title = article['title'].lower()
            if title in seen_titles:
                continue

            # Skip removed content
            if '[Removed]' in article.get('title', '') or '[Removed]' in article.get('description', ''):
                continue

            seen_titles.add(title)
            filtered.append(article)

        return filtered

    def get_viral_news(self, num_articles: int = 5) -> List[Dict]:
        """
        Get viral news based on category distribution
        Returns a list of articles ready for reel generation
        """
        all_articles = []

        # Fetch from each category
        for category, weight in self.categories.items():
            print(f"Fetching {category} news (last {self.days_back} days)...")
            articles = self.fetch_news(category, days_back=self.days_back)
            filtered = self.filter_articles(articles)

            # Calculate how many articles to get from this category
            num_from_category = max(1, int(num_articles * weight))

            # Take the top articles (already sorted by popularity)
            selected = filtered[:num_from_category]

            # Add category metadata
            for article in selected:
                article['category'] = category
                article['fetched_at'] = datetime.now().isoformat()

            all_articles.extend(selected)
            print(f"  Found {len(selected)} viable articles from {category}")

        # Shuffle to mix categories
        random.shuffle(all_articles)

        # Return requested number
        return all_articles[:num_articles]

    def format_article_for_reel(self, article: Dict) -> Dict:
        """Format article data for reel creation"""
        # Clean and truncate text
        title = article['title'].split(' - ')[0].strip()  # Remove source suffix
        description = article.get('description', '')[:200]  # Limit description

        return {
            'title': title,
            'description': description,
            'image_url': article['urlToImage'],
            'source': article['source']['name'],
            'url': article.get('url', ''),
            'category': article.get('category', 'general'),
            'published_at': article.get('publishedAt', ''),
            'fetched_at': article.get('fetched_at', datetime.now().isoformat())
        }


if __name__ == "__main__":
    # Test the news fetcher
    import json

    with open('../config.json', 'r') as f:
        config = json.load(f)

    fetcher = NewsFetcher(config)
    articles = fetcher.get_viral_news(5)

    print(f"\nFetched {len(articles)} articles:")
    for i, article in enumerate(articles, 1):
        formatted = fetcher.format_article_for_reel(article)
        print(f"\n{i}. [{formatted['category'].upper()}] {formatted['title'][:60]}...")
        print(f"   Source: {formatted['source']}")
