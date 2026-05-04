def build_prompt(problem):
    return f"""
You are solving a competitive programming problem.

Return ONLY Python 3 code.

Rules:
- Read from stdin
- Print to stdout
- No explanations
- No comments

Problem:
{problem.statement}

Input:
{problem.input_format}

Output:
{problem.output_format}

Constraints:
{problem.constraints}

Example:
Input:
{problem.sample_input}

Output:
{problem.expected_output}
"""