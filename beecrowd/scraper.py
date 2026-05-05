from playwright.sync_api import sync_playwright
from beecrowd.dom_extractor import extract_problem
from models.problem import Problem

STORAGE_PATH = "storage/session.json"


def fetch_problem(problem_id: int):
    url = f"https://judge.beecrowd.com/en/problems/view/{problem_id}"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(storage_state=STORAGE_PATH)
        page = context.new_page()

        page.goto(url, wait_until="domcontentloaded")

        # 🔐 Session check — redirect to login means expired session
        if "login" in page.url:
            browser.close()
            raise Exception("Session expired")

        # ── Wait for the React app to render real content ──────────────────
        # Strategy: try specific CSS selectors in priority order.
        # "text=Problem" is fragile — it matches any text node containing
        # "Problem" and fails if the React tree hasn't emitted that exact
        # string yet, or if the page is in Portuguese ("Problema").
        _wait_for_problem_content(page, problem_id)

        data = extract_problem(page, problem_id)
        browser.close()

    return Problem(**data)


def _wait_for_problem_content(page, problem_id: int, timeout: int = 15_000) -> None:
    """
    Wait for the problem body to be rendered by React.
    Tries CSS selectors from most specific to least specific.
    Raises a clear exception if none match within the timeout.
    """
    # Beecrowd's problem view renders inside a container with the problem
    # description, a metadata table with time/memory limits, and sample I/O.
    # Any of these being present means React has fully mounted.
    candidates = [
        "table.table-problem",          # metadata table (time limit, memory)
        "div.problem-description",      # main description block
        "div.problem",                  # outer problem wrapper
        ".time-limit",                  # time limit badge
        "table.samples",               # sample input/output table
        f'[data-problem-id="{problem_id}"]',  # explicit data attribute
    ]

    for selector in candidates:
        try:
            page.wait_for_selector(selector, timeout=timeout)
            return  # found — React has mounted
        except Exception:
            continue  # try next candidate

    # ── All CSS selectors failed — last resort: check page source ──────────
    # Sometimes React dehydrates content directly into the HTML; verify the
    # problem ID at least appears somewhere in the DOM text.
    content = page.content()
    if str(problem_id) in content and "login" not in page.url:
        # Page has the ID in it — content is probably there, just structured
        # differently. Apply a small fixed delay and proceed.
        page.wait_for_timeout(2_000)
        return

    # ── Diagnose and raise a useful error ─────────────────────────────────
    title = page.title()
    raise TimeoutError(
        f"Problem {problem_id} page did not render React content within "
        f"{timeout}ms.\n"
        f"  URL:   {page.url}\n"
        f"  Title: {title}\n"
        f"  Hint:  {'Page is blank/shell' if len(content) < 2000 else 'Content present but no known selector matched'}"
    )