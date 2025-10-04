#!/usr/bin/env python3
"""
Automated News Reel Generator
Main orchestrator for fetching news, creating images, generating videos, and exporting metadata
"""

import os
import sys
import json
import argparse
from datetime import datetime
from typing import List, Dict

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from news_fetcher import NewsFetcher
from image_creator import ImageCreator
from video_generator import VideoGenerator
from caption_generator import CaptionGenerator


class NewsReelGenerator:
    """Main orchestrator for the news reel generation pipeline"""

    def __init__(self, config_path: str = 'config.json'):
        """Initialize with configuration"""
        self.config_path = config_path
        self.config = self._load_config()

        # Initialize modules
        self.news_fetcher = NewsFetcher(self.config)
        self.image_creator = ImageCreator(self.config)
        self.video_generator = VideoGenerator(self.config)
        self.caption_generator = CaptionGenerator(self.config)

        # Setup output directory
        self.output_dir = self.config['output']['folder']
        os.makedirs(self.output_dir, exist_ok=True)

    def _load_config(self) -> dict:
        """Load configuration from JSON file"""
        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: Config file not found at {self.config_path}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in config file: {e}")
            sys.exit(1)

    def _generate_filename(self, article_data: dict, extension: str) -> str:
        """Generate unique filename for output files"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        category = article_data.get('category', 'news')
        # Sanitize title for filename
        title_slug = "".join(c if c.isalnum() else "_" for c in article_data['title'][:30])
        return f"{timestamp}_{category}_{title_slug}.{extension}"

    def process_article(self, article: dict, index: int) -> Dict:
        """
        Process a single article through the complete pipeline

        Args:
            article: Article data from news fetcher
            index: Article index for logging

        Returns:
            Dictionary with output metadata, or None if failed
        """
        print(f"\n{'=' * 70}")
        print(f"Processing Article {index + 1}: {article['title'][:60]}...")
        print(f"{'=' * 70}")

        # Format article for reel
        article_data = self.news_fetcher.format_article_for_reel(article)

        # Generate filenames
        base_filename = self._generate_filename(article_data, '')
        image1_filename = base_filename + 'part1.jpg'
        image2_filename = base_filename + 'part2.jpg'
        video_filename = base_filename + 'mp4'

        image1_path = os.path.join(self.output_dir, image1_filename)
        image2_path = os.path.join(self.output_dir, image2_filename)
        video_path = os.path.join(self.output_dir, video_filename)

        # Step 1: Create 2-part images
        print("\n[1/3] Creating branded images (2-part design)...")
        print("  Creating part 1 (title)...")
        if not self.image_creator.create_reel_image_part(article_data, image1_path, show_title=True):
            print("✗ Failed to create image part 1. Skipping this article.")
            return None

        print("  Creating part 2 (description)...")
        if not self.image_creator.create_reel_image_part(article_data, image2_path, show_title=False):
            print("✗ Failed to create image part 2. Skipping this article.")
            return None

        print("✓ Both images created successfully")

        # Step 2: Generate 2-part video with Ken Burns effect
        print("\n[2/3] Generating 2-part video with Ken Burns effect...")

        music_path = None
        if self.config['music']['enabled']:
            music_path = self.config['music'].get('path')

        if not self.video_generator.create_two_part_video(image1_path, image2_path, video_path, music_path):
            print("✗ Failed to create 2-part video.")
            return None

        print("✓ 2-part video created successfully")

        # Step 3: Generate caption and metadata
        print("\n[3/3] Generating caption and metadata...")
        post_content = self.caption_generator.generate_complete_post(article_data)
        print("✓ Caption generated")

        # Compile metadata for n8n
        metadata = {
            'video_file': video_path,
            'image_file_title': image1_path,
            'image_file_description': image2_path,
            'caption': post_content['caption'],
            'hashtags': post_content['hashtags'],
            'full_text': post_content['full_text'],
            'article': {
                'title': article_data['title'],
                'description': article_data['description'],
                'source': article_data['source'],
                'category': article_data['category'],
                'url': article_data['url'],
                'published_at': article_data['published_at']
            },
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'video_duration': self.config['video']['duration'],
                'resolution': f"{self.config['video']['width']}x{self.config['video']['height']}",
                'format': self.config['output']['video_format']
            }
        }

        print(f"\n✓ Article processed successfully!")
        print(f"  Video: {video_filename}")
        print(f"  Caption length: {len(post_content['full_text'])} characters")

        return metadata

    def generate_reels(self, num_reels: int = 5, output_json: bool = True) -> List[Dict]:
        """
        Generate multiple news reels

        Args:
            num_reels: Number of reels to generate
            output_json: Whether to output metadata as JSON

        Returns:
            List of metadata dictionaries for successful reels
        """
        print(f"\n🚀 Starting News Reel Generator")
        print(f"{'=' * 70}")
        print(f"Target: {num_reels} reels")
        print(f"{'=' * 70}\n")

        # Fetch news articles
        print("📰 Fetching viral news from NewsAPI...")
        articles = self.news_fetcher.get_viral_news(num_articles=num_reels * 2)  # Fetch extra in case some fail

        if not articles:
            print("✗ No articles fetched. Check your API key and internet connection.")
            return []

        print(f"✓ Fetched {len(articles)} articles\n")

        # Process articles
        successful_reels = []
        for i, article in enumerate(articles):
            if len(successful_reels) >= num_reels:
                break

            metadata = self.process_article(article, i)
            if metadata:
                successful_reels.append(metadata)

        # Save metadata JSON
        if output_json and successful_reels:
            json_filename = f"reels_metadata_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            json_path = os.path.join(self.output_dir, json_filename)

            with open(json_path, 'w') as f:
                json.dump(successful_reels, f, indent=2)

            print(f"\n{'=' * 70}")
            print(f"📋 Metadata saved to: {json_filename}")
            print(f"{'=' * 70}")

        # Summary
        print(f"\n{'=' * 70}")
        print(f"✅ GENERATION COMPLETE")
        print(f"{'=' * 70}")
        print(f"Successfully generated: {len(successful_reels)}/{num_reels} reels")
        print(f"Output directory: {self.output_dir}/")
        print(f"{'=' * 70}\n")

        return successful_reels

    def preview_news(self, num_articles: int = 10):
        """Preview available news without generating reels"""
        print(f"\n📰 Fetching preview of {num_articles} articles...\n")

        articles = self.news_fetcher.get_viral_news(num_articles=num_articles)

        if not articles:
            print("No articles found.")
            return

        for i, article in enumerate(articles, 1):
            formatted = self.news_fetcher.format_article_for_reel(article)
            print(f"{i}. [{formatted['category'].upper()}] {formatted['title']}")
            print(f"   Source: {formatted['source']}")
            print(f"   Image: {'✓' if formatted['image_url'] else '✗'}")
            print()


def main():
    """Main entry point with CLI arguments"""
    parser = argparse.ArgumentParser(
        description='Automated News Reel Generator for Facebook/Instagram',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    # Generate 5 reels (default)
  python main.py -n 10              # Generate 10 reels
  python main.py --preview          # Preview available news
  python main.py -n 3 --no-json     # Generate 3 reels without JSON output
        """
    )

    parser.add_argument(
        '-n', '--num-reels',
        type=int,
        default=5,
        help='Number of reels to generate (default: 5)'
    )

    parser.add_argument(
        '--preview',
        action='store_true',
        help='Preview available news without generating reels'
    )

    parser.add_argument(
        '--no-json',
        action='store_true',
        help='Skip JSON metadata output'
    )

    parser.add_argument(
        '-c', '--config',
        default='config.json',
        help='Path to config file (default: config.json)'
    )

    args = parser.parse_args()

    try:
        # Initialize generator
        generator = NewsReelGenerator(config_path=args.config)

        # Preview mode
        if args.preview:
            generator.preview_news(num_articles=args.num_reels)
            return

        # Generate reels
        generator.generate_reels(
            num_reels=args.num_reels,
            output_json=not args.no_json
        )

    except KeyboardInterrupt:
        print("\n\n⚠️  Generation interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
