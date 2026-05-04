from core.prompt_builder import build_prompt
from core.gemini_client import generate_solution
from core.code_cleaner import clean_code
from core.runner import run_code
from core.feedback_loop import refine_solution
from core.cache import ensure_dirs, save_problem
from beecrowd.scraper import fetch_problem
from beecrowd.submitter import submit_code

def is_valid_python(code: str) -> bool:
    try:
        compile(code, "<string>", "exec")
        return True
    except SyntaxError:
        return False
def wait_for_problem(page):
    selectors = [
        "div.problem-description",
        "div#description",
        "div[class*=description]",
        "article",
        "div.content"
    ]

    for sel in selectors:
        try:
            page.wait_for_selector(sel, timeout=3000)
            return sel
        except:
            continue

    raise Exception("Problem content not found (selectors failed)")
        
def solve_problem(problem_id, submit=False, max_attempts=3, dry_run=False):
    ensure_dirs()
    
    problem = fetch_problem(problem_id)
    save_problem(problem)

    prompt = build_prompt(problem)

    code = generate_solution(prompt)
    code = clean_code(code)

    if not is_valid_python(code):
        raise ValueError("Generated code has syntax errors")

    for attempt in range(max_attempts):
        output, err = run_code(code, problem.sample_input)

        if output.strip() == problem.expected_output.strip():
            print(f"[OK] Passed sample test (attempt {attempt+1})")

            if submit and not dry_run:
                submit_code(code, problem_id)

            return

        print(f"[FAIL] Attempt {attempt+1} - refining...")
        code = refine_solution(problem, code, output)

    print("[ERROR] Could not solve problem")

