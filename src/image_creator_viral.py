"""
Image Creator - VIRAL OPTIMIZED DESIGN
Creates highly engaging, viral-style Instagram/Facebook Reels
"""

import os
import io
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from typing import Tuple, List, Optional


class ImageCreator:
    """Creates viral-optimized branded images for news reels"""

    def __init__(self, config: dict):
        self.config = config
        self.width = config['video']['width']
        self.height = config['video']['height']
        self.styling = config['styling']
        self.branding = config['branding']
        self.fonts = self._load_fonts()

    def _load_fonts(self) -> dict:
        """Load fonts with Hindi/Devanagari support"""
        fonts = {}
        font_paths = [
            '/System/Library/Fonts/Supplemental/Devanagari Sangam MN.ttc',
            '/System/Library/Fonts/Supplemental/DevanagariMT.ttc',
        ]

        available_font = None
        for path in font_paths:
            if os.path.exists(path):
                available_font = path
                break

        try:
            if available_font:
                # Larger, bolder fonts for viral appeal
                fonts['mega'] = ImageFont.truetype(available_font, 95)      # Huge headline
                fonts['headline'] = ImageFont.truetype(available_font, 75)   # Main text
                fonts['description'] = ImageFont.truetype(available_font, 55) # Description
                fonts['small'] = ImageFont.truetype(available_font, 40)      # Small text
            else:
                fonts['mega'] = ImageFont.load_default()
                fonts['headline'] = ImageFont.load_default()
                fonts['description'] = ImageFont.load_default()
                fonts['small'] = ImageFont.load_default()
        except Exception as e:
            print(f"Font error: {e}")
            fonts['mega'] = ImageFont.load_default()
            fonts['headline'] = ImageFont.load_default()
            fonts['description'] = ImageFont.load_default()
            fonts['small'] = ImageFont.load_default()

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

    def _create_vibrant_gradient(self, color1: Tuple[int, int, int],
                                 color2: Tuple[int, int, int]) -> Image.Image:
        """Create a vibrant diagonal gradient"""
        base = Image.new('RGB', (self.width, self.height), 'white')
        draw = ImageDraw.Draw(base)

        for i in range(self.height):
            ratio = i / self.height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            draw.line([(0, i), (self.width, i)], fill=(r, g, b))

        return base

    def _wrap_text_smart(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
        """Smart text wrapping that preserves word boundaries"""
        words = text.split()
        lines = []
        current_line = []

        draw = ImageDraw.Draw(Image.new('RGB', (1, 1)))

        for word in words:
            test_line = current_line + [word]
            test_text = ' '.join(test_line)
            bbox = draw.textbbox((0, 0), test_text, font=font)

            if bbox[2] - bbox[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    lines.append(word)
                    current_line = []

        if current_line:
            lines.append(' '.join(current_line))

        return lines

    def create_reel_image_part(self, article_data: dict, output_path: str, show_title: bool = True) -> bool:
        """Create viral-optimized reel image - title or description part"""
        try:
            news_image = self._download_image(article_data['image_url'])
            if not news_image:
                return False

            # FULL SCREEN NEWS IMAGE with dark overlay
            news_image = news_image.resize((self.width, self.height), Image.Resampling.LANCZOS)

            # Enhance and darken for text readability
            enhancer = ImageEnhance.Brightness(news_image)
            base = enhancer.enhance(0.35)  # Very dark

            # Add gradient overlay for even better text contrast
            overlay = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 0))
            draw_overlay = ImageDraw.Draw(overlay)

            # Bottom to top gradient (darker at bottom where text is)
            for i in range(self.height):
                alpha = int(200 * (i / self.height))  # Darker at top
                draw_overlay.line([(0, i), (self.width, i)], fill=(0, 0, 0, alpha))

            base = base.convert('RGBA')
            base = Image.alpha_composite(base, overlay).convert('RGB')

            draw = ImageDraw.Draw(base)

            # VIBRANT CATEGORY PILL - Top corner
            category = article_data.get('category', 'NEWS').upper()
            category_colors = {
                'SPORTS': (255, 59, 48),
                'ENTERTAINMENT': (255, 149, 0),
                'TECHNOLOGY': (10, 215, 140),
                'GENERAL': (138, 99, 255),
                'NEWS': (255, 45, 85)
            }

            cat_color = category_colors.get(category, (255, 59, 48))

            # Smaller, corner badge
            cat_text = category
            bbox = draw.textbbox((0, 0), cat_text, font=self.fonts['small'])
            cat_w = (bbox[2] - bbox[0]) + 40
            cat_h = (bbox[3] - bbox[1]) + 20
            cat_x = 30
            cat_y = 40

            # Pill shape
            draw.rounded_rectangle(
                [(cat_x, cat_y), (cat_x + cat_w, cat_y + cat_h)],
                radius=cat_h // 2,
                fill=cat_color
            )

            text_x = cat_x + 20
            draw.text((text_x, cat_y + 8), cat_text, font=self.fonts['small'], fill=(255, 255, 255))

            # MAIN TEXT - Large, bold, centered
            if show_title:
                # TITLE PART - Extra large, punchy
                text = article_data['title']
                max_width = self.width - 100

                lines = self._wrap_text_smart(text, self.fonts['headline'], max_width)

                # Limit to 4 lines max for title
                lines = lines[:4]

            else:
                # DESCRIPTION PART - Slightly smaller
                text = article_data['description']
                max_width = self.width - 100

                lines = self._wrap_text_smart(text, self.fonts['description'], max_width)

                # Limit to 5 lines max
                lines = lines[:5]

            # Calculate total text height
            total_height = 0
            line_heights = []
            for line in lines:
                if show_title:
                    bbox = draw.textbbox((0, 0), line, font=self.fonts['headline'])
                else:
                    bbox = draw.textbbox((0, 0), line, font=self.fonts['description'])

                height = bbox[3] - bbox[1]
                line_heights.append(height)
                total_height += height + 15

            # Center text vertically in lower 60% of screen
            start_y = int(self.height * 0.45)

            # Draw text with STRONG shadow for readability
            current_y = start_y
            for i, line in enumerate(lines):
                font_to_use = self.fonts['headline'] if show_title else self.fonts['description']

                bbox = draw.textbbox((0, 0), line, font=font_to_use)
                text_width = bbox[2] - bbox[0]

                # Center horizontally
                x = (self.width - text_width) // 2

                # TRIPLE shadow for maximum readability
                shadow_offset = 5

                # Outer shadow (heavy)
                draw.text((x + shadow_offset + 2, current_y + shadow_offset + 2),
                         line, font=font_to_use, fill=(0, 0, 0))

                # Mid shadow
                draw.text((x + shadow_offset, current_y + shadow_offset),
                         line, font=font_to_use, fill=(0, 0, 0))

                # Inner shadow
                draw.text((x + 2, current_y + 2),
                         line, font=font_to_use, fill=(0, 0, 0))

                # Main text - BRIGHT WHITE
                draw.text((x, current_y), line, font=font_to_use, fill=(255, 255, 255))

                current_y += line_heights[i] + 15

            # BRAND LOGO at bottom - Modern minimal style
            brand_y = self.height - 100
            brand_text = self.branding['brand_name']

            bbox = draw.textbbox((0, 0), brand_text, font=self.fonts['small'])
            brand_w = (bbox[2] - bbox[0]) + 50
            brand_h = (bbox[3] - bbox[1]) + 20
            brand_x = (self.width - brand_w) // 2

            # Semi-transparent white pill
            draw.rounded_rectangle(
                [(brand_x, brand_y), (brand_x + brand_w, brand_y + brand_h)],
                radius=brand_h // 2,
                fill=(255, 255, 255, 200)
            )

            text_x = brand_x + 25
            draw.text((text_x, brand_y + 8), brand_text,
                     font=self.fonts['small'], fill=(0, 0, 0))

            # Save
            base.save(output_path, quality=95, optimize=True)
            return True

        except Exception as e:
            print(f"Error creating viral image: {e}")
            import traceback
            traceback.print_exc()
            return False

    def create_reel_image(self, article_data: dict, output_path: str) -> bool:
        """Fallback for compatibility"""
        return self.create_reel_image_part(article_data, output_path, show_title=True)
