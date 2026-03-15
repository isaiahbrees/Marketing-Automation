"""
Website scraper for Legacy Mechanical.
Attempts to scrape live data from legacyheatandcool.com with browser-like headers.
Falls back gracefully to the pre-seeded company profile if the site blocks access.
"""

import re
import time
import requests
from bs4 import BeautifulSoup


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Cache-Control": "max-age=0",
}

PAGES_TO_SCRAPE = [
    "https://legacyheatandcool.com",
    "https://legacyheatandcool.com/services/",
    "https://legacyheatandcool.com/services/heating/",
    "https://legacyheatandcool.com/services/cooling/",
    "https://legacyheatandcool.com/about/",
]


def _fetch_page(url: str) -> BeautifulSoup | None:
    """Fetch a URL and return a BeautifulSoup object, or None on failure."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=12)
        if response.status_code == 200:
            return BeautifulSoup(response.text, "lxml")
        print(f"  ↳ {url} returned {response.status_code}, skipping.")
        return None
    except requests.RequestException as e:
        print(f"  ↳ Could not reach {url}: {e}")
        return None


def _extract_text_blocks(soup: BeautifulSoup) -> list[str]:
    """Pull meaningful text blocks from a page."""
    blocks = []
    for tag in soup.find_all(["h1", "h2", "h3", "p", "li"]):
        text = tag.get_text(separator=" ", strip=True)
        if len(text) > 30:
            blocks.append(text)
    return blocks


def _extract_services(soup: BeautifulSoup) -> list[str]:
    """Look for service names in headings and list items."""
    services = []
    keywords = ["furnace", "ac", "air condition", "heat", "cool", "plumb",
                 "water heater", "boiler", "duct", "thermostat", "emergency",
                 "indoor air", "hvac", "gas line", "pipe", "drain"]
    for tag in soup.find_all(["h2", "h3", "h4", "li", "strong"]):
        text = tag.get_text(strip=True)
        if any(kw in text.lower() for kw in keywords) and len(text) < 80:
            services.append(text)
    return list(dict.fromkeys(services))  # deduplicate preserving order


def _extract_phone(text: str) -> str | None:
    """Extract phone number from raw text."""
    pattern = r'\(?\d{3}\)?[\s\-\.]\d{3}[\s\-\.]\d{4}'
    match = re.search(pattern, text)
    if match:
        return match.group(0)
    return None


def scrape_company_data(base_data: dict) -> dict:
    """
    Attempt to enrich the base company data with live website content.
    Returns the enriched (or unchanged) data dict.
    """
    print("  Attempting to scrape legacyheatandcool.com...")
    enriched = dict(base_data)
    scraped_services: list[str] = []
    scraped_text_blocks: list[str] = []

    success_count = 0
    for url in PAGES_TO_SCRAPE:
        soup = _fetch_page(url)
        if soup is None:
            continue
        success_count += 1
        scraped_text_blocks.extend(_extract_text_blocks(soup))
        scraped_services.extend(_extract_services(soup))
        time.sleep(0.8)  # polite crawl delay

    if success_count == 0:
        print("  ↳ Website blocked scraping. Using pre-seeded company profile (full data intact).")
        enriched["data_source"] = "pre-seeded"
        return enriched

    print(f"  ↳ Successfully scraped {success_count} pages.")

    # Merge scraped services (deduplicated) into base list
    if scraped_services:
        combined = list(dict.fromkeys(enriched["services"] + scraped_services))
        enriched["services"] = combined[:20]  # keep top 20

    # Attach raw scraped text for Claude to reference
    enriched["scraped_content"] = scraped_text_blocks[:60]
    enriched["data_source"] = "live_scrape"

    return enriched
