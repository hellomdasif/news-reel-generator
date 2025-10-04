# 🎬 Automated News Reel Generator

Professional automated news reel generator for Facebook and Instagram Reels. Fetches viral Hindi news and creates stunning 9:16 video reels with branded overlays, animations, and viral captions.

## ✨ Features

- **🌍 Multi-Source News**: Fetches viral Hindi news from NewsAPI across multiple categories
- **🎨 Professional Design**: 
  - Rounded image boxes with elegant borders
  - Category-coded color badges
  - Text with stroke and glow effects for readability
  - BREAKING news detection with special red badge
  - Centered, well-spaced typography
- **🎬 Advanced Video Effects**:
  - Subtle zoom animation (1.0 to 1.05x)
  - Smooth fade transitions
  - Watermark throughout video
  - Whoosh sound effect on transitions
  - Background music support
- **📱 Social Media Ready**:
  - 1080x1920 resolution (Instagram/Facebook Reels)
  - Optimized 8-second duration (3.5s title + 4.5s description)
  - Viral-style Hindi captions with hashtags
  - JSON metadata for n8n workflow automation

## 🎯 Categories & Distribution

- 🎭 Entertainment (40%)
- ⚽ Sports (30%)
- 💻 Technology (20%)
- 📰 General/Breaking News (10%)

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- FFmpeg installed (`brew install ffmpeg` on macOS)
- NewsAPI key (get from [newsapi.org](https://newsapi.org))

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/news-reel-generator.git
cd news-reel-generator

# Install dependencies
pip install -r requirements.txt

# Configure NewsAPI key
# Edit config.json and add your API key
```

### Usage

```bash
# Generate 5 viral reels
python main.py -n 5

# Preview mode (images only, no video)
python main.py -n 3 --preview

# Skip JSON metadata
python main.py -n 10 --no-json

# Custom config file
python main.py -n 5 -c custom_config.json
```

## 📁 Project Structure

```
news-reel-generator/
├── src/
│   ├── news_fetcher.py      # NewsAPI integration
│   ├── image_creator.py     # Professional image generation
│   ├── video_generator.py   # FFmpeg video creation
│   ├── caption_generator.py # Viral caption generation
│   └── sound_generator.py   # Transition sound effects
├── output/                  # Generated reels
├── assets/                  # Brand assets
├── config.json             # Configuration
├── main.py                 # Main orchestrator
└── requirements.txt        # Dependencies
```

## ⚙️ Configuration

Edit `config.json` to customize:

```json
{
  "newsapi": {
    "api_key": "YOUR_API_KEY",
    "country": "in",
    "days_back": 2
  },
  "video": {
    "width": 1080,
    "height": 1920,
    "duration": 8,
    "fps": 30
  },
  "branding": {
    "brand_name": "DailyViralNews",
    "show_source": false
  },
  "music": {
    "enabled": false,
    "volume": 0.3
  }
}
```

## 🎨 Professional Enhancements

### Visual Quality
- ✅ 3px text stroke for enhanced readability
- ✅ Gaussian blur glow effect on text
- ✅ 20px line spacing for cleaner layout
- ✅ Smart text truncation (no incomplete words)
- ✅ Breaking news detection with red badge

### Video Production
- ✅ Subtle zoom animation (1.0 → 1.05)
- ✅ Smooth fade in/out transitions
- ✅ Semi-transparent watermark
- ✅ Programmatically generated whoosh sound
- ✅ Background music support
- ✅ Optimized pacing (3.5s + 4.5s)

## 🔄 n8n Workflow Integration

The generator outputs JSON metadata for each reel:

```json
{
  "video_path": "output/20251004_165543_entertainment_*.mp4",
  "caption": "🔥 Viral caption with hashtags...",
  "category": "entertainment",
  "timestamp": "2025-10-04T16:55:43",
  "hashtags": ["#Viral", "#Trending", "#बॉलीवॉड"]
}
```

Use this with n8n to:
1. Auto-upload to Facebook/Instagram
2. Schedule posts at optimal times
3. Track performance metrics
4. A/B test different caption styles

## 📊 Output Specifications

- **Resolution**: 1080x1920 (9:16 aspect ratio)
- **Duration**: 8 seconds (optimized for Reels)
- **Video Codec**: H.264 (MP4)
- **Audio Codec**: AAC
- **File Size**: ~2-3MB (perfect for social media)
- **Frame Rate**: 30 FPS

## 🛠️ Tech Stack

- **Python 3.8+** - Core language
- **Pillow (PIL)** - Image manipulation
- **FFmpeg** - Video encoding and effects
- **NumPy** - Audio generation
- **NewsAPI** - News content source
- **Requests** - HTTP client

## 📝 License

MIT License - Feel free to use for personal or commercial projects

## 🤝 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## 🐛 Issues

Found a bug? Please open an issue with:
- Description of the problem
- Steps to reproduce
- Expected vs actual behavior
- System info (OS, Python version, FFmpeg version)

## 🙏 Credits

- News data from [NewsAPI](https://newsapi.org)
- Devanagari fonts from macOS system fonts
- Built with ❤️ for viral content creators

---

**⚡ Pro Tip**: For best results, run during peak news hours (9-11 AM IST) to get the latest viral stories!
