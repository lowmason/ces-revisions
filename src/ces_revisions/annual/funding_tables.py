"""Readers of BLS funding and staffing sources for O11.

O11 asks how revision size moves with BLS funding and staffing
(`specs/ces-revision-drivers-stage-4.md`). Its budget authority and actual FTE come
from the table "Summary Budget Authority and FTE by Activity" in each BLS volume of
the Department of Labor's Congressional Budget Justification (CBJ), read here from
the `pdftotext -layout` text committed beside each PDF.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

SUMMARY_HEADING = re.compile(
    r"^\s*SUMMARY\s+BUDGET\s+AUTHORITY\s+AND\s+FTE\s+BY\s+ACTIVITY\s*$"
)
TOTAL = "Total"
FUND_LINES = ("General Funds", "Unemployment Trust Funds")
SOURCE_ROLES = frozenset(
    {"budget_justification", "transition_brief", "price_deflator", "opm_headcount"}
)

_FOOTER = re.compile(r"^\s*BLS\s+-\s+\d+\s*$")
_NUMBER = re.compile(r"^(?:-\$|-|\$)?(?:\d{1,3}(?:,\d{3})+|\d+)$")
_MARKER = re.compile(r"^(.*?)\s*(\d+/)$")
_YEAR = re.compile(r"FY\s*(\d{4})")


@dataclass(frozen=True)
class SummaryLine:
    """One value line of the summary table."""

    label: str
    marker: str
    parent: str
    values: tuple[int, ...]


@dataclass(frozen=True)
class SummaryTable:
    """The summary table of one CBJ: its column years, value lines and notes."""

    years: tuple[int, ...]
    lines: tuple[SummaryLine, ...]
    notes: tuple[str, ...]

    def cell(
        self, label: str, *, parent: str | None = None, column: int = 0
    ) -> tuple[int, int]:
        """The FTE and amount of one line's column."""
        matches = [
            line
            for line in self.lines
            if line.label == label and (parent is None or line.parent == parent)
        ]
        if len(matches) != 1:
            raise KeyError(
                f"{len(matches)} summary-table lines match {label!r}"
                + ("" if parent is None else f" under {parent!r}")
            )
        values = matches[0].values
        return values[2 * column], values[2 * column + 1]


def _number(token: str) -> int:
    return int(token.replace("$", "").replace(",", ""))


def _value_line(line: str) -> tuple[str, tuple[int, ...]] | None:
    tokens = list(re.finditer(r"\S+", line))
    count = 0
    while count < len(tokens) and _NUMBER.match(tokens[-1 - count].group()):
        count += 1
    if count < 2:
        return None
    numbers = tokens[len(tokens) - count :]
    label = line[: numbers[0].start()].strip()
    return label, tuple(_number(token.group()) for token in numbers)


def _years(header: list[str]) -> tuple[int, ...]:
    first: dict[int, int] = {}
    for line in header:
        for match in _YEAR.finditer(line):
            year = int(match.group(1))
            first[year] = min(first.get(year, match.start()), match.start())
    return tuple(sorted(first, key=first.__getitem__))


def summary_table(text: str) -> SummaryTable:
    """Read the table "Summary Budget Authority and FTE by Activity" of a CBJ text."""
    lines = text.splitlines()
    start = next(
        (index for index, line in enumerate(lines) if SUMMARY_HEADING.match(line)),
        None,
    )
    if start is None:
        raise ValueError("no summary table of budget authority and FTE by activity")
    block = []
    for line in lines[start:]:
        if _FOOTER.match(line):
            break
        block.append(line)
    parsed = [_value_line(line) for line in block]
    items = [(index, item) for index, item in enumerate(parsed) if item is not None]
    value_indexes = [index for index, _ in items]
    header = block[: value_indexes[0]] if value_indexes else block
    summary_lines = []
    parent = ""
    for _, (label, values) in items:
        marker = ""
        found = _MARKER.match(label)
        if found:
            label, marker = found.group(1).strip(), found.group(2)
        if label not in FUND_LINES:
            parent = label
        summary_lines.append(
            SummaryLine(
                label=label,
                marker=marker,
                parent=parent if label in FUND_LINES else label,
                values=values,
            )
        )
    if not any(line.label == TOTAL for line in summary_lines):
        raise ValueError(
            "the summary table of budget authority and FTE by activity has no Total line"
        )
    after = block[value_indexes[-1] + 1 :]
    notes = tuple(line.strip() for line in after if line.strip())
    return SummaryTable(years=_years(header), lines=tuple(summary_lines), notes=notes)
