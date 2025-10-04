"""
Image Creator - PROFESSIONAL VIRAL DESIGN
Maximum space utilization, complete text, eye-catching layout
"""

import os
import io
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from typing import Tuple, List, Optional


class ImageCreator:
    """Creates professional viral news reels with optimal space usage"""

    def __init__(self, config: dict):
        self.config = config
        self.width = config['video']['width']
        self.height = config['video']['height']
        self.styling = config['styling']
        self.branding = config['branding']
        self.fonts = self._load_fonts()

    def _load_fonts(self) -> dict:
        """Load bold Hindi fonts"""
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
                fonts['huge'] = ImageFont.truetype(available_font, 85)
                fonts['big'] = ImageFont.truetype(available_font, 65)
                fonts['medium'] = ImageFont.truetype(available_font, 50)
                fonts['small'] = ImageFont.truetype(available_font, 38)
            else:
                fonts['huge'] = ImageFont.load_default()
                fonts['big'] = ImageFont.load_default()
                fonts['medium'] = ImageFont.load_default()
                fonts['small'] = ImageFont.load_default()
        except:
            fonts['huge'] = ImageFont.load_default()
            fonts['big'] = ImageFont.load_default()
            fonts['medium'] = ImageFont.load_default()
            fonts['small'] = ImageFont.load_default()

        return fonts

    def _download_image(self, url: str) -> Optional[Image.Image]:
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return Image.open(io.BytesIO(response.content))
        except Exception as e:
            print(f"Error: {e}")
            return None

    def _wrap_text_precise(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
        """Precise text wrapping - ensures complete sentences"""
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

        if current_line:
            lines.append(' '.join(current_line))

        return lines

    def create_reel_image_part(self, article_data: dict, output_path: str, show_title: bool = True) -> bool:
        """Create viral reel with MAXIMUM space utilization"""
        try:
            news_image = self._download_image(article_data['image_url'])
            if not news_image:
                return False

            # === STEP 1: CREATE SPLIT-SCREEN LAYOUT ===
            # Top 50%: Bright, clear image
            # Bottom 50%: Gradient background for text

            # Resize and enhance image
            news_image = news_image.resize((self.width, self.height), Image.Resampling.LANCZOS)

            # Enhance brightness and contrast for top half
            enhancer = ImageEnhance.Brightness(news_image)
            bright_image = enhancer.enhance(1.1)
            enhancer = ImageEnhance.Contrast(bright_image)
            bright_image = enhancer.enhance(1.2)

            # Create canvas
            canvas = Image.new('RGB', (self.width, self.height), (0, 0, 0))

            # === TOP HALF: BRIGHT IMAGE ===
            top_half_height = int(self.height * 0.50)
            top_section = bright_image.crop((0, 0, self.width, top_half_height))
            canvas.paste(top_section, (0, 0))

            # === BOTTOM HALF: VIBRANT GRADIENT ===
            category = article_data.get('category', 'NEWS').upper()

            # Category-specific gradients
            gradients = {
                'SPORTS': [(255, 59, 48), (255, 20, 20)],       # Red gradient
                'ENTERTAINMENT': [(255, 149, 0), (255, 100, 0)], # Orange gradient
                'TECHNOLOGY': [(10, 215, 140), (0, 180, 100)],   # Green gradient
                'GENERAL': [(138, 99, 255), (100, 60, 220)],     # Purple gradient
                'NEWS': [(255, 45, 85), (220, 20, 60)]           # Pink gradient
            }

            grad_colors = gradients.get(category, gradients['NEWS'])

            # Create gradient for bottom half
            for i in range(top_half_height, self.height):
                ratio = (i - top_half_height) / (self.height - top_half_height)
                r = int(grad_colors[0][0] * (1 - ratio) + grad_colors[1][0] * ratio)
                g = int(grad_colors[0][1] * (1 - ratio) + grad_colors[1][1] * ratio)
                b = int(grad_colors[0][2] * (1 - ratio) + grad_colors[1][2] * ratio)

                draw_temp = ImageDraw.Draw(canvas)
                draw_temp.line([(0, i), (self.width, i)], fill=(r, g, b))

            draw = ImageDraw.Draw(canvas)

            # === CATEGORY BADGE - Top right corner ===
            cat_text = category
            cat_color = grad_colors[0]

            bbox = draw.textbbox((0, 0), cat_text, font=self.fonts['small'])
            cat_w = (bbox[2] - bbox[0]) + 40
            cat_h = (bbox[3] - bbox[1]) + 16
            cat_x = self.width - cat_w - 30
            cat_y = 30

            draw.rounded_rectangle(
                [(cat_x, cat_y), (cat_x + cat_w, cat_y + cat_h)],
                radius=cat_h // 2,
                fill=(255, 255, 255)
            )

            text_x = cat_x + 20
            draw.text((text_x, cat_y + 6), cat_text, font=self.fonts['small'], fill=cat_color)

            # === MAIN TEXT - BOTTOM SECTION ===
            text_start_y = top_half_height + 60
            max_text_width = self.width - 80  # 40px padding each side

            if show_title:
                # TITLE - Large, bold
                lines = self._wrap_text_precise(article_data['title'], self.fonts['big'], max_text_width)
                # Show up to 6 lines for title
                lines = lines[:6]
                font_to_use = self.fonts['big']

            else:
                # DESCRIPTION - Complete text
                lines = self._wrap_text_precise(article_data['description'], self.fonts['medium'], max_text_width)
                # Show up to 8 lines for description
                lines = lines[:8]
                font_to_use = self.fonts['medium']

            # Draw text with shadow
            current_y = text_start_y
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=font_to_use)
                text_width = bbox[2] - bbox[0]
                x = (self.width - text_width) // 2  # Center

                # Strong shadow
                shadow_offset = 4
                draw.text((x + shadow_offset, current_y + shadow_offset),
                         line, font=font_to_use, fill=(0, 0, 0, 200))

                # Main text - WHITE
                draw.text((x, current_y), line, font=font_to_use, fill=(255, 255, 255))

                current_y += (bbox[3] - bbox[1]) + 12

            # === BRAND - Bottom center ===
            brand_text = self.branding['brand_name']
            brand_y = self.height - 80

            bbox = draw.textbbox((0, 0), brand_text, font=self.fonts['small'])
            brand_w = (bbox[2] - bbox[0]) + 50
            brand_h = (bbox[3] - bbox[1]) + 20
            brand_x = (self.width - brand_w) // 2

            draw.rounded_rectangle(
                [(brand_x, brand_y), (brand_x + brand_w, brand_y + brand_h)],
                radius=brand_h // 2,
                fill=(255, 255, 255, 230)
            )

            text_x = brand_x + 25
            draw.text((text_x, brand_y + 8), brand_text,
                     font=self.fonts['small'], fill=(0, 0, 0))

            # Save
            canvas.save(output_path, quality=95, optimize=True)
            return True

        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

    def create_reel_image(self, article_data: dict, output_path: str) -> bool:
        return self.create_reel_image_part(article_data, output_path, show_title=True)
