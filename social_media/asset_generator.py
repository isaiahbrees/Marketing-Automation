"""
Social media visual asset generator using Pillow.
Creates 1080x1080 branded PNG images for each post with 4 distinct template styles:
  - service   : navy gradient, orange accent bar — for service highlights & emergency posts
  - tip       : white/light blue, clean layout — for educational tips & culture posts
  - testimonial: dark navy with quote styling — for customer testimonials
  - promo     : orange gradient — for seasonal promotions
"""

import os
import textwrap
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1080
FONT_DIR = Path("output/fonts")
FONT_DIR.mkdir(parents=True, exist_ok=True)

# Remote font sources (DejaVu is open-source and reliable)
FONT_SOURCES = {
    "bold": "https://github.com/dejavu-fonts/dejavu-fonts/raw/master/ttf/DejaVuSans-Bold.ttf",
    "regular": "https://github.com/dejavu-fonts/dejavu-fonts/raw/master/ttf/DejaVuSans.ttf",
    "oblique": "https://github.com/dejavu-fonts/dejavu-fonts/raw/master/ttf/DejaVuSans-Oblique.ttf",
}

# System font fallback paths
SYSTEM_BOLD_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]
SYSTEM_REGULAR_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/Library/Fonts/Arial.ttf",
]


def _download_font(variant: str) -> Path:
    """Download a font file from GitHub if not already cached."""
    dest = FONT_DIR / f"DejaVuSans-{variant.capitalize()}.ttf"
    if dest.exists():
        return dest
    url = FONT_SOURCES.get(variant, FONT_SOURCES["regular"])
    try:
        print(f"    Downloading {variant} font...")
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        dest.write_bytes(r.content)
        return dest
    except Exception as e:
        print(f"    Font download failed: {e}")
        return None


def _get_font_path(bold: bool = False) -> str | None:
    """Return path to best available font."""
    # 1. Try cached download
    variant = "bold" if bold else "regular"
    cached = FONT_DIR / f"DejaVuSans-{variant.capitalize()}.ttf"
    if cached.exists():
        return str(cached)

    # 2. Try system fonts
    candidates = SYSTEM_BOLD_FONTS if bold else SYSTEM_REGULAR_FONTS
    for path in candidates:
        if os.path.exists(path):
            return path

    # 3. Download
    downloaded = _download_font(variant)
    if downloaded and downloaded.exists():
        return str(downloaded)

    return None


_font_cache: dict[str, ImageFont.FreeTypeFont] = {}


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Return a cached ImageFont at the requested size."""
    key = f"{'b' if bold else 'r'}{size}"
    if key in _font_cache:
        return _font_cache[key]
    path = _get_font_path(bold)
    if path:
        try:
            f = ImageFont.truetype(path, size)
            _font_cache[key] = f
            return f
        except Exception:
            pass
    f = ImageFont.load_default()
    _font_cache[key] = f
    return f


def _hex(color: str):
    """Convert hex string to (R, G, B) tuple."""
    c = color.lstrip("#")
    return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))


def _gradient_bg(w: int, h: int, top_hex: str, bottom_hex: str) -> Image.Image:
    """Create a vertical gradient Image."""
    img = Image.new("RGB", (w, h))
    r1, g1, b1 = _hex(top_hex)
    r2, g2, b2 = _hex(bottom_hex)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        ratio = y / h
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return img


def _wrap_text(text: str, width_chars: int) -> list[str]:
    """Wrap text to a given character width."""
    return textwrap.wrap(text, width=width_chars)


def _draw_text_shadow(draw, x, y, text, font, fill, shadow_color=(0, 0, 0, 80), offset=2):
    """Draw text with a subtle drop shadow."""
    draw.text((x + offset, y + offset), text, font=font, fill=shadow_color)
    draw.text((x, y), text, font=font, fill=fill)


def _draw_multiline(draw, lines: list[str], x: int, y: int, font,
                    fill, line_spacing: int = 8) -> int:
    """Draw multiple lines; returns the y-position after the last line."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=font)
        y += (bbox[3] - bbox[1]) + line_spacing
    return y


