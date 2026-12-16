"""Render the paper's named figure spans from the entries of ``figures.json``."""

import re
from collections import Counter

FIGURE = re.compile(
    r"<!-- BEGIN FIGURE (?P<name>[\w-]+) -->(?P<text>.*?)<!-- END FIGURE (?P=name) -->",
    re.DOTALL,
)
BEGIN = "<!-- BEGIN FIGURE "
MINUS = "−"


def format_number(value: float, digits: int) -> str:
    """Format with a comma separator and a true minus sign; no negative zero."""
    text = f"{value:,.{digits}f}"
    if text.startswith("-"):
        if not text.strip("-0.,"):
            return text[1:]
        return MINUS + text[1:]
    return text


def render_entry(entry: dict) -> str:
    """Render one figure entry to its text."""
    kind = entry["kind"]
    if kind == "number":
        return format_number(entry["value"], entry["digits"])
    if kind == "count":
        return format_number(entry["value"], 0)
    if kind == "percent":
        return format_number(entry["value"] * entry["scale"], entry["digits"]) + "%"
    if kind == "interval":
        low = format_number(entry["low"], entry["digits"])
        high = format_number(entry["high"], entry["digits"])
        return f"{low} to {high}"
    if kind == "text":
        return entry["value"]
    if kind == "table":
        return render_table(entry)
    raise ValueError(f"unknown figure kind {kind!r}")


def _cell(cell: str | dict) -> str:
    return cell if isinstance(cell, str) else render_entry(cell)


def render_table(entry: dict) -> str:
    """Render a table entry as a GitHub table that is its own block."""
    rule = {"l": "---", "r": "---:"}
    lines = [
        "| " + " | ".join(entry["header"]) + " |",
        "|" + "|".join(rule[a] for a in entry["align"]) + "|",
    ]
    lines += ["| " + " | ".join(_cell(c) for c in row) + " |" for row in entry["rows"]]
    return "\n" + "\n".join(lines) + "\n"


def render_texts(figures: dict[str, dict]) -> dict[str, str]:
    """Render every figure entry, tables included, by name."""
    return {name: render_entry(entry) for name, entry in figures.items()}


def quoted_names(document: str) -> list[str]:
    """Names of the document's spans, in order, repeats kept."""
    return [match["name"] for match in FIGURE.finditer(document)]


def replace_figures(document: str, texts: dict[str, str]) -> str:
    """Replace the text of every span; refuse an unclosed or unknown span."""
    names = quoted_names(document)
    opened = re.findall(re.escape(BEGIN) + r"([\w-]+) -->", document)
    if len(opened) != len(names):
        unclosed = list(Counter(opened) - Counter(names))
        raise ValueError(f"figure span {unclosed[0]!r} has no matching END")
    missing = [name for name in names if name not in texts]
    if missing:
        raise ValueError(f"figure span {missing[0]!r} is not in the figures")

    def current(match: re.Match) -> str:
        name = match["name"]
        return f"{BEGIN}{name} -->{texts[name]}<!-- END FIGURE {name} -->"

    return FIGURE.sub(current, document)


def unused_figures(document: str, texts: dict[str, str]) -> list[str]:
    """Sorted names in ``texts`` that no span quotes."""
    return sorted(set(texts) - set(quoted_names(document)))
