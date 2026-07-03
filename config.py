"""Configuration."""
import os

DB_PATH = os.path.join("data", "competitor_intel.db")
SCREENSHOT_DIR = os.path.join("data", "screenshots")

COMPETITORS = [
    {"name": "Sabre", "url": "https://www.sabre.com/products/"},
    {"name": "CompetitorB", "url": "https://REPLACE_ME.com/features"},
]