def _add_star_rating(draw, x: int, y: int, stars: int = 5, size: int = 36, color: str = "#FFD700"):
    """Draw star characters as a rating."""
    star_font = _font(size, bold=True)
    stars_text = "★" * stars + "☆" * (5 - stars)
    draw.text((x, y), stars_text, font=star_font, fill=_hex(color))


# ── Template 1: SERVICE (navy gradient + orange accent) ───────────────────────

def _template_service(post: dict, brand: dict, post_num: int) -> Image.Image:
    img = _gradient_bg(WIDTH, HEIGHT, brand["primary_color"], brand["primary_color_dark"])
    draw = ImageDraw.Draw(img)

    # Orange left accent bar
    draw.rectangle([(0, 0), (10, HEIGHT)], fill=_hex(brand["accent_color"]))

    # Top orange thin line
    draw.rectangle([(0, 0), (WIDTH, 8)], fill=_hex(brand["accent_color"]))

    # Company name header area
    header_h = 140
    draw.rectangle([(0, 0), (WIDTH, header_h)],
                   fill=(*_hex(brand["primary_color_dark"]), 180))

    logo_font = _font(42, bold=True)
    draw.text((55, 28), "LEGACY MECHANICAL", font=logo_font,
              fill=_hex(brand["accent_color"]))

    tagline_font = _font(24)
    draw.text((58, 82), "Noblesville's Most Trusted HVAC & Plumbing", font=tagline_font,
              fill=(*_hex(brand["white"]), 210))

    # Divider line
    draw.rectangle([(50, 150), (WIDTH - 50, 154)], fill=_hex(brand["accent_color"]))

    # Category label
    cat_font = _font(26, bold=True)
    category = post.get("category", "Service Highlight").upper()
    draw.text((58, 168), f"▸ {category}", font=cat_font, fill=_hex(brand["accent_color"]))

    # Headline
    headline = post.get("headline", "Expert HVAC Service You Can Trust")
    headline_font = _font(58, bold=True)
    lines = _wrap_text(headline, 22)
    y = 220
    for line in lines[:3]:
        _draw_text_shadow(draw, 58, y, line, headline_font, _hex(brand["white"]))
        bbox = draw.textbbox((0, 0), line, font=headline_font)
        y += (bbox[3] - bbox[1]) + 10

    # Caption excerpt (first 120 chars)
    caption = post.get("caption", "")
    excerpt = caption[:160] + ("..." if len(caption) > 160 else "")
    body_font = _font(30)
    body_lines = _wrap_text(excerpt, 38)
    y = max(y + 20, 460)
    for line in body_lines[:6]:
        draw.text((58, y), line, font=body_font, fill=(*_hex(brand["white"]), 230))
        bbox = draw.textbbox((0, 0), line, font=body_font)
        y += (bbox[3] - bbox[1]) + 8

    # CTA area
    cta_y = HEIGHT - 200
    draw.rectangle([(50, cta_y), (WIDTH - 50, cta_y + 70)],
                   fill=_hex(brand["accent_color"]))
    cta_text = post.get("cta", "Call us today!")
    cta_font = _font(32, bold=True)
    bbox = draw.textbbox((0, 0), cta_text, font=cta_font)
    cta_x = (WIDTH - (bbox[2] - bbox[0])) // 2
    draw.text((cta_x, cta_y + 18), cta_text, font=cta_font, fill=_hex(brand["white"]))

    # Footer
    footer_y = HEIGHT - 110
    draw.rectangle([(0, footer_y), (WIDTH, HEIGHT)],
                   fill=_hex(brand["primary_color_dark"]))
    footer_font = _font(28, bold=True)
    draw.text((58, footer_y + 18), f"📞 {brand.get('phone', '317-219-7626')}",
              font=footer_font, fill=_hex(brand["accent_color"]))
    draw.text((58, footer_y + 58), f"🌐 legacyheatandcool.com",
              font=footer_font, fill=_hex(brand["white"]))

    # Post number badge
    badge_font = _font(22, bold=True)
    draw.ellipse([(WIDTH - 80, 10), (WIDTH - 10, 80)],
                 fill=_hex(brand["accent_color"]))
    draw.text((WIDTH - 63, 28), f"#{post_num:02}", font=badge_font,
              fill=_hex(brand["white"]))

    return img


