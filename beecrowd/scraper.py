from playwright.sync_api import sync_playwright
from beecrowd.dom_extractor import extract_problem
from models.problem import Problem

STORAGE_PATH = "storage/session.json"


def fetch_problem(problem_id: int):
    url = f"https://judge.beecrowd.com/en/problems/view/{problem_id}"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(storage_state=STORAGE_PATH)
        page = context.new_page()

        # Wait for DOM content
        page.goto(url, wait_until="domcontentloaded")
        title = page.title()

        if "beecrowd" in title.lower() and f"{problem_id}" not in title.lower():
            raise Exception("Page not loaded correctly (got shell page)")

        # 🔐 Session check
        if "login" in page.url:
            raise Exception("Session expired")

        # Wait for React app to mount real content
        page.wait_for_selector("text=Problem", timeout=10000)

        # Extra safety delay (React rendering)
        page.wait_for_timeout(2000)

        data = extract_problem(page, problem_id)

        browser.close()

    return Problem(**data)