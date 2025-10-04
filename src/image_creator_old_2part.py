"""
Image Creator Module V2 - Professional Viral Design
Creates high-quality branded Instagram/Facebook Reel images with modern design
"""

import os
import io
import requests
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from typing import Tuple, List, Optional


class ImageCreator:
    """Creates professional branded images for news reels"""

    def __init__(self, config: dict):
        self.config = config
        self.width = config['video']['width']
        self.height = config['video']['height']
        self.styling = config['styling']
        self.branding = config['branding']
        self.fonts = self._load_fonts()

    def _load_fonts(self) -> dict:
        """Load fonts with fallbacks"""
        fonts = {}

        # Font paths with Hindi/Devanagari support
        font_paths = [
            '/System/Library/Fonts/Supplemental/Devanagari Sangam MN.ttc',
            '/System/Library/Fonts/Supplemental/DevanagariMT.ttc',
            '/System/Library/Fonts/Supplemental/ITFDevanagari.ttc',
        ]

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
                fonts['badge'] = ImageFont.truetype(available_font, 40)
            else:
                fonts['headline'] = ImageFont.load_default()
                fonts['description'] = ImageFont.load_default()
                fonts['source'] = ImageFont.load_default()
                fonts['badge'] = ImageFont.load_default()
        except Exception as e:
            print(f"Font loading error: {e}")
            fonts['headline'] = ImageFont.load_default()
            fonts['description'] = ImageFont.load_default()
            fonts['source'] = ImageFont.load_default()
            fonts['badge'] = ImageFont.load_default()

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

    def _resize_crop(self, image: Image.Image, target_width: int, target_height: int) -> Image.Image:
        """Resize and crop image to exact dimensions"""
        img_ratio = image.width / image.height
        target_ratio = target_width / target_height

        if img_ratio > target_ratio:
            new_height = target_height
            new_width = int(new_height * img_ratio)
        else:
            new_width = target_width
            new_height = int(new_width / img_ratio)

        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        left = (new_width - target_width) // 2
        top = (new_height - target_height) // 2
        right = left + target_width
        bottom = top + target_height

        return image.crop((left, top, right, bottom))

    def _create_modern_background(self, news_image: Image.Image) -> Image.Image:
        """Create modern background with news image and dark overlay"""
        # Resize news image to full height
        bg_image = self._resize_crop(news_image, self.width, self.height)

        # Apply blur for background effect
        bg_image = bg_image.filter(ImageFilter.GaussianBlur(radius=15))

        # Darken the image
        enhancer = ImageEnhance.Brightness(bg_image)
        bg_image = enhancer.enhance(0.4)

        return bg_image

    def _add_featured_image_box(self, base: Image.Image, news_image: Image.Image) -> Image.Image:
        """Add featured news image in a modern box at top"""
        # Create featured image box (upper 40% of screen)
        box_height = int(self.height * 0.45)
        box_width = self.width - 80  # 40px padding on each side
        box_x = 40
        box_y = 120

        # Resize news image to fit box
        featured = self._resize_crop(news_image, box_width, box_height)

        # Create rounded rectangle mask
        mask = Image.new('L', (box_width, box_height), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.rounded_rectangle([(0, 0), (box_width, box_height)], radius=25, fill=255)

        # Paste with mask
        base.paste(featured, (box_x, box_y), mask)

        # Add subtle border/shadow effect
        base_draw = ImageDraw.Draw(base)
        base_draw.rounded_rectangle(
            [(box_x-3, box_y-3), (box_x + box_width+3, box_y + box_height+3)],
            radius=28,
            outline=(255, 255, 255, 100),
            width=3
        )

        return base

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

    def _add_modern_text_box(self, draw: ImageDraw.Draw, y_position: int,
                            lines: List[str], font: ImageFont.FreeTypeFont,
                            bg_color: Tuple[int, int, int, int],
                            text_color: Tuple[int, int, int]) -> int:
        """Add text in a modern box with background"""
        if not lines:
            return y_position

        # Calculate box dimensions
        max_line_width = 0
        total_height = 0
        line_heights = []

        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            width = bbox[2] - bbox[0]
            height = bbox[3] - bbox[1]
            max_line_width = max(max_line_width, width)
            line_heights.append(height)
            total_height += height + 15

        # Box parameters
        padding_x = 40
        padding_y = 30
        box_width = min(max_line_width + padding_x * 2, self.width - 80)
        box_height = total_height + padding_y * 2
        box_x = (self.width - box_width) // 2
        box_y = y_position

        # Draw rounded box with semi-transparent background
        draw.rounded_rectangle(
            [(box_x, box_y), (box_x + box_width, box_y + box_height)],
            radius=20,
            fill=bg_color
        )

        # Draw text inside box
        current_y = box_y + padding_y
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            x = (self.width - text_width) // 2

            # Text with subtle shadow
            draw.text((x + 2, current_y + 2), line, font=font, fill=(0, 0, 0, 180))
            draw.text((x, current_y), line, font=font, fill=text_color)

            current_y += line_heights[i] + 15

        return box_y + box_height

    def create_reel_image_part(self, article_data: dict, output_path: str, show_title: bool = True) -> bool:
        """
        Create reel image - either title part or description part
        show_title: True = show title, False = show description
        """
        try:
            # Download news image
            news_image = self._download_image(article_data['image_url'])
            if not news_image:
                print(f"Failed to download image for: {article_data['title'][:50]}")
                return False

            # Create modern blurred background
            base = self._create_modern_background(news_image)
            base = base.convert('RGBA')

            # Add featured image box at top
            base = self._add_featured_image_box(base, news_image)

            # Draw elements
            draw = ImageDraw.Draw(base, 'RGBA')

            # Add category badge at very top
            category = article_data.get('category', 'NEWS').upper()
            category_map = {
                'खेल': 'SPORTS',
                'मनोरंजन': 'ENTERTAINMENT',
                'तकनीक': 'TECHNOLOGY',
                'समाचार': 'NEWS'
            }
            badge_text = category_map.get(category, category)
            badge_y = 50

            category_colors = {
                'SPORTS': (255, 59, 48),
                'ENTERTAINMENT': (255, 149, 0),
                'TECHNOLOGY': (52, 199, 89),
                'GENERAL': (88, 86, 214),
                'NEWS': (255, 45, 85)
            }
            badge_color = category_colors.get(badge_text, (255, 59, 48))

            # Draw badge
            bbox = draw.textbbox((0, 0), badge_text, font=self.fonts['badge'])
            badge_width = (bbox[2] - bbox[0]) + 50
            badge_height = (bbox[3] - bbox[1]) + 25
            badge_x = (self.width - badge_width) // 2

            draw.rounded_rectangle(
                [(badge_x, badge_y), (badge_x + badge_width, badge_y + badge_height)],
                radius=badge_height // 2,
                fill=badge_color
            )

            text_x = badge_x + (badge_width - (bbox[2] - bbox[0])) // 2
            draw.text((text_x, badge_y + 12), badge_text, font=self.fonts['badge'], fill=(255, 255, 255))

            # Add either title or description based on show_title
            text_y = int(self.height * 0.55)
            max_text_width = self.width - 100

            if show_title:
                # Show TITLE ONLY
                text_lines = self._wrap_text(article_data['title'], self.fonts['headline'], max_text_width)[:4]
                self._add_modern_text_box(
                    draw, text_y, text_lines, self.fonts['headline'],
                    (0, 0, 0, 220), (255, 255, 255)
                )
            else:
                # Show DESCRIPTION ONLY
                text_lines = self._wrap_text(article_data['description'], self.fonts['description'], max_text_width)[:5]
                self._add_modern_text_box(
                    draw, text_y, text_lines, self.fonts['description'],
                    (0, 0, 0, 220), (255, 255, 255)
                )

            # Add brand badge at bottom
            show_source = self.branding.get('show_source', False)
            if show_source:
                brand_text = f"📰 {article_data['source']}"
            else:
                brand_text = self.branding['brand_name']

            brand_y = self.height - 150
            bbox = draw.textbbox((0, 0), brand_text, font=self.fonts['source'])
            brand_width = (bbox[2] - bbox[0]) + 50
            brand_height = (bbox[3] - bbox[1]) + 25
            brand_x = (self.width - brand_width) // 2

            draw.rounded_rectangle(
                [(brand_x, brand_y), (brand_x + brand_width, brand_y + brand_height)],
                radius=15,
                fill=(255, 255, 255, 230)
            )

            text_x = brand_x + 25
            draw.text((text_x, brand_y + 12), brand_text, font=self.fonts['source'], fill=(0, 0, 0))

            # Convert back to RGB and save
            final = base.convert('RGB')
            final.save(output_path, quality=95)
            return True

        except Exception as e:
            print(f"Error creating image: {e}")
            import traceback
            traceback.print_exc()
            return False

    def create_reel_image(self, article_data: dict, output_path: str) -> bool:
        """Create a professional viral-style reel image"""
        try:
            # Download news image
            news_image = self._download_image(article_data['image_url'])
            if not news_image:
                print(f"Failed to download image for: {article_data['title'][:50]}")
                return False

            # Create modern blurred background
            base = self._create_modern_background(news_image)
            base = base.convert('RGBA')

            # Add featured image box at top
            base = self._add_featured_image_box(base, news_image)

            # Draw elements
            draw = ImageDraw.Draw(base, 'RGBA')

            # Add "BREAKING" or category badge at very top
            category = article_data.get('category', 'NEWS').upper()

            # Map Hindi categories to English for badge
            category_map = {
                'खेल': 'SPORTS',
                'मनोरंजन': 'ENTERTAINMENT',
                'तकनीक': 'TECHNOLOGY',
                'समाचार': 'NEWS'
            }

            badge_text = category_map.get(category, category)
            badge_y = 50

            # Category color schemes
            category_colors = {
                'SPORTS': (255, 59, 48),
                'ENTERTAINMENT': (255, 149, 0),
                'TECHNOLOGY': (52, 199, 89),
                'GENERAL': (88, 86, 214),
                'NEWS': (255, 45, 85)
            }

            badge_color = category_colors.get(badge_text, (255, 59, 48))

            # Draw badge
            bbox = draw.textbbox((0, 0), badge_text, font=self.fonts['badge'])
            badge_width = (bbox[2] - bbox[0]) + 50
            badge_height = (bbox[3] - bbox[1]) + 25
            badge_x = (self.width - badge_width) // 2

            draw.rounded_rectangle(
                [(badge_x, badge_y), (badge_x + badge_width, badge_y + badge_height)],
                radius=badge_height // 2,
                fill=badge_color
            )

            text_x = badge_x + (badge_width - (bbox[2] - bbox[0])) // 2
            draw.text((text_x, badge_y + 12), badge_text, font=self.fonts['badge'], fill=(255, 255, 255))

            # Add headline in modern text box
            headline_y = int(self.height * 0.52)
            max_text_width = self.width - 140
            headline_lines = self._wrap_text(article_data['title'], self.fonts['headline'], max_text_width)[:3]  # Allow 3 lines

            last_y = self._add_modern_text_box(
                draw, headline_y, headline_lines, self.fonts['headline'],
                (0, 0, 0, 200), (255, 255, 255)
            )

            # Add description
            desc_y = last_y + 30
            desc_lines = self._wrap_text(article_data['description'], self.fonts['description'], max_text_width)[:3]  # Allow 3 lines

            last_y = self._add_modern_text_box(
                draw, desc_y, desc_lines, self.fonts['description'],
                (20, 20, 20, 180), (240, 240, 240)
            )

            # Add brand badge at bottom (instead of source)
            show_source = self.branding.get('show_source', False)

            if show_source:
                brand_text = f"📰 {article_data['source']}"
            else:
                brand_text = self.branding['brand_name']

            brand_y = self.height - 150

            bbox = draw.textbbox((0, 0), brand_text, font=self.fonts['source'])
            brand_width = (bbox[2] - bbox[0]) + 50
            brand_height = (bbox[3] - bbox[1]) + 25
            brand_x = (self.width - brand_width) // 2

            # Draw brand badge with gradient or solid color
            draw.rounded_rectangle(
                [(brand_x, brand_y), (brand_x + brand_width, brand_y + brand_height)],
                radius=15,
                fill=(255, 255, 255, 230)
            )

            text_x = brand_x + 25
            draw.text((text_x, brand_y + 12), brand_text, font=self.fonts['source'], fill=(0, 0, 0))

            # Convert back to RGB and save
            final = base.convert('RGB')
            final.save(output_path, quality=95)
            print(f"Created professional image: {output_path}")
            return True

        except Exception as e:
            print(f"Error creating image: {e}")
            import traceback
            traceback.print_exc()
            return False
