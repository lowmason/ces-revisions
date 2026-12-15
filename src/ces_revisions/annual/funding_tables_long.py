"""Readers of the O12 long-history funding and staffing sources.

O12 extends O11's funding and staffing question back to fiscal 1979
(`specs/completed/ces-revision-drivers-stage-11.md`). This module holds the catalog roles of its
sources and the reader of its productivity series.
"""

from __future__ import annotations

import csv
import io
import re
from collections.abc import Iterable
from datetime import date
from pathlib import Path

import polars as pl

from ces_revisions.annual import raw
from ces_revisions.annual.funding_tables import FUNDING_SCHEMA

HISTORY_SOURCE_ROLES = frozenset(
    {
        "budget_database",
        "statute",
        "budget_appendix",
        "bureau_history",
        "budget_justification_history",
        "productivity_index",
    }
)

LONG_TABLE = "manual/bls-funding-staffing-1979.csv"
_DOLLARS = ("thousands of dollars", "nominal")
_ENACTED = ("thousands of dollars", "enacted")
LONG_SERIES: dict[str, tuple[str, str]] = {
    "budget_authority_general_funds_omb": _DOLLARS,
    "budget_authority_trust_funds_enacted": _DOLLARS,
    "budget_authority_total_final": _DOLLARS,
    "budget_authority_reductions": _DOLLARS,
    "fte_direct_actual": ("FTE", "actual direct FTE"),
    "fte_reimbursable_actual": ("FTE", "actual reimbursable FTE"),
    "workyears_direct_total": ("workyears", "direct total compensable workyears"),
    "workyears_overtime_holiday": ("workyears", "overtime and holiday hours"),
    "appendix_general_funds_enacted": _ENACTED,
    "appendix_trust_funds_enacted": _ENACTED,
}
LONG_RULING_KINDS = ("image_keyed", "definition_break")
HTML_ROW_WINDOW = 1
BLS_ACCOUNT = "16020001505"
APPROPRIATION_HEADING = re.compile(r"^\s*APPROPRIATION\s+HISTORY\s*$")

_WHITESPACE = re.compile(r"\s+")
_LETTER = re.compile(r"[A-Za-z]")
_NUMBER = re.compile(r"\d[\d,]*")
_DASH = r"\s?[-–]\s?"
_ACCOUNT = re.compile(
    rf"(?<!\d)0?(\d{{2}}){_DASH}(\d{{4}}){_DASH}(\d){_DASH}(\d){_DASH}(\d{{3}})(?!\d)"
)
_MARKER = re.compile(r"^\d+/$")
_YEAR_ROW = re.compile(r"^\s*((?:19|20)\d{2})\s")
_FOOTNOTE = re.compile(r"^\s*(\d+)/\s+(.*\S)\s*$")
_FOOTER = re.compile(r"^\s*BLS\s+-\s+\d+\s*$")
_CUT = re.compile(r"\b(?:reduction|rescission)\b", re.IGNORECASE)
_CUT_AMOUNT = re.compile(r"\b(?:reduction|rescission) of \$(\d{1,3}(?:,\d{3})*|\d+)\b")


def read_long_table(raw_dir: Path = raw.RAW_DIR) -> pl.DataFrame:
    """The keyed long-history table, typed and sorted by series and year."""
    frame = pl.read_csv(raw_dir / LONG_TABLE, schema=FUNDING_SCHEMA)
    unknown = sorted(set(frame["series"]) - LONG_SERIES.keys())
    if unknown:
        raise ValueError(f"unknown series: {', '.join(unknown)}")
    for row in frame.iter_rows(named=True):
        if (row["unit"], row["concept"]) != LONG_SERIES[row["series"]]:
            raise ValueError(
                f"{row['series']} {row['fiscal_year']}: unit or concept differs"
            )
    if frame.select("fiscal_year", "series").is_duplicated().any():
        raise ValueError("a fiscal year and series appear more than once")
    return frame.sort("series", "fiscal_year")


