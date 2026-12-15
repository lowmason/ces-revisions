"""O11: revision size against BLS funding and staffing, for total nonfarm.

`report` (offline) reads the built data/panel/ and the committed O11 sources in
data/annual/raw/ (the keyed funding table and the ALFRED vintage of `GDPDEF`), and rewrites
the generated blocks of the O11 findings file: the table by fiscal year, the keyed sources, the
16 fits paired by form, the leave-one-year-out refits, the pandemic months and the lapse-delayed
months. Build data/panel/ first with `uv run python scripts/vintage_sources.py build`.
"""

import argparse
import sys
import time
from datetime import date

import polars as pl
from archive_inventory import replace_generated

from ces_revisions.annual import raw as annual_raw
from ces_revisions.annual.funding_tables import read_funding_table, read_gdpdef
from ces_revisions.collection_window import absolute_revisions
from ces_revisions.funding_staffing import (
    FIT_KEYS,
    REVISION_COLUMNS,
    covariates,
    fiscal_year_deflator,
    fiscal_year_table,
    funding_fits,
    lapse_table,
    leave_one_year_out,
    pandemic_table,
    revision_sample,
)
from ces_revisions.vintages.raw import PANEL_DIR, ROOT

FINDINGS = ROOT / "specs" / "findings" / "ces-revision-drivers-stage-4-findings.md"
INPUTS = ("panel.parquet", "collection_days.parquet")
ANNUAL_RAW_DIR = annual_raw.RAW_DIR
NO_VALUE = "–"
MEANS = ["NSA F→S", "NSA F→T", "SA F→S", "SA F→T"]
COVARIATE_LABELS = {"budget": "Real budget −10%", "fte": "100 fewer FTE"}
FORM_LABELS = {"no_trend": "No trend", "trend": "Trend"}
ARROWS = {"F_S": "F→S", "F_T": "F→T"}


def _one(value: float | None) -> str:
    return NO_VALUE if value is None else f"{value:.1f}"


def _whole(value: float | None) -> str:
    return NO_VALUE if value is None else f"{round(value):,}"


def _interval(low: float, high: float) -> str:
    return f"{low:.1f} to {high:.1f}"


def _table(header: list[str], rows: list[list[str]], align: str) -> str:
    """A Markdown table whose columns align as `align` says, one `l` or `r` per column."""
    if len(align) != len(header):
        raise ValueError(f"{len(header)} columns but {len(align)} alignments")
    rule = "".join("---|" if side == "l" else "---:|" for side in align)
    lines = [f"| {' | '.join(header)} |", "|" + rule]
    lines.extend(f"| {' | '.join(cells)} |" for cells in rows)
    return "\n".join(lines)


def _real_budget(row: dict) -> str:
    if row["real_budget_authority"] is not None:
        return _whole(row["real_budget_authority"])
    quarters = row["deflator_quarters"]
    if quarters is not None and row["budget_authority_total"] is not None:
        return f"{NO_VALUE} ({quarters} quarters)"
    return NO_VALUE


def _fte(row: dict) -> str:
    if row["fte"] is None:
        return NO_VALUE
    return f"{row['fte']:,} (plan)" if row["fte_is_plan"] else f"{row['fte']:,}"


def _opm(row: dict) -> str:
    if row["opm_headcount"] is None:
        return NO_VALUE
    return f"{row['opm_headcount']:,} ({row['opm_date'].isoformat()})"


def render_by_year(table: pl.DataFrame) -> str:
    """FY2009–FY2026: months, mean absolute revisions, budget, FTE and OPM headcount."""
    header = [
        "Fiscal year",
        "n F→S",
        "n F→T",
        *MEANS,
        "Budget authority (\\$000)",
        "One-time (\\$000)",
        "Real budget authority (FY2025 \\$000)",
        "Actual FTE",
        "OPM headcount",
    ]
    rows = [
        [
            str(row["fiscal_year"]),
            str(row["n_f_s"]),
            str(row["n_f_t"]),
            *(_one(row[column]) for column in REVISION_COLUMNS),
            _whole(row["budget_authority_total"]),
            _whole(row["budget_authority_one_time"]),
            _real_budget(row),
            _fte(row),
            _opm(row),
        ]
        for row in table.sort("fiscal_year").iter_rows(named=True)
    ]
    return _table(header, rows, "l" + "r" * 11)


def render_sources(keyed: pl.DataFrame) -> str:
    """Each keyed value with its unit, source document and locator."""
    header = ["Fiscal year", "Series", "Value", "Unit", "Source", "Locator"]
    rows = [
        [
            str(row["fiscal_year"]),
            f"`{row['series']}`",
            f"{row['value']:,}",
            row["unit"],
            f"`{row['source_file']}`",
            row["source_locator"],
        ]
        for row in keyed.sort("fiscal_year", "series").iter_rows(named=True)
    ]
    return _table(header, rows, "llrlll")


