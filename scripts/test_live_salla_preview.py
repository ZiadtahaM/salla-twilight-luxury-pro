import os
import sys
from playwright.sync_api import sync_playwright

url = "https://s.salla.sa/auth/auto?access_token=REDACTED_ACCESS_TOKEN&source=partners&url=https%3A%2F%2Fs.salla.sa%2Fdesign%2Fdraft-226958633%3Flegacy=0%26assets_url=http://localhost:8000%26ws_port=8001%26with_editor=false"
output_path = r"C:\Users\DevUser\salla-twilight-luxury-pro\screenshots\salla-live-preview.png"
artifact_path = r"C:\Users\DevUser\.gemini\antigravity-cli\brain\1fdd556b-d842-496b-a55d-0f5b8dacc716\salla-live-preview.png"

print("Navigating to Salla Live Preview Session...")
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    try:
        response = page.goto(url, wait_until="load", timeout=20000)
        page.wait_for_timeout(4000)
        print("Final URL:", page.url)
        print("Status:", response.status if response else "No response")
        print("Title:", page.title())
        page.screenshot(path=output_path, full_page=False)
        page.screenshot(path=artifact_path, full_page=False)
        print("Saved screenshot to:", output_path)
    except Exception as e:
        print("Error during navigation:", e)
        page.screenshot(path=output_path, full_page=False)
        page.screenshot(path=artifact_path, full_page=False)
    finally:
        browser.close()