def printed_forms(value: int, unit: str, prose: bool) -> tuple[str, ...]:
    """The ways a keyed value can print: with and without commas, and in prose scaled."""
    forms = (f"{value:,}", str(value))
    if prose and unit == "thousands of dollars":
        forms += (f"{value * 1000:,}", f"{value / 1000:.1f} million")
    return forms


def row_label(locator: str) -> str:
    """The row label of a locator: its last comma-separated field."""
    return locator.rsplit(",", 1)[-1].strip()


def _squeeze(text: str) -> str:
    return _WHITESPACE.sub(" ", text).strip()


def _whole(form: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![\d,.]){re.escape(form)}(?!\d|[,.]\d)")


def ties_on_line(text: str, label: str, forms: tuple[str, ...]) -> bool:
    """True when one line holds the label and one form as a whole number."""
    wanted = _squeeze(label).casefold()
    patterns = [_whole(form) for form in forms]
    for line in text.splitlines():
        squeezed = _squeeze(line)
        if wanted in squeezed.casefold() and any(p.search(squeezed) for p in patterns):
            return True
    return False


def ties_in_row(text: str, label: str, forms: tuple[str, ...], window: int) -> bool:
    """True when the label's line, or one of the next `window` lines before a line
    with a word, holds one form as a whole number."""
    wanted = _squeeze(label).casefold()
    patterns = [_whole(form) for form in forms]
    lines = [_squeeze(line) for line in text.splitlines()]
    for start, line in enumerate(lines):
        if wanted not in line.casefold():
            continue
        for offset, candidate in enumerate(lines[start : start + window + 1]):
            if offset and _LETTER.search(candidate):
                break
            if any(p.search(candidate) for p in patterns):
                return True
    return False


def ties_in_source(
    source_file: str, text: str, label: str, forms: tuple[str, ...]
) -> bool:
    """Tie a value to its row: on the label's line, or for a text from HTML, which
    prints one table cell per line, within `HTML_ROW_WINDOW` lines after it and before
    the next line with a word."""
    if source_file.endswith(".htm"):
        return ties_in_row(text, label, forms, HTML_ROW_WINDOW)
    return ties_on_line(text, label, forms)


def _first_number(line: str) -> int | None:
    match = _NUMBER.search(line)
    return int(match.group().rstrip(",").replace(",", "")) if match else None


def _account_ids(lines: list[str]) -> list[tuple[int, str]]:
    return [
        (index, "".join(match.groups()))
        for index, line in enumerate(lines)
        for match in _ACCOUNT.finditer(line)
    ]


def ties_first_number(source_file: str, text: str, label: str, value: int) -> bool:
    """True when the first number printed after the label on its line is the value,
    and that line is in BLS's account block: the nearest account identification code
    above it is `BLS_ACCOUNT`, or none is above it (an OCR extract of BLS's page can
    print the code below the table). For a text from HTML whose label line holds no
    number, the first number is that of the next `HTML_ROW_WINDOW` lines before a
    line with a word."""
    wanted = _squeeze(label).casefold()
    lines = [_squeeze(line) for line in text.splitlines()]
    accounts = _account_ids(lines)
    for start, line in enumerate(lines):
        at = line.casefold().find(wanted)
        if at < 0:
            continue
        above = [code for index, code in accounts if index < start]
        if above and above[-1] != BLS_ACCOUNT:
            continue
        first = _first_number(line[at + len(wanted) :])
        if first is None and source_file.endswith(".htm"):
            for candidate in lines[start + 1 : start + HTML_ROW_WINDOW + 1]:
                if _LETTER.search(candidate):
                    break
                first = _first_number(candidate)
                if first is not None:
                    break
        if first == value:
            return True
    return False


