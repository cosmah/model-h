#!/usr/bin/env python3
"""Quick runner for European scraper"""

import sys
sys.path.insert(0, '.')

from european_scraper import EuropeanLeagueScraper

if __name__ == "__main__":
    scraper = EuropeanLeagueScraper()
    try:
        scraper.scrape_all(num_seasons=10)
    finally:
        scraper.close()
