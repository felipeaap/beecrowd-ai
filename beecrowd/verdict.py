from playwright.sync_api import sync_playwright
import time

SUBMISSIONS_URL = "https://www.beecrowd.com.br/judge/en/submissions"
STORAGE_PATH = "storage/session.json"


def get_verdict(submission_id: str, timeout=30):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(storage_state=STORAGE_PATH)
        page = context.new_page()

        page.goto(SUBMISSIONS_URL)

        start = time.time()

        while time.time() - start < timeout:
            page.reload()

            rows = page.locator("table tbody tr")
            count = rows.count()

            for i in range(count):
                row = rows.nth(i)
                sid = row.locator("td").nth(0).inner_text()

                if sid == submission_id:
                    verdict = row.locator("td").nth(3).inner_text()
                    runtime = row.locator("td").nth(4).inner_text()
                    language = row.locator("td").nth(2).inner_text()

                    browser.close()
                    return {
                        "verdict": verdict,
                        "runtime": runtime,
                        "language": language
                    }

            time.sleep(2)

        browser.close()
        return {"verdict": "TIMEOUT"}
    