def ties_anywhere(text: str, forms: tuple[str, ...]) -> bool:
    """True when one form appears as a whole number once whitespace runs collapse."""
    squeezed = _squeeze(text)
    return any(_whole(form).search(squeezed) for form in forms)


def omb_value(csv_text: str, fiscal_year: int) -> int:
    """The BLS row's value in the column that the year names."""
    rows = list(csv.reader(io.StringIO(csv_text)))
    if len(rows) != 2:
        raise ValueError(f"expected a header and one BLS row, found {len(rows)} rows")
    header, row = rows
    column = str(fiscal_year)
    if column not in header:
        raise ValueError(f"no column for {fiscal_year}")
    return int(row[header.index(column)].replace(",", "").replace('"', "").strip())


def _footnotes(lines: list[str]) -> dict[int, str]:
    notes: dict[int, str] = {}
    current = 0
    for line in lines:
        if not line.strip():
            if notes:
                break
            continue
        found = _FOOTNOTE.match(line)
        if found:
            current = int(found.group(1))
            notes[current] = found.group(2)
        elif current:
            notes[current] += " " + line.strip()
    return notes


def _marker_line_above(block: list[str], index: int) -> list[str]:
    """The line above a row when it holds only footnote markers, which some tables
    print over the cell they mark."""
    if index == 0:
        return []
    above = block[index - 1].split()
    if above and all(_MARKER.match(token) for token in above):
        return [block[index - 1]]
    return []


def footnote_reductions(text: str, years: Iterable[int]) -> dict[int, int]:
    """The reductions and rescissions footnoted on each asked year's Appropriation cell."""
    lines = text.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if APPROPRIATION_HEADING.match(line)), None
    )
    if start is None:
        raise ValueError("no appropriation history")
    block: list[str] = []
    for line in lines[start:]:
        if _FOOTER.match(line):
            break
        block.append(line)
    header = next((line for line in block if "Appropriation" in line), None)
    if header is None:
        raise ValueError("no Appropriation column")
    cell_end = header.index("Appropriation") + len("Appropriation")
    first_note = next(
        (i for i, line in enumerate(block) if _FOOTNOTE.match(line)), None
    )
    if first_note is None:
        raise ValueError("the appropriation history has no footnotes")
    notes = _footnotes(block[first_note:])
    rows = {
        int(found.group(1)): _marker_line_above(block, i) + [line]
        for i, line in enumerate(block[:first_note])
        if (found := _YEAR_ROW.match(line))
    }
    result: dict[int, int] = {}
    for year in years:
        if year not in rows:
            raise ValueError(f"no row for {year}")
        total = 0
        tokens = [t for line in rows[year] for t in re.finditer(r"\S+", line)]
        for token in tokens:
            if not _MARKER.match(token.group()) or token.start() < cell_end:
                continue
            note = notes.get(int(token.group()[:-1]), "")
            if not note.startswith("Reflects") or not _CUT.search(note):
                continue
            amounts = _CUT_AMOUNT.findall(note)
            if not amounts:
                raise ValueError(f"{year}: a reduction or rescission with no amount")
            total += sum(int(amount.replace(",", "")) for amount in amounts)
        result[year] = total
    return result


def read_ophnfb(raw_dir: Path = raw.RAW_DIR) -> tuple[date, pl.DataFrame]:
    """The vintage date and quarterly `OPHNFB` of the one committed ALFRED vintage."""
    files = sorted((raw_dir / "alfred").glob("ophnfb-*.csv"))
    if len(files) != 1:
        raise ValueError(f"expected one OPHNFB vintage, found {len(files)}")
    vintage = date.fromisoformat(files[0].stem.removeprefix("ophnfb-"))
    frame = pl.read_csv(files[0], infer_schema_length=0)
    ophnfb = frame.select(
        pl.col("observation_date").str.to_date().alias("quarter_start"),
        pl.col(frame.columns[1]).cast(pl.Float64).alias("ophnfb"),
    ).sort("quarter_start")
    return vintage, ophnfb