# ── Template 2: TIP (white/light blue, clean editorial) ───────────────────────

def _template_tip(post: dict, brand: dict, post_num: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), _hex(brand["off_white"]))
    draw = ImageDraw.Draw(img)

    # Navy top bar
    top_h = 160
    draw.rectangle([(0, 0), (WIDTH, top_h)], fill=_hex(brand["primary_color"]))

    # Orange accent stripe on left
    draw.rectangle([(0, 0), (16, HEIGHT)], fill=_hex(brand["accent_color"]))

    # Category in top bar
    cat_font = _font(28, bold=True)
    category = post.get("category", "Pro Tip").upper()
    draw.text((50, 20), category, font=cat_font, fill=_hex(brand["accent_color"]))

    logo_font = _font(36, bold=True)
    draw.text((50, 60), "LEGACY MECHANICAL", font=logo_font, fill=_hex(brand["white"]))

    tagline_font = _font(22)
    draw.text((52, 108), "Hamilton County's Trusted HVAC Experts", font=tagline_font,
              fill=(*_hex(brand["white"]), 200))

    # Light divider under top bar
    draw.rectangle([(0, top_h), (WIDTH, top_h + 6)], fill=_hex(brand["accent_color"]))

    # Headline
    headline = post.get("headline", "Pro Tip from the Experts")
    headline_font = _font(52, bold=True)
    lines = _wrap_text(headline, 24)
    y = 200
    for line in lines[:3]:
        draw.text((50, y), line, font=headline_font, fill=_hex(brand["primary_color"]))
        bbox = draw.textbbox((0, 0), line, font=headline_font)
        y += (bbox[3] - bbox[1]) + 8

    # Horizontal rule
    draw.rectangle([(50, y + 14), (WIDTH - 50, y + 18)], fill=_hex(brand["accent_color"]))
    y += 40

    # Caption / body text
    caption = post.get("caption", "")
    excerpt = caption[:240] + ("..." if len(caption) > 240 else "")
    body_font = _font(30)
    body_lines = _wrap_text(excerpt, 38)
    for line in body_lines[:7]:
        draw.text((50, y), line, font=body_font, fill=_hex(brand["text_dark"]))
        bbox = draw.textbbox((0, 0), line, font=body_font)
        y += (bbox[3] - bbox[1]) + 8

    # CTA box
    cta_y = HEIGHT - 200
    draw.rectangle([(50, cta_y), (WIDTH - 50, cta_y + 70)],
                   fill=_hex(brand["primary_color"]))
    cta_text = post.get("cta", "Questions? Call us!")
    cta_font = _font(30, bold=True)
    bbox = draw.textbbox((0, 0), cta_text, font=cta_font)
    cta_x = (WIDTH - (bbox[2] - bbox[0])) // 2
    draw.text((cta_x, cta_y + 20), cta_text, font=cta_font,
              fill=_hex(brand["white"]))

    # Footer strip
    footer_y = HEIGHT - 108
    draw.rectangle([(0, footer_y), (WIDTH, HEIGHT)], fill=_hex(brand["light_gray"]))
    footer_font = _font(26, bold=True)
    draw.text((50, footer_y + 16), f"📞 317-219-7626  |  legacyheatandcool.com",
              font=footer_font, fill=_hex(brand["primary_color"]))
    draw.text((50, footer_y + 60), "Noblesville, IN  •  Serving Hamilton County for 25+ Years",
              font=_font(22), fill=_hex(brand["dark_gray"]))

    return img


# ── Template 3: TESTIMONIAL (dark navy with quote styling) ─────────────────────

