#!/usr/bin/env python3
"""
Social Media Distribution Automation
Target: Legacy Mechanical — Noblesville, Indiana (Hamilton County)

Workflow:
  1. Load company profile (+ attempt live website scrape)
  2. Generate 30 branded social posts via Claude API (claude-opus-4-6)
  3. Create 30 PNG visual assets using Pillow (4 branded templates)
  4. Export everything to a professional Excel workbook (5 sheets)

Run:
  pip install -r requirements.txt
  cp .env.example .env   # add your ANTHROPIC_API_KEY
  python main.py
"""

import os
import sys
import json
import time
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def banner():
    print()
    print("=" * 65)
    print("  SOCIAL MEDIA AUTOMATION  —  Legacy Mechanical, Noblesville IN")
    print("  Powered by Claude API (claude-opus-4-6) + Pillow + openpyxl")
    print("=" * 65)
    print()


def check_env():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("❌  ANTHROPIC_API_KEY is not set.")
        print("    Copy .env.example to .env and add your API key.")
        print("    Get one at: https://console.anthropic.com/")
        sys.exit(1)


def ensure_dirs():
    for d in ["output/data", "output/assets/posts", "output/assets/stories", "output/fonts"]:
        Path(d).mkdir(parents=True, exist_ok=True)


def load_posts_cache() -> list[dict] | None:
    """Return cached posts if present (avoids re-calling API during dev)."""
    cache_path = Path("output/data/posts_cache.json")
    if cache_path.exists():
        try:
            with open(cache_path) as f:
                posts = json.load(f)
            print(f"  ✓ Loaded {len(posts)} posts from cache (delete to regenerate).")
            return posts
        except Exception:
            pass
    return None


def save_posts_cache(posts: list[dict]):
    cache_path = Path("output/data/posts_cache.json")
    with open(cache_path, "w") as f:
        json.dump(posts, f, indent=2)
    print(f"  ✓ Posts cached to {cache_path}")


def main():
    banner()
    check_env()
    ensure_dirs()

    # ── Step 1: Company data ─────────────────────────────────────────────────
    print("📊  Step 1/4 — Loading Company Profile")
    print("-" * 40)
    from config.settings import COMPANY_DATA
    from scraper.website_scraper import scrape_company_data
    company = scrape_company_data(COMPANY_DATA)
    print(f"  Company   : {company['name']}")
    print(f"  Address   : {company['city']}, {company['state']}")
    print(f"  Phone     : {company['phone']}")
    print(f"  Services  : {len(company['services'])} listed")
    print(f"  Data from : {company.get('data_source', 'pre-seeded')}")
    print()

    # ── Step 2: Generate content ─────────────────────────────────────────────
    print("✍️   Step 2/4 — Generating 30 Social Media Posts (Claude API)")
    print("-" * 40)
    posts = load_posts_cache()
    if posts is None:
        from social_media.content_generator import generate_monthly_content
        t0 = time.time()
        posts = generate_monthly_content(company)
        elapsed = time.time() - t0
        print(f"  Time: {elapsed:.1f}s")
        save_posts_cache(posts)

    if not posts:
        print("❌  No posts returned from Claude. Check your API key and try again.")
        sys.exit(1)

    # Print category breakdown
    from collections import Counter
    cats = Counter(p.get("category", "Unknown") for p in posts)
    print("  Category breakdown:")
    for cat, count in cats.most_common():
        print(f"    {count:2}×  {cat}")
    print()

    # ── Step 3: Generate visual assets ──────────────────────────────────────
    print("🎨  Step 3/4 — Creating Branded Visual Assets (Pillow)")
    print("-" * 40)
    from social_media.asset_generator import generate_all_assets
    t0 = time.time()
    assets = generate_all_assets(company, posts)
    elapsed = time.time() - t0
    print(f"  Time: {elapsed:.1f}s")
    print()

    # ── Step 4: Build spreadsheet ────────────────────────────────────────────
    print("📋  Step 4/4 — Building Excel Strategy Workbook (openpyxl)")
    print("-" * 40)
    from spreadsheet.spreadsheet_manager import create_spreadsheet
    spreadsheet_path = create_spreadsheet(company, posts, assets)
    print()

    # ── Summary ──────────────────────────────────────────────────────────────
    print("=" * 65)
    print("  ✅  COMPLETE — Legacy Mechanical Social Media Package Ready")
    print("=" * 65)
    print()
    print(f"  📊  Spreadsheet  : {spreadsheet_path}")
    print(f"  🖼️   Image assets : output/assets/posts/  ({len(assets)} PNGs)")
    print(f"  📝  Posts cached : output/data/posts_cache.json")
    print()
    print("  💼  Deliverable Summary:")
    print(f"       • {len(posts)} ready-to-publish posts (30-day calendar)")
    print(f"       • {len(assets)} branded 1080×1080 PNG images")
    print(f"       • 5-sheet Excel strategy workbook")
    print(f"       • Candidate analysis + ROI projection")
    print(f"       • Analytics KPI targets + platform strategy")
    print()
    print("  💰  Business Case:")
    print("       • Legacy Mechanical: 25yr established, 5⭐, 171 Facebook likes")
    print("       • HVAC avg job: $500–$12,000  →  1 job/month = full ROI")
    print("       • Projected Month 6 ROI: 635% on $2,000/month")
    print()
    print("  🚀  Next Steps for Legacy Mechanical:")
    print("       1. Schedule posts via Meta Business Suite or Buffer")
    print("       2. Set up Facebook pixel for conversion tracking")
    print("       3. Run $150/mo local boost ads on top 5 posts")
    print("       4. Add call tracking number for social attribution")
    print("       5. Respond to every comment within 2 hours")
    print()


if __name__ == "__main__":
    main()
