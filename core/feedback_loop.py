from core.gemini_client import generate_solution

def refine_solution(problem, previous_code, output):
    prompt = f"""
The following solution is incorrect.

Expected output:
{problem.expected_output}

Actual output:
{output}

Fix the code. Return ONLY Python code.

{previous_code}
"""
    return generate_solution(prompt)