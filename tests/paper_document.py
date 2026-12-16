"""Checks on the paper's prose: no hand-typed number, tier words only in generated text, outcome coverage.

``strip_generated`` blanks everything the renderer or the markup owns and keeps the line count, so
every report names the line of the paper. ``stray_numbers`` then flags each digit run that the
allow-list does not cover. The allow-list is the plan's (open item 2): years 1979 to 2026 with an
optional ``FY``, outcomes ``O1`` to ``O16`` with an optional ``a`` or ``b``, ``Stage N``, ``C1``,
``C2``, ``C3``, ``CR1``, ``HC3``, ``X-13``, ``(owner, YYYY-MM-DD)`` and a heading's leading section
number. Not allowed, so flagged: footnote marks such as ``[^1]``, reference-style link labels, bare
URLs and ordinals such as ``3rd``.
"""

import re

from ces_revisions.paper.render import FIGURE

FIRST_YEAR, LAST_YEAR = 1979, 2026
LAST_OUTCOME = 16
LEFT = r"(?<![A-Za-z0-9])"  # underscore and asterisk markup may touch a token
RIGHT = r"(?![A-Za-z0-9])"

FENCE = re.compile(r"^(?P<f>`{3,}|~{3,}).*?^(?P=f)[ \t]*$", re.DOTALL | re.MULTILINE)
INLINE_MATH = re.compile(r"\$`[^`]*`\$")
CODE_SPAN = re.compile(
    r"(?P<t>`+)(?!`)(?:(?!\n[ \t]*\n).)*?(?<!`)(?P=t)(?!`)", re.DOTALL
)
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
LINK_TARGET = re.compile(r"\]\([^)\n]*\)")
REFERENCES = re.compile(
    r"^## (?:\d+(?:\.\d+)*\.? )?References[ \t]*$.*?(?=^## |\Z)",
    re.DOTALL | re.MULTILINE,
)

HEADING_NUMBER = re.compile(r"^#{2,4} \d+(?:\.\d+)*\.? ")
OWNER = re.compile(r"\(owner, \d{4}-\d{2}-\d{2}\)")
YEAR = re.compile(r"(?<![A-Za-z0-9.])(?:FY)?(19[7-9]\d|20[0-2]\d)(?!\d|\.\d)")
OUTCOME = re.compile(rf"{LEFT}O(\d{{1,2}})[ab]?{RIGHT}")
STAGE = re.compile(rf"{LEFT}Stage \d{{1,2}}{RIGHT}")
SYMBOL = re.compile(rf"{LEFT}(?:C[123]|CR1|HC3|X-13){RIGHT}")
DIGIT_RUN = re.compile(r"\d+(?:[.,]\d+)*")

TIER_WORD = re.compile(
    r"\b(?:tight|uninformative)\b|\bbounded\b(?!\s+null\b)", re.IGNORECASE
)
OUTCOME_COMMENT = re.compile(r"<!--\s*outcome\s+(O\d{1,2}[ab]?)\s*-->")
PARAGRAPH_BREAK = re.compile(r"\n[ \t]*\n")


def _blank(match: re.Match) -> str:
    """Replace a removed region by its newlines, so line numbers stay."""
    return "\n" * match.group().count("\n")


def strip_generated(text: str) -> str:
    """Remove what the renderer or the markup owns, keeping the line count."""
    for pattern in (
        FIGURE,
        FENCE,
        INLINE_MATH,
        CODE_SPAN,
        COMMENT,
        REFERENCES,
    ):
        text = pattern.sub(_blank, text)
    return LINK_TARGET.sub("]", text)


def _allowed_blanked(line: str) -> str:
    """The line with each allowed token replaced by a space."""

    def year(match: re.Match) -> str:
        return " " if FIRST_YEAR <= int(match[1]) <= LAST_YEAR else match[0]

    def outcome(match: re.Match) -> str:
        return " " if 1 <= int(match[1]) <= LAST_OUTCOME else match[0]

    line = HEADING_NUMBER.sub(" ", line)
    line = OWNER.sub(" ", line)
    line = YEAR.sub(year, line)
    line = OUTCOME.sub(outcome, line)
    line = STAGE.sub(" ", line)
    return SYMBOL.sub(" ", line)


def stray_numbers(text: str) -> list[str]:
    """Each digit run the allow-list does not cover, as ``"<line>: <digits>"``."""
    found = []
    for number, line in enumerate(strip_generated(text).split("\n"), start=1):
        found += [
            f"{number}: {run}" for run in DIGIT_RUN.findall(_allowed_blanked(line))
        ]
    return found


def tier_word_misuse(text: str) -> list[str]:
    """Each line, as ``"<line>: <text>"``, with a tier word outside generated text.

    ``tight`` and ``uninformative`` match as whole words in any case, and so does ``bounded``
    unless ``null`` follows it on the same line. ``tightly``, ``tighter``, ``unbounded`` and
    ``boundedness`` are other words and do not match.
    """
    return [
        f"{number}: {line}"
        for number, line in enumerate(strip_generated(text).split("\n"), start=1)
        if TIER_WORD.search(line)
    ]


def outcome_comments(text: str) -> set[str]:
    """The names in the ``<!-- outcome O1 -->`` comments."""
    return set(OUTCOME_COMMENT.findall(text))


def owner_rule_blocks(text: str) -> list[str]:
    """Paragraphs that mention both "first closing" and "week before", in any case or wrapping."""
    blocks = []
    for paragraph in PARAGRAPH_BREAK.split(text):
        flat = " ".join(paragraph.lower().split())
        if "first closing" in flat and "week before" in flat:
            blocks.append(paragraph.strip())
    return blocks
