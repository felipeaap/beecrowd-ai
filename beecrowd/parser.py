from bs4 import BeautifulSoup


def parse_problem(soup: BeautifulSoup, problem_id: int):
    from models.problem import Problem

    # ✅ Title
    title_tag = soup.find("h1")
    title = title_tag.text.strip() if title_tag else f"Problem {problem_id}"

    # ✅ Main container (robust)
    container = find_container(soup)

    # Extract structured sections
    statement, input_format, output_format = extract_sections(container)

    # Extract samples
    sample_input, expected_output = extract_samples(container)

    return Problem(
        id=problem_id,
        title=title,
        statement=statement,
        input_format=input_format,
        output_format=output_format,
        constraints="",
        sample_input=sample_input,
        expected_output=expected_output
    )


# -------------------------
# Helpers
# -------------------------

def find_container(soup):
    candidates = [
        ("div", {"class": "problem-statement"}),
        ("div", {"class": "problem-description"}),
        ("article", {}),
        ("div", {"class": lambda x: x and "description" in x}),
    ]

    for tag, attrs in candidates:
        el = soup.find(tag, attrs=attrs)
        if el:
            return el

    raise Exception("Problem container not found")


def extract_sections(container):
    statement = []
    input_format = []
    output_format = []

    current = "statement"

    for tag in container.find_all(["p", "strong", "b"]):
        text = tag.get_text(strip=True)

        if not text:
            continue

        lower = text.lower()

        if "input" in lower:
            current = "input"
            continue
        elif "output" in lower:
            current = "output"
            continue

        if current == "statement":
            statement.append(text)
        elif current == "input":
            input_format.append(text)
        elif current == "output":
            output_format.append(text)

    return (
        "\n".join(statement),
        "\n".join(input_format),
        "\n".join(output_format),
    )


def extract_samples(container):
    pres = container.find_all("pre")

    if len(pres) >= 2:
        return pres[0].text.strip(), pres[1].text.strip()

    return "", ""