def render_fits(fits: pl.DataFrame) -> str:
    """F9: one row per series and covariate, the two forms side by side, then their span."""
    header = ["Status", "Transition", "Contrast", "n", "G"]
    for form in FORM_LABELS.values():
        header += [form, "SE", "95% CI"]
    header.append("Span of the two intervals")
    rows = []
    for (status, transition, covariate), group in fits.sort(FIT_KEYS).group_by(
        "seasonal_status", "transition", "covariate", maintain_order=True
    ):
        forms = {row["form"]: row for row in group.iter_rows(named=True)}
        sizes = {(row["n"], row["clusters"]) for row in forms.values()}
        if set(forms) != set(FORM_LABELS) or len(sizes) != 1:
            raise ValueError(f"{status} {transition} {covariate}: forms do not pair")
        n, clusters = sizes.pop()
        cells = [
            status,
            ARROWS[transition],
            COVARIATE_LABELS[covariate],
            str(n),
            str(clusters),
        ]
        for form in FORM_LABELS:
            row = forms[form]
            cells += [
                _one(row["contrast"]),
                _one(row["contrast_se"]),
                _interval(row["contrast_low"], row["contrast_high"]),
            ]
        cells.append(
            _interval(
                min(row["contrast_low"] for row in forms.values()),
                max(row["contrast_high"] for row in forms.values()),
            )
        )
        rows.append(cells)
    return _table(header, rows, "lll" + "r" * 9)


def render_leave_one_out(refits: pl.DataFrame) -> str:
    """For each fit, the full contrast, its range over the refits and the year that moves it most."""
    header = [
        "Status",
        "Transition",
        "Contrast",
        "Form",
        "Full fit",
        "Smallest",
        "Largest",
        "Year that moves it most",
        "Contrast without it",
    ]
    rows = [
        [
            row["seasonal_status"],
            ARROWS[row["transition"]],
            COVARIATE_LABELS[row["covariate"]],
            FORM_LABELS[row["form"]],
            _one(row["contrast"]),
            _one(row["min_contrast"]),
            _one(row["max_contrast"]),
            f"FY{row['influential_year']}",
            _one(row["influential_contrast"]),
        ]
        for row in refits.sort(FIT_KEYS).iter_rows(named=True)
    ]
    return _table(header, rows, "llll" + "r" * 5)


def render_pandemic(table: pl.DataFrame) -> str:
    """March 2020 to December 2021 by fiscal year: months and mean absolute revisions."""
    header = ["Fiscal year", "Months", *MEANS]
    rows = [
        [
            str(row["fiscal_year"]),
            str(row["months"]),
            *(_one(row[column]) for column in REVISION_COLUMNS),
        ]
        for row in table.sort("fiscal_year").iter_rows(named=True)
    ]
    return _table(header, rows, "l" + "r" * 5)


def _month(value: date) -> str:
    return value.strftime("%Y-%m")


def render_lapse(table: pl.DataFrame) -> str:
    """Each lapse-delayed month with its release date and absolute revisions."""
    header = ["Reference month", "Fiscal year", "Release date", *MEANS]
    rows = [
        [
            _month(row["reference_month"]),
            str(row["fiscal_year"]),
            NO_VALUE
            if row["release_date"] is None
            else row["release_date"].isoformat(),
            *(_one(row[column]) for column in REVISION_COLUMNS),
        ]
        for row in table.sort("reference_month").iter_rows(named=True)
    ]
    return _table(header, rows, "lll" + "r" * 4)


def report() -> int:
    started = time.perf_counter()
    missing = [name for name in INPUTS if not (PANEL_DIR / name).exists()]
    if missing:
        print(
            f"missing {', '.join(missing)} in {PANEL_DIR}: run "
            "`uv run python scripts/vintage_sources.py build` first",
            file=sys.stderr,
        )
        return 1
    days = pl.read_parquet(PANEL_DIR / "collection_days.parquet")
    revisions = absolute_revisions(pl.read_parquet(PANEL_DIR / "panel.parquet"), days)
    sample = revision_sample(revisions, days)
    keyed = read_funding_table(ANNUAL_RAW_DIR)
    _, gdpdef = read_gdpdef(ANNUAL_RAW_DIR)
    covs = covariates(keyed, fiscal_year_deflator(gdpdef))
    blocks = {
        "o11-by-year": render_by_year(fiscal_year_table(sample, covs)),
        "o11-sources": render_sources(keyed),
        "o11-fits": render_fits(funding_fits(sample, covs)),
        "o11-leave-one-out": render_leave_one_out(leave_one_year_out(sample, covs)),
        "o11-pandemic": render_pandemic(pandemic_table(sample)),
        "o11-lapse": render_lapse(lapse_table(sample)),
    }
    document = FINDINGS.read_text(encoding="utf-8")
    for name, body in blocks.items():
        # Blank lines keep each table a block of its own beside the HTML-comment markers.
        document = replace_generated(document, name, f"\n{body}\n\n")
    FINDINGS.write_text(document, encoding="utf-8")
    elapsed = time.perf_counter() - started
    print(f"report: {sample.height} revisions, {elapsed:.1f} s")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["report"])
    parser.parse_args(argv)
    return report()


if __name__ == "__main__":
    raise SystemExit(main())