def _template_testimonial(post: dict, brand: dict, post_num: int) -> Image.Image:
    img = _gradient_bg(WIDTH, HEIGHT, "#0A1628", brand["primary_color"])
    draw = ImageDraw.Draw(img)

    # Decorative elements: corner accents
    draw.rectangle([(0, 0), (6, HEIGHT)], fill=_hex(brand["accent_color"]))
    draw.rectangle([(0, 0), (WIDTH, 6)], fill=_hex(brand["accent_color"]))
    draw.rectangle([(WIDTH - 6, 0), (WIDTH, HEIGHT)], fill=_hex(brand["accent_color"]))
    draw.rectangle([(0, HEIGHT - 6), (WIDTH, HEIGHT)], fill=_hex(brand["accent_color"]))

    # Company name
    logo_font = _font(38, bold=True)
    draw.text((54, 30), "LEGACY MECHANICAL", font=logo_font,
              fill=_hex(brand["accent_color"]))

    tag_font = _font(22)
    draw.text((56, 80), "What Our Customers Say", font=tag_font,
              fill=(*_hex(brand["white"]), 180))

    # Large decorative quotation mark
    big_quote_font = _font(180, bold=True)
    draw.text((30, 100), "\u201c", font=big_quote_font,
              fill=(*_hex(brand["accent_color"]), 60))

    # Star rating
    _add_star_rating(draw, 58, 200, stars=5, size=48, color=brand["gold"])

    # Quote text
    caption = post.get("caption", "")
    # Find the quote in the caption if it exists
    quote_text = caption[:300]
    if "\u201c" in caption:
        start = caption.index("\u201c") + 1
        end = caption.index("\u201d") if "\u201d" in caption else start + 200
        quote_text = caption[start:end]

    quote_font = _font(34)
    quote_lines = _wrap_text(quote_text[:280], 32)
    y = 280
    for line in quote_lines[:7]:
        draw.text((58, y), line, font=quote_font,
                  fill=(*_hex(brand["white"]), 240))
        bbox = draw.textbbox((0, 0), line, font=quote_font)
        y += (bbox[3] - bbox[1]) + 10

    # Attribution / closing quote mark
    draw.rectangle([(58, y + 20), (300, y + 24)], fill=_hex(brand["accent_color"]))
    attr_font = _font(26)
    draw.text((58, y + 36), "\u2014 Verified Hamilton County Customer", font=attr_font,
              fill=(*_hex(brand["white"]), 160))

    # CTA
    cta_y = HEIGHT - 200
    draw.rectangle([(58, cta_y), (WIDTH - 58, cta_y + 68)],
                   fill=_hex(brand["accent_color"]))
    cta_text = post.get("cta", "Join hundreds of satisfied neighbors!")
    cta_font = _font(28, bold=True)
    bbox = draw.textbbox((0, 0), cta_text, font=cta_font)
    cta_x = (WIDTH - (bbox[2] - bbox[0])) // 2
    draw.text((cta_x, cta_y + 20), cta_text, font=cta_font,
              fill=_hex(brand["white"]))

    # Footer
    footer_y = HEIGHT - 110
    draw.rectangle([(0, footer_y), (WIDTH, HEIGHT)], fill=(0, 0, 0, 120))
    draw.text((58, footer_y + 14), f"📞 317-219-7626",
              font=_font(28, bold=True), fill=_hex(brand["accent_color"]))
    draw.text((58, footer_y + 60), "legacyheatandcool.com  |  25+ Years Serving You",
              font=_font(24), fill=(*_hex(brand["white"]), 200))

    return img


# ── Template 4: PROMO (warm orange gradient) ───────────────────────────────────

