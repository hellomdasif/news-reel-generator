"""
Image Creator Module
Creates branded Instagram/Facebook Reel images with viral appeal
"""

import os
import io
import requests
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from typing import Tuple, List, Optional


class ImageCreator:
    """Creates branded images for news reels"""

    def __init__(self, config: dict):
        self.config = config
        self.width = config['video']['width']
        self.height = config['video']['height']
        self.styling = config['styling']
        self.branding = config['branding']

        # Try to load custom fonts, fallback to default
        self.fonts = self._load_fonts()

    def _load_fonts(self) -> dict:
        """Load fonts with fallbacks"""
        fonts = {}

        # Font paths with Hindi/Devanagari support
        font_paths = [
            '/System/Library/Fonts/Supplemental/Devanagari Sangam MN.ttc',  # Hindi support
            '/System/Library/Fonts/Supplemental/DevanagariMT.ttc',  # Hindi support
            '/System/Library/Fonts/Supplemental/ITFDevanagari.ttc',  # Hindi support
            '/System/Library/Fonts/Helvetica.ttc',
            '/System/Library/Fonts/SFNS.ttf',
            '/Library/Fonts/Arial Unicode.ttf'  # Unicode support
        ]

        # Find available font
        available_font = None
        for path in font_paths:
            if os.path.exists(path):
                available_font = path
                break

        try:
            if available_font:
                fonts['headline'] = ImageFont.truetype(available_font, self.styling['headline_font_size'])
                fonts['description'] = ImageFont.truetype(available_font, self.styling['description_font_size'])
                fonts['source'] = ImageFont.truetype(available_font, self.styling['source_font_size'])
            else:
                # Fallback to default font
                fonts['headline'] = ImageFont.load_default()
                fonts['description'] = ImageFont.load_default()
                fonts['source'] = ImageFont.load_default()
                print("Warning: Using default fonts. For better results, add custom fonts to assets/")
        except Exception as e:
            print(f"Font loading error: {e}. Using default fonts.")
            fonts['headline'] = ImageFont.load_default()
            fonts['description'] = ImageFont.load_default()
            fonts['source'] = ImageFont.load_default()

        return fonts

    def _download_image(self, url: str) -> Optional[Image.Image]:
        """Download image from URL"""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return Image.open(io.BytesIO(response.content))
        except Exception as e:
            print(f"Error downloading image: {e}")
            return None

    def _create_gradient_background(self) -> Image.Image:
        """Create a gradient background"""
        base = Image.new('RGB', (self.width, self.height), 'white')

        # Pick random gradient colors
        gradient = random.choice(self.styling['gradient_colors'])
        color1, color2 = gradient

        # Create gradient
        for y in range(self.height):
            ratio = y / self.height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)

            draw = ImageDraw.Draw(base)
            draw.line([(0, y), (self.width, y)], fill=(r, g, b))

        return base

    def _add_image_overlay(self, base: Image.Image, news_image: Image.Image) -> Image.Image:
        """Add news image as overlay with blur effect"""
        # Resize and crop news image to fit upper portion
        img_height = int(self.height * 0.5)
        news_image = self._resize_crop(news_image, self.width, img_height)

        # Apply subtle blur for viral aesthetic
        news_image = news_image.filter(ImageFilter.GaussianBlur(radius=2))

        # Create overlay with gradient mask for smooth blend
        overlay = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 0))
        overlay.paste(news_image, (0, 0))

        # Add dark gradient overlay for text readability
        gradient_overlay = Image.new('RGBA', (self.width, img_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(gradient_overlay)

        for y in range(img_height):
            alpha = int(180 * (y / img_height))  # Gradient from transparent to dark
            draw.line([(0, y), (self.width, y)], fill=(0, 0, 0, alpha))

        overlay.paste(gradient_overlay, (0, 0), gradient_overlay)

        # Composite
        base = base.convert('RGBA')
        base = Image.alpha_composite(base, overlay)
        return base.convert('RGB')

    def _resize_crop(self, image: Image.Image, target_width: int, target_height: int) -> Image.Image:
        """Resize and crop image to exact dimensions"""
        img_ratio = image.width / image.height
        target_ratio = target_width / target_height

        if img_ratio > target_ratio:
            # Image is wider, crop width
            new_height = target_height
            new_width = int(new_height * img_ratio)
        else:
            # Image is taller, crop height
            new_width = target_width
            new_height = int(new_width / img_ratio)

        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Crop to center
        left = (new_width - target_width) // 2
        top = (new_height - target_height) // 2
        right = left + target_width
        bottom = top + target_height

        return image.crop((left, top, right, bottom))

    def _wrap_text(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
        """Wrap text to fit within max_width"""
        words = text.split()
        lines = []
        current_line = []

        draw = ImageDraw.Draw(Image.new('RGB', (1, 1)))

        for word in words:
            current_line.append(word)
            line_text = ' '.join(current_line)

            bbox = draw.textbbox((0, 0), line_text, font=font)
            line_width = bbox[2] - bbox[0]

            if line_width > max_width:
                if len(current_line) == 1:
                    lines.append(current_line.pop())
                else:
                    current_line.pop()
                    lines.append(' '.join(current_line))
                    current_line = [word]

        if current_line:
            lines.append(' '.join(current_line))

        return lines

    def _add_text_with_shadow(self, draw: ImageDraw.Draw, position: Tuple[int, int],
                              text: str, font: ImageFont.FreeTypeFont, fill: Tuple[int, int, int]):
        """Add text with shadow for better readability"""
        x, y = position

        # Draw shadow
        shadow_offset = 3
        draw.text((x + shadow_offset, y + shadow_offset), text, font=font, fill=(0, 0, 0))

        # Draw main text
        draw.text((x, y), text, font=font, fill=fill)

    def create_reel_image(self, article_data: dict, output_path: str) -> bool:
        """
        Create a viral-style reel image
        Returns True if successful, False otherwise
        """
        try:
            # Download news image
            news_image = self._download_image(article_data['image_url'])
            if not news_image:
                print(f"Failed to download image for: {article_data['title'][:50]}")
                return False

            # Create base gradient background
            base = self._create_gradient_background()

            # Add news image overlay
            base = self._add_image_overlay(base, news_image)

            # Draw text
            draw = ImageDraw.Draw(base)
            text_color = tuple(self.styling['text_color'])

            # Add category badge
            category = article_data.get('category', 'NEWS').upper()
            badge_y = 100
            badge_padding = 30
            category_bbox = draw.textbbox((0, 0), category, font=self.fonts['source'])
            badge_width = (category_bbox[2] - category_bbox[0]) + badge_padding * 2
            badge_height = (category_bbox[3] - category_bbox[1]) + 20

            badge_x = (self.width - badge_width) // 2
            draw.rounded_rectangle(
                [(badge_x, badge_y), (badge_x + badge_width, badge_y + badge_height)],
                radius=15,
                fill=(255, 255, 255, 200)
            )
            draw.text(
                (badge_x + badge_padding, badge_y + 10),
                category,
                font=self.fonts['source'],
                fill=(0, 0, 0)
            )

            # Add headline (wrapped)
            headline_y = int(self.height * 0.55)
            max_text_width = self.width - 100
            headline_lines = self._wrap_text(article_data['title'], self.fonts['headline'], max_text_width)

            current_y = headline_y
            for line in headline_lines[:3]:  # Max 3 lines
                bbox = draw.textbbox((0, 0), line, font=self.fonts['headline'])
                text_width = bbox[2] - bbox[0]
                x = (self.width - text_width) // 2

                self._add_text_with_shadow(draw, (x, current_y), line, self.fonts['headline'], text_color)
                current_y += bbox[3] - bbox[1] + 20

            # Add description (wrapped)
            current_y += 40
            desc_lines = self._wrap_text(article_data['description'], self.fonts['description'], max_text_width)

            for line in desc_lines[:2]:  # Max 2 lines
                bbox = draw.textbbox((0, 0), line, font=self.fonts['description'])
                text_width = bbox[2] - bbox[0]
                x = (self.width - text_width) // 2

                self._add_text_with_shadow(draw, (x, current_y), line, self.fonts['description'], text_color)
                current_y += bbox[3] - bbox[1] + 15

            # Add source at bottom
            source_text = f"📰 {article_data['source']}"
            source_y = self.height - 150
            source_bbox = draw.textbbox((0, 0), source_text, font=self.fonts['source'])
            source_width = source_bbox[2] - source_bbox[0]
            source_x = (self.width - source_width) // 2

            self._add_text_with_shadow(draw, (source_x, source_y), source_text, self.fonts['source'], text_color)

            # Add brand watermark
            brand_text = self.branding['brand_name']
            brand_y = self.height - 80
            brand_bbox = draw.textbbox((0, 0), brand_text, font=self.fonts['source'])
            brand_width = brand_bbox[2] - brand_bbox[0]
            brand_x = (self.width - brand_width) // 2

            draw.text((brand_x, brand_y), brand_text, font=self.fonts['source'], fill=(200, 200, 200))

            # Save image
            base.save(output_path, quality=95)
            print(f"Created image: {output_path}")
            return True

        except Exception as e:
            print(f"Error creating image: {e}")
            return False


if __name__ == "__main__":
    # Test the image creator
    import json

    with open('../config.json', 'r') as f:
        config = json.load(f)

    creator = ImageCreator(config)

    # Test data
    test_article = {
        'title': 'Breaking: Incredible Discovery Shocks Scientists Worldwide!',
        'description': 'Researchers have made an unprecedented discovery that could change everything we know.',
        'image_url': 'https://via.placeholder.com/1200x800',
        'source': 'Science Daily',
        'category': 'technology'
    }

    creator.create_reel_image(test_article, '../output/test_image.jpg')
