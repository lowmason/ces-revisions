"""Readers of BLS funding and staffing sources for O11.

O11 asks how revision size moves with BLS funding and staffing
(`specs/completed/ces-revision-drivers-stage-4.md`). Its budget authority and actual FTE come
from the table "Summary Budget Authority and FTE by Activity" in each BLS volume of
the Department of Labor's Congressional Budget Justification (CBJ), read here from
the `pdftotext -layout` text committed beside each PDF.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import polars as pl

from ces_revisions.annual import raw

SUMMARY_HEADING = re.compile(
    r"^\s*SUMMARY\s+BUDGET\s+AUTHORITY\s+AND\s+FTE\s+BY\s+ACTIVITY\s*$"
)
TOTAL = "Total"
FUND_LINES = ("General Funds", "Unemployment Trust Funds")
SOURCE_ROLES = frozenset(
    {"budget_justification", "transition_brief", "price_deflator", "opm_headcount"}
)
# Two CBJs that were catalogued before O11 under another role, and that the keyed table cites.
# `annual_sources.py fetch` keeps them as committed, as it keeps the O11 roles.
KEYED_EARLIER_SOURCES = frozenset({"dol/cbj-2024-v3-01.pdf", "dol/cbj-2027-v3-01.pdf"})

FUNDING_TABLE = "manual/bls-funding-staffing.csv"
FUNDING_SCHEMA = {
    "fiscal_year": pl.Int32,
    "series": pl.String,
    "value": pl.Int64,
    "unit": pl.String,
    "concept": pl.String,
    "reference_date": pl.Date,
    "source_file": pl.String,
    "source_locator": pl.String,
    "note": pl.String,
    "owner_ruling": pl.String,
}
_DOLLARS = ("thousands of dollars", "nominal")
_ACTUAL = ("FTE", "actual FTE")
SERIES: dict[str, tuple[str, str]] = {
    "budget_authority_total": _DOLLARS,
    "budget_authority_general_funds": _DOLLARS,
    "budget_authority_trust_funds": _DOLLARS,
    "budget_authority_one_time": _DOLLARS,
    "fte_actual": _ACTUAL,
    "brief_fte_actual": _ACTUAL,
    "fte_plan": ("FTE", "planned FTE"),
    "opm_headcount": ("persons", "headcount"),
}
STANDING_LINES = frozenset(
    {
        "Labor Force Statistics",
        "Employment and Unemployment Statistics",
        "Labor Market Information",
        "Prices and Cost of Living",
        "Compensation and Working Conditions",
        "Productivity and Technology",
        "Executive Direction and Staff Services",
    }
)
ONE_TIME_LINES = frozenset({"Headquarters Relocation"})
RULING_KINDS = ("fte_concept", "definition_break", "one_time_in_standing")

_FOOTER = re.compile(r"^\s*BLS\s+-\s+\d+\s*$")
_NUMBER = re.compile(r"^(?:-\$|-|\$)?(?:\d{1,3}(?:,\d{3})+|\d+)$")
_MARKER = re.compile(r"^(.*?)\s*(\d+/)$")
_YEAR = re.compile(r"(?:FY\s*)?\b((?:19|20)\d{2})\b")
_ACTUAL_NOTE = re.compile(r"FY\s*(\d{4})\s+reflects\s+actual\s+FTE", re.IGNORECASE)
_BASIS = re.compile(r"comparable|restated", re.IGNORECASE)
_RULING = re.compile(r"^(\w+): \S.* \(owner, \d{4}-\d{2}-\d{2}\)$")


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
    header: tuple[str, ...] = ()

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
    for index, (label, values) in items:
        above = block[index - 1].strip()
        if index > value_indexes[0] and above and parsed[index - 1] is None:
            label = f"{above} {label}"  # an activity label wrapped onto two lines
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
    return SummaryTable(
        years=_years(header),
        lines=tuple(summary_lines),
        notes=notes,
        header=tuple(line.strip() for line in header if line.strip()),
    )


def unlisted_lines(table: SummaryTable) -> tuple[str, ...]:
    """The activity lines, Total aside, that neither line list names, in table order."""
    return tuple(
        line.label
        for line in table.lines
        if line.parent == line.label
        and line.label != TOTAL
        and line.label not in STANDING_LINES | ONE_TIME_LINES
    )


def actual_fte_year(table: SummaryTable) -> int | None:
    """The year of the note "FY <year> reflects actual FTE", if the table has one."""
    for note in table.notes:
        found = _ACTUAL_NOTE.search(note)
        if found:
            return int(found.group(1))
    return None


def basis_markers(table: SummaryTable) -> tuple[str, ...]:
    """The Total line's footnote marker, then each "comparable" or "restated" heading."""
    total = next(line for line in table.lines if line.label == TOTAL)
    markers = (total.marker,) if total.marker else ()
    return markers + tuple(line for line in table.header if _BASIS.search(line))


def one_time_amount(table: SummaryTable, column: int) -> int:
    """The column's amount summed over the one-time activity lines."""
    return sum(
        line.values[2 * column + 1]
        for line in table.lines
        if line.label in ONE_TIME_LINES and line.parent == line.label
    )


def accepts(ruling: str | None, kind: str) -> bool:
    """True only for a ruling written `<kind>: <ruling> (owner, YYYY-MM-DD)`."""
    found = _RULING.match(ruling or "")
    return found is not None and found.group(1) == kind


def read_funding_table(raw_dir: Path = raw.RAW_DIR) -> pl.DataFrame:
    """The keyed funding and staffing table, typed and sorted by series and year."""
    frame = pl.read_csv(raw_dir / FUNDING_TABLE, schema=FUNDING_SCHEMA)
    unknown = sorted(set(frame["series"]) - SERIES.keys())
    if unknown:
        raise ValueError(f"unknown series: {', '.join(unknown)}")
    for row in frame.iter_rows(named=True):
        if (row["unit"], row["concept"]) != SERIES[row["series"]]:
            raise ValueError(
                f"{row['series']} {row['fiscal_year']}: unit or concept differs"
            )
    if frame.select("fiscal_year", "series").is_duplicated().any():
        raise ValueError("a fiscal year and series appear more than once")
    return frame.sort("series", "fiscal_year")


def read_gdpdef(raw_dir: Path = raw.RAW_DIR) -> tuple[date, pl.DataFrame]:
    """The vintage date and quarterly `GDPDEF` of the one committed ALFRED vintage."""
    files = sorted((raw_dir / "alfred").glob("gdpdef-*.csv"))
    if len(files) != 1:
        raise ValueError(f"expected one GDPDEF vintage, found {len(files)}")
    vintage = date.fromisoformat(files[0].stem.removeprefix("gdpdef-"))
    frame = pl.read_csv(files[0], infer_schema_length=0)
    gdpdef = frame.select(
        pl.col("observation_date").str.to_date().alias("quarter_start"),
        pl.col(frame.columns[1]).cast(pl.Float64).alias("gdpdef"),
    ).sort("quarter_start")
    return vintage, gdpdef
