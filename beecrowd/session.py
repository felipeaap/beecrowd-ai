import yaml
import os

from playwright.sync_api import sync_playwright

with open("config.yaml", "r") as f:
    CONFIG = yaml.safe_load(f)

EMAIL = CONFIG["BEE_EMAIL"]
PASSWORD = CONFIG["BEE_PASSWORD"]

STORAGE_PATH = "storage/session.json"


def ensure_logged_in():
    if os.path.exists(STORAGE_PATH):
        print("[SESSION] Exists")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        page.goto("https://judge.beecrowd.com/en/login")

        page.fill('input[name="email"]', EMAIL)
        page.fill('input[name="password"]', PASSWORD)
        page.click('button[type="submit"]')

        page.wait_for_selector("text=Hi", timeout=10000)

        context.storage_state(path=STORAGE_PATH)
        print("[SESSION SAVED]")

        browser.close()