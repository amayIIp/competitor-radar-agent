"""Layer 2: Stealth browser screenshot + OCR."""
import os
import shutil
from typing import Optional, Tuple
from playwright.sync_api import sync_playwright

from .content_check import is_content_usable

def check_tesseract_installed() -> bool:
    """Check if tesseract is installed on the system."""
    return shutil.which("tesseract") is not None

OCR_AVAILABLE = check_tesseract_installed()

def launch_stealth_browser(playwright_instance):
    """Launch a stealthy chromium instance."""
    browser = playwright_instance.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        viewport={"width": 1920, "height": 1080}
    )
    # Applying basic stealth script to evasion navigator properties
    context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
    """)
    return browser, context

def capture_page_screenshot(url: str, output_path: str, timeout_ms: int = 15000) -> str:
    """Capture a full-page screenshot of a URL."""
    with sync_playwright() as p:
        browser, context = launch_stealth_browser(p)
        try:
            page = context.new_page()
            page.goto(url, timeout=timeout_ms, wait_until="domcontentloaded")
            page.screenshot(path=output_path, full_page=True, timeout=timeout_ms)
            return output_path
        except Exception as e:
            raise RuntimeError(f"Screenshot failed: {e}")
        finally:
            browser.close()

def extract_text_from_image(image_path: str) -> str:
    """Extract text from an image using pytesseract."""
    import pytesseract
    from PIL import Image
    image = Image.open(image_path)
    return pytesseract.image_to_string(image)

def clean_ocr_text(raw_text: str) -> str:
    """Clean up OCR output."""
    import re
    text = re.sub(r'\s+', ' ', raw_text)
    return text.strip()

def try_screenshot_ocr(url: str, screenshot_dir: str, competitor_name: str) -> Tuple[Optional[str], Optional[str]]:
    """Attempt to get content via screenshot + OCR."""
    if not OCR_AVAILABLE:
        return None, None
        
    os.makedirs(screenshot_dir, exist_ok=True)
    safe_name = "".join(c for c in competitor_name if c.isalnum() or c in " -_").strip()
    screenshot_path = os.path.join(screenshot_dir, f"{safe_name}_screenshot.png")
    
    try:
        capture_page_screenshot(url, screenshot_path)
        raw_text = extract_text_from_image(screenshot_path)
        cleaned_text = clean_ocr_text(raw_text)
        
        if not is_content_usable(cleaned_text):
            return None, None
            
        return cleaned_text, screenshot_path
    except Exception:
        return None, None
