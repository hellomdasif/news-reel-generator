"""
Image Creator - FINAL PROFESSIONAL DESIGN
Matching your screenshot: Image in rounded box, clean text sections
"""

import os
import io
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from typing import Tuple, List, Optional


class ImageCreator:
    """Creates professional news reels matching the reference design"""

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
                fonts['headline'] = ImageFont.truetype(available_font, 70)
                fonts['description'] = ImageFont.truetype(available_font, 52)
                fonts['small'] = ImageFont.truetype(available_font, 38)
            else:
                fonts['headline'] = ImageFont.load_default()
                fonts['description'] = ImageFont.load_default()
                fonts['small'] = ImageFont.load_default()
        except:
            fonts['headline'] = ImageFont.load_default()
            fonts['description'] = ImageFont.load_default()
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

    def _wrap_text_complete(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
        """Wrap text and ensure no incomplete words"""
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
        """Create reel image matching the reference screenshot design"""
        try:
            news_image = self._download_image(article_data['image_url'])
            if not news_image:
                return False

            # === BACKGROUND: Dark gradient ===
            canvas = Image.new('RGB', (self.width, self.height), (30, 30, 30))
            draw_bg = ImageDraw.Draw(canvas)

            # Subtle gradient background
            for i in range(self.height):
                ratio = i / self.height
                gray_val = int(30 + (50 * ratio))
                draw_bg.line([(0, i), (self.width, i)], fill=(gray_val, gray_val, gray_val))

            # === TOP SECTION: Rounded image box ===
            image_box_margin = 40
            image_box_height = int(self.height * 0.40)
            image_box_y = 140

            # Resize and crop news image
            news_image = news_image.resize((self.width - image_box_margin * 2, image_box_height),
                                          Image.Resampling.LANCZOS)

            # Enhance image
            enhancer = ImageEnhance.Brightness(news_image)
            news_image = enhancer.enhance(1.15)
            enhancer = ImageEnhance.Contrast(news_image)
            news_image = enhancer.enhance(1.2)

            # Create rounded mask for image
            mask = Image.new('L', (news_image.width, news_image.height), 0)
            mask_draw = ImageDraw.Draw(mask)
            mask_draw.rounded_rectangle(
                [(0, 0), (news_image.width, news_image.height)],
                radius=30,
                fill=255
            )

            # Paste image with rounded corners
            canvas.paste(news_image, (image_box_margin, image_box_y), mask)

            # Add white border around image
            draw = ImageDraw.Draw(canvas)
            draw.rounded_rectangle(
                [(image_box_margin - 5, image_box_y - 5),
                 (self.width - image_box_margin + 5, image_box_y + image_box_height + 5)],
                radius=35,
                outline=(255, 255, 255),
                width=5
            )

            # === CATEGORY BADGE - Top center ===
            category = article_data.get('category', 'NEWS').upper()
            category_colors = {
                'SPORTS': (255, 59, 48),
                'ENTERTAINMENT': (255, 149, 0),
                'TECHNOLOGY': (10, 215, 140),
                'GENERAL': (138, 99, 255),
                'NEWS': (255, 45, 85)
            }
            cat_color = category_colors.get(category, (255, 59, 48))

            bbox = draw.textbbox((0, 0), category, font=self.fonts['small'])
            cat_w = (bbox[2] - bbox[0]) + 50
            cat_h = (bbox[3] - bbox[1]) + 20
            cat_x = (self.width - cat_w) // 2
            cat_y = 60

            draw.rounded_rectangle(
                [(cat_x, cat_y), (cat_x + cat_w, cat_y + cat_h)],
                radius=cat_h // 2,
                fill=cat_color
            )

            text_x = cat_x + 25
            draw.text((text_x, cat_y + 8), category, font=self.fonts['small'], fill=(255, 255, 255))

            # === TEXT SECTION - Below image ===
            text_section_y = image_box_y + image_box_height + 40
            text_section_height = self.height - text_section_y - 120

            # Black box for text
            text_box_margin = 50
            draw.rounded_rectangle(
                [(text_box_margin, text_section_y),
                 (self.width - text_box_margin, text_section_y + text_section_height)],
                radius=25,
                fill=(0, 0, 0)
            )

            # Text content
            max_text_width = self.width - text_box_margin * 2 - 60

            if show_title:
                # TITLE
                lines = self._wrap_text_complete(article_data['title'],
                                                 self.fonts['headline'], max_text_width)
                lines = lines[:4]  # Max 4 lines
                font_to_use = self.fonts['headline']
            else:
                # DESCRIPTION - truncate incomplete words
                text = article_data['description']
                lines = self._wrap_text_complete(text, self.fonts['description'], max_text_width)

                # Ensure last line is complete (remove if ends with incomplete word)
                if lines and len(lines) > 6:
                    lines = lines[:6]
                    # Check if last word seems incomplete (very short or single char)
                    last_line = lines[-1]
                    last_word = last_line.split()[-1] if last_line.split() else ""
                    if len(last_word) <= 2:  # Likely incomplete
                        # Remove last word
                        words = last_line.split()[:-1]
                        if words:
                            lines[-1] = ' '.join(words)
                        else:
                            lines = lines[:-1]

                font_to_use = self.fonts['description']

            # Draw text centered in black box
            current_y = text_section_y + 40

            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=font_to_use)
                text_width = bbox[2] - bbox[0]
                x = (self.width - text_width) // 2

                # Shadow
                draw.text((x + 3, current_y + 3), line, font=font_to_use, fill=(50, 50, 50))
                # Main text
                draw.text((x, current_y), line, font=font_to_use, fill=(255, 255, 255))

                current_y += (bbox[3] - bbox[1]) + 15

            # === BRAND - Bottom ===
            brand_text = self.branding['brand_name']
            brand_y = self.height - 90

            bbox = draw.textbbox((0, 0), brand_text, font=self.fonts['small'])
            brand_w = (bbox[2] - bbox[0]) + 50
            brand_h = (bbox[3] - bbox[1]) + 20
            brand_x = (self.width - brand_w) // 2

            draw.rounded_rectangle(
                [(brand_x, brand_y), (brand_x + brand_w, brand_y + brand_h)],
                radius=brand_h // 2,
                fill=(255, 255, 255)
            )

            text_x = brand_x + 25
            draw.text((text_x, brand_y + 8), brand_text, font=self.fonts['small'], fill=(0, 0, 0))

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
