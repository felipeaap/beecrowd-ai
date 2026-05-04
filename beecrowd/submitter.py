from playwright.sync_api import sync_playwright
import time

BASE_SUBMIT_URL = "https://www.beecrowd.com.br/judge/en/problems/view/{}"
STORAGE_PATH = "storage/session.json"


def submit_code(code: str, problem_id: int) -> str:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(storage_state=STORAGE_PATH)
        page = context.new_page()

        page.goto(BASE_SUBMIT_URL.format(problem_id))

        # Click submit button
        page.click('text=Submit')

        # Wait for form
        page.wait_for_selector("textarea")

        # Fill form
        page.select_option("select[name='language_id']", label="Python 3")
        page.fill("textarea", code)

        page.click("button[type='submit']")

        # Wait redirect to submissions page
        page.wait_for_url("**/submissions**")

        time.sleep(2)

        # Capture latest submission ID
        submission_id = page.locator("table tbody tr").first.locator("td").first.inner_text()

        browser.close()

        return submission_id