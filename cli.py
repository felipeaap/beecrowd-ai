import typer
import json
from core.pipeline import solve_problem
from beecrowd.session import ensure_logged_in
app = typer.Typer()

@app.command()
def solve(problem_id: int, submit: bool = False, attempts: int = 3):
    ensure_logged_in()
    solve_problem(problem_id, submit=submit, max_attempts=attempts)

@app.command()
def test(problem_id: int):
    solve_problem(problem_id, submit=False, dry_run=True)

@app.command()
def batch(start: int, end: int):
    for pid in range(start, end + 1):
        solve_problem(pid, submit=True)

@app.command()
def inspect(problem_id: int):
    with open(f"storage/logs/{problem_id}.json") as f:
        logs = json.load(f)

    for entry in logs:
        print(entry)

if __name__ == "__main__":
    app()