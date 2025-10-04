"""
Image Creator - PERFECT DESIGN
Better colors, centered text, optimized layout
"""

import os
import io
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from typing import Tuple, List, Optional


class ImageCreator:
    """Creates perfect viral news reels"""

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
                fonts['headline'] = ImageFont.truetype(available_font, 68)
                fonts['description'] = ImageFont.truetype(available_font, 50)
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
        """Wrap text ensuring no incomplete words"""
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

    def _draw_text_with_stroke_and_glow(self, canvas: Image.Image, draw: ImageDraw.Draw,
                                        position: Tuple[int, int], text: str,
                                        font: ImageFont.FreeTypeFont,
                                        fill_color: Tuple[int, int, int] = (255, 255, 255),
                                        stroke_color: Tuple[int, int, int] = (0, 0, 0),
                                        stroke_width: int = 3,
                                        glow: bool = True):
        """Draw text with stroke/outline and optional glow for better readability"""
        x, y = position

        # Add glow effect by creating a blurred layer
        if glow:
            glow_layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
            glow_draw = ImageDraw.Draw(glow_layer)
            # Draw glow with semi-transparent white
            for offset in range(8, 0, -2):
                alpha = int(40 - offset * 3)
                glow_draw.text((x, y), text, font=font, fill=(255, 255, 255, alpha))
            # Blur the glow
            glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=4))
            # Composite glow onto canvas
            canvas.paste(glow_layer, (0, 0), glow_layer)

        # Draw stroke by drawing text in multiple positions
        for adj_x in range(-stroke_width, stroke_width + 1):
            for adj_y in range(-stroke_width, stroke_width + 1):
                if adj_x != 0 or adj_y != 0:
                    draw.text((x + adj_x, y + adj_y), text, font=font, fill=stroke_color)
        # Draw main text on top
        draw.text((x, y), text, font=font, fill=fill_color)

    def _is_breaking_news(self, article_data: dict) -> bool:
        """Check if article is breaking/viral news"""
        breaking_keywords = ['breaking', 'viral', 'ब्रेकिंग', 'वायरल', 'exclusive', 'एक्सक्लूसिव',
                            'urgent', 'तत्काल', 'shocking', 'सनसनी']
        title_lower = article_data['title'].lower()
        desc_lower = article_data.get('description', '').lower()

        return any(keyword in title_lower or keyword in desc_lower for keyword in breaking_keywords)

    def create_reel_image_part(self, article_data: dict, output_path: str, show_title: bool = True) -> bool:
        """Create reel image with better colors and centered text"""
        try:
            news_image = self._download_image(article_data['image_url'])
            if not news_image:
                return False

            # === BETTER COLOR SCHEME ===
            category = article_data.get('category', 'NEWS').upper()

            # Improved gradient colors - vibrant but not too loud
            category_gradients = {
                'SPORTS': {
                    'badge': (220, 38, 38),      # Deep red
                    'bg_start': (45, 45, 50),    # Dark charcoal
                    'bg_end': (25, 25, 30)       # Darker charcoal
                },
                'ENTERTAINMENT': {
                    'badge': (255, 140, 0),      # Vibrant orange
                    'bg_start': (45, 45, 50),
                    'bg_end': (25, 25, 30)
                },
                'TECHNOLOGY': {
                    'badge': (16, 185, 129),     # Modern teal/green
                    'bg_start': (45, 45, 50),
                    'bg_end': (25, 25, 30)
                },
                'GENERAL': {
                    'badge': (124, 58, 237),     # Purple
                    'bg_start': (45, 45, 50),
                    'bg_end': (25, 25, 30)
                },
                'NEWS': {
                    'badge': (239, 68, 68),      # Bright red
                    'bg_start': (45, 45, 50),
                    'bg_end': (25, 25, 30)
                }
            }

            colors = category_gradients.get(category, category_gradients['NEWS'])

            # === CREATE BACKGROUND: Subtle dark gradient ===
            canvas = Image.new('RGB', (self.width, self.height), (30, 30, 35))
            draw_bg = ImageDraw.Draw(canvas)

            # Subtle gradient
            for i in range(self.height):
                ratio = i / self.height
                r = int(colors['bg_start'][0] * (1 - ratio) + colors['bg_end'][0] * ratio)
                g = int(colors['bg_start'][1] * (1 - ratio) + colors['bg_end'][1] * ratio)
                b = int(colors['bg_start'][2] * (1 - ratio) + colors['bg_end'][2] * ratio)
                draw_bg.line([(0, i), (self.width, i)], fill=(r, g, b))

            # === IMAGE BOX: Rounded with border ===
            image_box_margin = 35
            image_box_height = int(self.height * 0.42)
            image_box_y = 130

            # Resize image
            news_image = news_image.resize((self.width - image_box_margin * 2, image_box_height),
                                          Image.Resampling.LANCZOS)

            # Enhance
            enhancer = ImageEnhance.Brightness(news_image)
            news_image = enhancer.enhance(1.2)
            enhancer = ImageEnhance.Contrast(news_image)
            news_image = enhancer.enhance(1.25)

            # Rounded mask
            mask = Image.new('L', (news_image.width, news_image.height), 0)
            mask_draw = ImageDraw.Draw(mask)
            mask_draw.rounded_rectangle(
                [(0, 0), (news_image.width, news_image.height)],
                radius=25,
                fill=255
            )

            # Paste with rounded corners
            canvas.paste(news_image, (image_box_margin, image_box_y), mask)

            # White border
            draw = ImageDraw.Draw(canvas)
            draw.rounded_rectangle(
                [(image_box_margin - 4, image_box_y - 4),
                 (self.width - image_box_margin + 4, image_box_y + image_box_height + 4)],
                radius=29,
                outline=(255, 255, 255),
                width=4
            )

            # === CATEGORY BADGE - Top center ===
            # Check if breaking news
            is_breaking = self._is_breaking_news(article_data)
            display_category = "🔴 BREAKING" if is_breaking else category

            bbox = draw.textbbox((0, 0), display_category, font=self.fonts['small'])
            cat_w = (bbox[2] - bbox[0]) + 50
            cat_h = (bbox[3] - bbox[1]) + 20
            cat_x = (self.width - cat_w) // 2
            cat_y = 50

            # Pulsing red for breaking news
            badge_color = (255, 0, 0) if is_breaking else colors['badge']

            draw.rounded_rectangle(
                [(cat_x, cat_y), (cat_x + cat_w, cat_y + cat_h)],
                radius=cat_h // 2,
                fill=badge_color
            )

            text_x = cat_x + 25
            draw.text((text_x, cat_y + 8), display_category, font=self.fonts['small'], fill=(255, 255, 255))

            # === TEXT SECTION - CENTERED PROPERLY ===
            text_section_y = image_box_y + image_box_height + 50
            text_section_height = self.height - text_section_y - 100

            # Black rounded box for text
            text_box_margin = 45
            draw.rounded_rectangle(
                [(text_box_margin, text_section_y),
                 (self.width - text_box_margin, text_section_y + text_section_height)],
                radius=25,
                fill=(15, 15, 20)
            )

            # Text content - CENTERED VERTICALLY IN BOX
            max_text_width = self.width - text_box_margin * 2 - 50

            if show_title:
                # TITLE
                lines = self._wrap_text_complete(article_data['title'],
                                                 self.fonts['headline'], max_text_width)
                lines = lines[:4]
                font_to_use = self.fonts['headline']
            else:
                # DESCRIPTION
                text = article_data['description']
                lines = self._wrap_text_complete(text, self.fonts['description'], max_text_width)

                # Remove incomplete last word if exists
                if lines and len(lines) > 6:
                    lines = lines[:6]
                    last_line = lines[-1]
                    last_word = last_line.split()[-1] if last_line.split() else ""
                    if len(last_word) <= 2:
                        words = last_line.split()[:-1]
                        if words:
                            lines[-1] = ' '.join(words)
                        else:
                            lines = lines[:-1]

                font_to_use = self.fonts['description']

            # Calculate total text height for centering (increased spacing)
            line_spacing = 20  # Increased from 12 to 20
            total_text_height = 0
            line_heights = []
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=font_to_use)
                height = bbox[3] - bbox[1]
                line_heights.append(height)
                total_text_height += height + line_spacing

            # Center vertically in text box
            start_y = text_section_y + (text_section_height - total_text_height) // 2

            # Draw centered text with stroke and glow for better readability
            current_y = start_y
            for i, line in enumerate(lines):
                bbox = draw.textbbox((0, 0), line, font=font_to_use)
                text_width = bbox[2] - bbox[0]
                x = (self.width - text_width) // 2  # Center horizontally

                # Draw text with stroke and glow
                self._draw_text_with_stroke_and_glow(canvas, draw, (x, current_y), line, font_to_use,
                                                    fill_color=(255, 255, 255),
                                                    stroke_color=(0, 0, 0),
                                                    stroke_width=3,
                                                    glow=True)

                current_y += line_heights[i] + line_spacing

            # === BRAND - Bottom ===
            brand_text = self.branding['brand_name']
            brand_y = self.height - 75

            bbox = draw.textbbox((0, 0), brand_text, font=self.fonts['small'])
            brand_w = (bbox[2] - bbox[0]) + 50
            brand_h = (bbox[3] - bbox[1]) + 18
            brand_x = (self.width - brand_w) // 2

            draw.rounded_rectangle(
                [(brand_x, brand_y), (brand_x + brand_w, brand_y + brand_h)],
                radius=brand_h // 2,
                fill=(255, 255, 255)
            )

            text_x = brand_x + 25
            draw.text((text_x, brand_y + 7), brand_text, font=self.fonts['small'], fill=(0, 0, 0))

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