def _template_promo(post: dict, brand: dict, post_num: int) -> Image.Image:
    img = _gradient_bg(WIDTH, HEIGHT, brand["accent_color"], brand["accent_color_dark"])
    draw = ImageDraw.Draw(img)

    # Navy top band
    draw.rectangle([(0, 0), (WIDTH, 100)], fill=_hex(brand["primary_color"]))

    logo_font = _font(40, bold=True)
    draw.text((50, 22), "LEGACY MECHANICAL", font=logo_font, fill=_hex(brand["white"]))

    # "SPECIAL OFFER" badge
    badge_y = 130
    draw.rounded_rectangle([(50, badge_y), (450, badge_y + 60)],
                            radius=8, fill=_hex(brand["white"]))
    badge_font = _font(32, bold=True)
    draw.text((66, badge_y + 12), "✦ SPRING SPECIAL ✦", font=badge_font,
              fill=_hex(brand["primary_color"]))

    # Headline
    headline = post.get("headline", "Spring AC Tune-Up Deals!")
    headline_font = _font(64, bold=True)
    lines = _wrap_text(headline, 20)
    y = 230
    for line in lines[:3]:
        _draw_text_shadow(draw, 50, y, line, headline_font, _hex(brand["white"]),
                          shadow_color=(*_hex(brand["accent_color_dark"]), 120), offset=3)
        bbox = draw.textbbox((0, 0), line, font=headline_font)
        y += (bbox[3] - bbox[1]) + 12

    # Divider
    draw.rectangle([(50, y + 10), (WIDTH - 50, y + 14)],
                   fill=(*_hex(brand["white"]), 120))
    y += 34

    # Body text
    caption = post.get("caption", "")
    excerpt = caption[:200] + ("..." if len(caption) > 200 else "")
    body_font = _font(30)
    body_lines = _wrap_text(excerpt, 36)
    for line in body_lines[:6]:
        draw.text((50, y), line, font=body_font,
                  fill=(*_hex(brand["white"]), 240))
        bbox = draw.textbbox((0, 0), line, font=body_font)
        y += (bbox[3] - bbox[1]) + 8

    # Navy CTA box
    cta_y = HEIGHT - 215
    draw.rectangle([(50, cta_y), (WIDTH - 50, cta_y + 80)],
                   fill=_hex(brand["primary_color"]))
    cta_text = post.get("cta", "Call now to book your appointment!")
    cta_font = _font(30, bold=True)
    bbox = draw.textbbox((0, 0), cta_text, font=cta_font)
    cta_x = (WIDTH - (bbox[2] - bbox[0])) // 2
    draw.text((cta_x, cta_y + 24), cta_text, font=cta_font,
              fill=_hex(brand["white"]))

    # Footer
    footer_y = HEIGHT - 110
    draw.rectangle([(0, footer_y), (WIDTH, HEIGHT)], fill=_hex(brand["primary_color_dark"]))
    draw.text((50, footer_y + 14), "📞 317-219-7626",
              font=_font(28, bold=True), fill=_hex(brand["accent_color"]))
    draw.text((50, footer_y + 58), "legacyheatandcool.com  |  Noblesville, Indiana",
              font=_font(24), fill=(*_hex(brand["white"]), 210))

    return img


# ── Dispatcher ──────────────────────────────────────────────────────────────────

TEMPLATE_MAP = {
    "service": _template_service,
    "tip": _template_tip,
    "testimonial": _template_testimonial,
    "promo": _template_promo,
}


def generate_post_image(post: dict, brand: dict, output_dir: Path) -> Path:
    """Generate a single post image and save it. Returns the output path."""
    template_key = post.get("template", "service")
    func = TEMPLATE_MAP.get(template_key, _template_service)

    # Inject phone into brand for convenience
    brand = dict(brand)
    brand["phone"] = "317-219-7626"

    img = func(post, brand, post["id"])

    filename = f"post_{post['id']:02}_{template_key}.png"
    output_path = output_dir / filename
    img.save(str(output_path), "PNG", optimize=True)
    return output_path


def generate_all_assets(company: dict, posts: list[dict]) -> list[dict]:
    """
    Generate all post images and return a list of asset metadata dicts.
    """
    output_dir = Path("output/assets/posts")
    output_dir.mkdir(parents=True, exist_ok=True)
    brand = company["brand"]

    print(f"  Pre-loading fonts...")
    # Warm up font cache
    for size in [22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42, 52, 58, 64]:
        _font(size, bold=False)
        _font(size, bold=True)

    assets = []
    for i, post in enumerate(posts, 1):
        print(f"  Creating image {i:02}/{len(posts)}: {post.get('headline', '')[:45]}...")
        try:
            img_path = generate_post_image(post, brand, output_dir)
            assets.append({
                "post_id": post["id"],
                "filename": img_path.name,
                "path": str(img_path),
                "template": post.get("template", "service"),
                "category": post.get("category", ""),
            })
        except Exception as e:
            print(f"    ✗ Failed to generate image for post {post['id']}: {e}")

    print(f"  ✓ Created {len(assets)} image assets.")
    return assets
