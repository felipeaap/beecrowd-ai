import os
import json
from datetime import datetime

BASE = "storage"


def ensure_dirs():
    os.makedirs(f"{BASE}/problems", exist_ok=True)
    os.makedirs(f"{BASE}/solutions", exist_ok=True)
    os.makedirs(f"{BASE}/logs", exist_ok=True)


def save_problem(problem):
    path = f"{BASE}/problems/{problem.id}.json"

    with open(path, "w", encoding="utf-8") as f:
        json.dump(problem.__dict__, f, indent=2, ensure_ascii=False)


def save_solution(problem_id, code, tag="final"):
    filename = f"{problem_id}_{tag}.py"
    path = f"{BASE}/solutions/{filename}"

    with open(path, "w", encoding="utf-8") as f:
        f.write(code)


def log_attempt(problem_id, data):
    path = f"{BASE}/logs/{problem_id}.json"

    if os.path.exists(path):
        with open(path, "r") as f:
            logs = json.load(f)
    else:
        logs = []

    logs.append({
        "timestamp": datetime.utcnow().isoformat(),
        **data
    })

    with open(path, "w") as f:
        json.dump(logs, f, indent=2)