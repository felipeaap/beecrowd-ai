def extract_problem(page, problem_id: int):
    # ✅ Title (always exists)
    title = page.locator("h1").first.inner_text().strip()

    # ✅ Get ALL <pre> blocks (samples)
    pres = page.locator("pre")
    pre_count = pres.count()
    print("PRE COUNT:", pre_count)
    print("URL:", page.url)
    print("TITLE:", title)

    sample_input = pres.nth(0).inner_text().strip() if pre_count >= 1 else ""
    expected_output = pres.nth(1).inner_text().strip() if pre_count >= 2 else ""

    # ✅ Find container based on <pre> parent (VERY reliable trick)
    if pre_count > 0:
        container = pres.nth(0).locator("xpath=ancestor::*[self::div or self::section]").first
    else:
        # fallback: use main content area
        container = page.locator("main").first

    if container.count() == 0:
        raise Exception("Could not determine problem container")

    # ✅ Extract full visible text
    full_text = container.inner_text()

    # -----------------------------
    # Section splitting (text-based)
    # -----------------------------
    lines = [l.strip() for l in full_text.split("\n") if l.strip()]

    statement = []
    input_format = []
    output_format = []

    current = "statement"

    for line in lines:
        lower = line.lower()

        if "input" in lower:
            current = "input"
            continue
        elif "output" in lower:
            current = "output"
            continue

        if current == "statement":
            statement.append(line)
        elif current == "input":
            input_format.append(line)
        elif current == "output":
            output_format.append(line)

    return {
        "id": problem_id,
        "title": title,
        "statement": "\n".join(statement),
        "input_format": "\n".join(input_format),
        "output_format": "\n".join(output_format),
        "constraints": "",
        "sample_input": sample_input,
        "expected_output": expected_output
    }