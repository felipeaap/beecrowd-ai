# beecrowd/dom_extractor.py

from __future__ import annotations
from playwright.sync_api import Page


# ── Ordered list of container selectors to try ────────────────────────────────
# Beecrowd's React app renders the problem body inside one of these.
# There is NO <main> element — the app uses div-based layout.
_CONTAINER_SELECTORS = [
    "div#problem-body",          # most specific — seen in several scrapers
    "div.problem-view",          # alternative class used in some builds
    "div.problem",               # outer wrapper class
    "div#root > div > div",      # generic React root → first meaningful child
    "section.problem-statement", # sometimes used for ICPC-style problems
    "div[class*='problem']",     # any div whose class contains 'problem'
    "#root",                     # absolute last resort — full app root
]


def extract_problem(page: Page, problem_id: int) -> dict:
    container = _find_container(page, problem_id)

    title       = _extract_title(page, container)
    statement   = _extract_section(container, [
        "div.problem-description",
        "div[class*='description']",
        "div.statement",
        "p",
    ])
    input_fmt   = _extract_section(container, [
        "div.input",
        "div[class*='input']",
        "section.input",
    ])
    output_fmt  = _extract_section(container, [
        "div.output",
        "div[class*='output']",
        "section.output",
    ])
    constraints = _extract_section(container, [
        "div.constraints",
        "div[class*='constraint']",
        "section.constraints",
    ])

    samples_in, samples_out = _extract_samples(page)

    return {
        "id":              problem_id,
        "title":           title,
        "statement":       statement or container.inner_text(),
        "input_format":    input_fmt,
        "output_format":   output_fmt,
        "constraints":     constraints,
        "sample_input":    samples_in[0]  if samples_in  else "",
        "expected_output": samples_out[0] if samples_out else "",
    }


# ── Container resolution ──────────────────────────────────────────────────────

def _find_container(page: Page, problem_id: int):
    for selector in _CONTAINER_SELECTORS:
        loc = page.locator(selector).first
        if loc.count() > 0:
            return loc

    # Nothing matched — dump the real structure so you can fix selectors
    _dump_dom_structure(page, problem_id)
    raise RuntimeError(
        f"Could not find problem container for problem {problem_id}.\n"
        f"DOM structure saved to storage/debug/{problem_id}_dom.html — "
        f"inspect it and add the correct selector to _CONTAINER_SELECTORS."
    )


def _dump_dom_structure(page: Page, problem_id: int) -> None:
    """Save full HTML and a tag-tree summary to storage/debug/ for diagnosis."""
    from pathlib import Path
    debug_dir = Path("storage/debug")
    debug_dir.mkdir(parents=True, exist_ok=True)

    # Full HTML for manual inspection
    html_path = debug_dir / f"{problem_id}_dom.html"
    html_path.write_text(page.content(), encoding="utf-8")

    # Compact tag-class tree (depth-limited) for quick reading
    tree = page.evaluate("""() => {
        const walk = (el, depth) => {
            if (depth > 6 || !el.tagName) return null;
            const tag = el.tagName.toLowerCase();
            const id  = el.id ? '#' + el.id : '';
            const cls = typeof el.className === 'string' && el.className.trim()
                ? '.' + el.className.trim().split(/\\s+/).join('.')
                : '';
            const children = Array.from(el.children)
                .map(c => walk(c, depth + 1))
                .filter(Boolean);
            return { node: tag + id + cls, children };
        };
        const fmt = (n, d) => {
            if (!n) return '';
            const indent = '  '.repeat(d);
            const lines  = [indent + n.node];
            for (const c of n.children) lines.push(fmt(c, d + 1));
            return lines.join('\\n');
        };
        return fmt(walk(document.body, 0), 0);
    }""")
    tree_path = debug_dir / f"{problem_id}_tree.txt"
    tree_path.write_text(tree or "(empty)", encoding="utf-8")

    print(f"\n⚠  DOM dump written to:\n   {html_path}\n   {tree_path}")
    print("\n── Tag tree (first 60 lines) ──")
    print("\n".join((tree or "").splitlines()[:60]))


# ── Field extractors ──────────────────────────────────────────────────────────

def _extract_title(page: Page, container) -> str:
    # Try the page-level heading first, then fall back to container
    for sel in ["h1.title", "h1.problem-title", "h1", "h2"]:
        el = page.locator(sel).first
        if el.count() > 0:
            t = el.inner_text().strip()
            if t:
                return t
    return container.locator("h1, h2").first.inner_text().strip() or "Unknown"


def _extract_section(container, selectors: list[str]) -> str:
    for sel in selectors:
        el = container.locator(sel).first
        if el.count() > 0:
            text = el.inner_text().strip()
            if text:
                return text
    return ""


def _extract_samples(page: Page) -> tuple[list[str], list[str]]:
    inputs, outputs = [], []
    # Beecrowd renders sample I/O in a two-column table
    rows = page.locator("table.samples tbody tr, table.example tbody tr").all()
    for row in rows:
        cells = row.locator("td").all()
        if len(cells) >= 2:
            inputs.append(cells[0].inner_text().strip())
            outputs.append(cells[1].inner_text().strip())
    return inputs, outputs


def _extract_limits(page: Page) -> tuple[str, str]:
    # Limits appear as "Time Limit: 1s" / "Memory Limit: 256 MB" in a metadata block
    for sel in ["table.limits", "div.limits", "div.problem-info", "table.problem-info"]:
        el = page.locator(sel).first
        if el.count() > 0:
            text = el.inner_text()
            tl = _parse_limit(text, ("time limit", "time", "tempo"))
            ml = _parse_limit(text, ("memory limit", "memory", "memória"))
            if tl or ml:
                return tl, ml

    # Fallback: scan all text in the page for the patterns
    full = page.locator("body").inner_text()
    return (
        _parse_limit(full, ("time limit", "time", "tempo")),
        _parse_limit(full, ("memory limit", "memory", "memória")),
    )


def _parse_limit(text: str, keywords: tuple[str, ...]) -> str:
    import re
    for kw in keywords:
        m = re.search(rf"{re.escape(kw)}\s*[:\-]?\s*([\d.,]+\s*\w+)", text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return ""