"""
Caption Generator Module
Generates viral-style captions with relevant hashtags for social media
"""

import random
from typing import List, Dict


class CaptionGenerator:
    """Generates engaging captions and hashtags for reels"""

    def __init__(self, config: dict):
        self.config = config

        # Viral caption templates by category
        self.templates = {
            'entertainment': [
                "🔥 This is INSANE! {title}",
                "😱 You won't believe this! {title}",
                "🌟 Breaking: {title}",
                "💯 This is trending everywhere! {title}",
                "🚨 VIRAL: {title}",
                "⚡ Everyone's talking about this! {title}"
            ],
            'sports': [
                "🏆 Unbelievable! {title}",
                "⚽ This is EPIC! {title}",
                "🔥 Sports history in the making! {title}",
                "💪 Legendary moment! {title}",
                "🎯 BREAKING: {title}",
                "⭐ What a performance! {title}"
            ],
            'technology': [
                "🚀 The future is here! {title}",
                "💡 Mind-blowing tech! {title}",
                "🔥 Innovation alert! {title}",
                "⚡ This changes everything! {title}",
                "🌐 Tech breakthrough! {title}",
                "🤖 Next-level technology! {title}"
            ],
            'general': [
                "📢 Breaking News! {title}",
                "🔥 This is trending! {title}",
                "⚡ Major update! {title}",
                "🌟 Don't miss this! {title}",
                "💯 Important news! {title}",
                "📰 Latest update! {title}"
            ]
        }

        # Hashtag sets by category
        self.hashtags = {
            'entertainment': [
                '#Viral', '#Trending', '#Entertainment', '#Bollywood', '#Celebrity',
                '#IndianNews', '#Breaking', '#ViralNews', '#Entertainment2024',
                '#BollywoodNews', '#CelebrityGossip', '#FilmyNews', '#StarNews',
                '#Glamour', '#ShowbizIndia'
            ],
            'sports': [
                '#Sports', '#Cricket', '#IndianSports', '#Viral', '#Trending',
                '#CricketNews', '#SportingIndia', '#Athletics', '#IPL',
                '#IndianCricket', '#SportsUpdate', '#Champions', '#Fitness',
                '#SportsIndia', '#GameOn'
            ],
            'technology': [
                '#Technology', '#Tech', '#Innovation', '#India', '#TechNews',
                '#StartupIndia', '#DigitalIndia', '#TechTrends', '#AI',
                '#TechUpdate', '#FutureTech', '#GadgetNews', '#TechIndia',
                '#Innovation2024', '#TechViral'
            ],
            'general': [
                '#India', '#News', '#BreakingNews', '#Trending', '#Viral',
                '#IndianNews', '#DailyNews', '#NewsUpdate', '#CurrentAffairs',
                '#TrendingNow', '#ViralIndia', '#NewsIndia', '#Headlines',
                '#NewsToday', '#UpdateIndia'
            ]
        }

        # Engagement boosters
        self.engagement_hooks = [
            "\n\n💬 What's your take on this?",
            "\n\n👇 Comment below!",
            "\n\n📢 Tag someone who needs to see this!",
            "\n\n🔥 Share your thoughts!",
            "\n\n💭 Let us know what you think!",
            "\n\n⚡ Double tap if you agree!",
            "\n\n🎯 What do you think will happen next?",
            "\n\n💯 Share this with your friends!"
        ]

    def generate_caption(self, article_data: Dict) -> str:
        """
        Generate a viral-style caption for the reel

        Args:
            article_data: Dictionary containing article information

        Returns:
            Complete caption with emojis and engagement hooks
        """
        category = article_data.get('category', 'general')

        # Get appropriate template
        templates = self.templates.get(category, self.templates['general'])
        template = random.choice(templates)

        # Format with title
        title = article_data['title']
        main_caption = template.format(title=title)

        # Add description if available and short enough
        description = article_data.get('description', '')
        if description and len(description) < 150:
            main_caption += f"\n\n{description}"

        # Add engagement hook
        hook = random.choice(self.engagement_hooks)
        main_caption += hook

        # Add source credit
        source = article_data.get('source', 'News')
        main_caption += f"\n\n📰 Source: {source}"

        return main_caption

    def generate_hashtags(self, article_data: Dict, max_hashtags: int = 15) -> str:
        """
        Generate relevant hashtags for the reel

        Args:
            article_data: Dictionary containing article information
            max_hashtags: Maximum number of hashtags to include

        Returns:
            String of hashtags separated by spaces
        """
        category = article_data.get('category', 'general')

        # Get category-specific hashtags
        category_tags = self.hashtags.get(category, self.hashtags['general'])

        # Always include general viral tags
        general_tags = ['#Viral', '#Trending', '#India', '#News']

        # Combine and deduplicate
        all_tags = list(set(category_tags[:10] + general_tags))

        # Shuffle and limit
        random.shuffle(all_tags)
        selected_tags = all_tags[:max_hashtags]

        return ' '.join(selected_tags)

    def generate_complete_post(self, article_data: Dict) -> Dict:
        """
        Generate complete post content including caption and hashtags

        Args:
            article_data: Dictionary containing article information

        Returns:
            Dictionary with caption, hashtags, and full_text
        """
        caption = self.generate_caption(article_data)
        hashtags = self.generate_hashtags(article_data)

        # Combine for full post text
        full_text = f"{caption}\n\n{hashtags}"

        return {
            'caption': caption,
            'hashtags': hashtags,
            'full_text': full_text,
            'character_count': len(full_text),
            'url': article_data.get('url', '')
        }

    def generate_story_text(self, article_data: Dict) -> str:
        """
        Generate short text for Instagram/Facebook story format

        Args:
            article_data: Dictionary containing article information

        Returns:
            Short, punchy story text
        """
        category = article_data.get('category', 'general')
        title = article_data['title']

        story_templates = [
            f"🔥 {title}",
            f"Breaking: {title}",
            f"😱 {title}",
            f"🚨 {title}"
        ]

        return random.choice(story_templates)


if __name__ == "__main__":
    # Test the caption generator
    import json

    config = {}
    generator = CaptionGenerator(config)

    # Test data
    test_article = {
        'title': 'India Wins Cricket World Cup in Thrilling Final!',
        'description': 'Team India defeats Australia in a nail-biting finish at the World Cup final.',
        'source': 'ESPN Cricinfo',
        'category': 'sports',
        'url': 'https://example.com/news'
    }

    post = generator.generate_complete_post(test_article)

    print("=" * 60)
    print("GENERATED POST:")
    print("=" * 60)
    print(post['full_text'])
    print("\n" + "=" * 60)
    print(f"Character count: {post['character_count']}")
    print("=" * 60)
