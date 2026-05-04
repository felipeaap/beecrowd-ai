import re


def clean_code(raw: str) -> str:
    """
    Extracts pure Python code from LLM output.
    Handles markdown, explanations, and garbage text.
    """

    if not raw:
        return ""

    code = raw.strip()

    # 1. Remove markdown fences ```python ... ```
    if "```" in code:
        blocks = re.findall(r"```(?:python)?\n(.*?)```", code, re.DOTALL)
        if blocks:
            code = blocks[0]

    # 2. Remove leading/trailing junk (common LLM patterns)
    lines = code.splitlines()

    cleaned_lines = []
    for line in lines:
        # Skip obvious non-code lines
        if line.strip().startswith(("Here is", "This code", "Explanation")):
            continue
        cleaned_lines.append(line)

    code = "\n".join(cleaned_lines)

    # 3. Remove trailing explanations after code
    code = strip_after_main(code)

    # 4. Ensure it at least looks like Python
    if not looks_like_python(code):
        raise ValueError("Cleaned output does not look like valid Python")

    return code.strip()


def strip_after_main(code: str) -> str:
    """
    Cuts off anything after the main code block heuristically.
    """
    lines = code.splitlines()

    result = []
    for line in lines:
        if line.strip().startswith("# Explanation"):
            break
        result.append(line)

    return "\n".join(result)


def looks_like_python(code: str) -> bool:
    """
    Basic sanity check to avoid submitting garbage.
    """
    keywords = ["print", "input", "for", "while", "if", "def"]
    return any(k in code for k in keywords)