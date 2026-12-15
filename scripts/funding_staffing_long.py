"""O12: revision size against BLS funding and staffing since FY1979, for total nonfarm.

`report` (offline) reads the built data/panel/ and the committed O12 sources in
data/annual/raw/ (the long keyed table, Stage 4's keyed table, the ALFRED vintages of
`GDPDEF` and `OPHNFB`), and rewrites the nine generated blocks of the O12 findings file: the
table by fiscal year, the keyed sources, the FTE overlap, the definition breaks, the 32 fits,
the 16 bridge fits, the leave-one-year-out refits, the pandemic months and the lapse-delayed
months. It stops, writing nothing, when a source check fails or a covariate has a gap. Build
data/panel/ first with `uv run python scripts/vintage_sources.py build`.
"""

import argparse
import sys
import time
from datetime import date

import polars as pl
from archive_inventory import replace_generated

from ces_revisions import funding_staffing as stage4
from ces_revisions.annual import raw as annual_raw
from ces_revisions.annual.funding_tables import read_funding_table, read_gdpdef
from ces_revisions.annual.funding_tables_long import read_long_table, read_ophnfb
from ces_revisions.collection_window import absolute_revisions
from ces_revisions.first_closing import MAIN
from ces_revisions.funding_staffing_long import (
    COVARIATES,
    FIRST_YEAR,
    FIT_KEYS,
    LAST_FIT_YEAR,
    REVISION_COLUMNS,
    breaks_table,
    bridge,
    covariates,
    dropped_without_level,
    fiscal_year_table,
    fits,
    fte_overlap,
    fte_stops,
    latest_levels,
    leave_one_year_out,
    omb_overlap,
    omb_stops,
    revision_sample,
    with_thousands,
)
from ces_revisions.vintages.raw import PANEL_DIR, ROOT

FINDINGS = ROOT / "specs" / "findings" / "ces-revision-drivers-stage-11-findings.md"
INPUTS = ("panel.parquet", "collection_days.parquet")
ANNUAL_RAW_DIR = annual_raw.RAW_DIR
NO_VALUE = "–"
MEANS = ["NSA F→S (%)", "NSA F→T (%)", "SA F→S (%)", "SA F→T (%)"]
COVARIATE_LABELS = {
    "budget": "Real budget",
    "general_fund": "Real general fund",
    "fte": "Raw FTE",
    "fte_adjusted": "Adjusted FTE",
}
FORM_LABELS = {"no_trend": "No trend", "trend": "Trend"}
ARROWS = {"F_S": "F→S", "F_T": "F→T"}
APPENDIX_GAP_YEARS = (1999, 2008)


def _one(value: float | None) -> str:
    return NO_VALUE if value is None else f"{value:.1f}"


def _three(value: float | None) -> str:
    return NO_VALUE if value is None else f"{value:.3f}"


def _whole(value: float | None) -> str:
    return NO_VALUE if value is None else f"{round(value):,}"


def _text(value: str | None) -> str:
    return NO_VALUE if value is None else value


def _interval(low: float, high: float, digits: int = 3) -> str:
    return f"{low:.{digits}f} to {high:.{digits}f}"


def _table(header: list[str], rows: list[list[str]], align: str) -> str:
    """A Markdown table whose columns align as `align` says, one `l` or `r` per column."""
    if len(align) != len(header):
        raise ValueError(f"{len(header)} columns but {len(align)} alignments")
    rule = "".join("---|" if side == "l" else "---:|" for side in align)
    lines = [f"| {' | '.join(header)} |", "|" + rule]
    lines.extend(f"| {' | '.join(cells)} |" for cells in rows)
    return "\n".join(lines)


def _fte(row: dict) -> str:
    if row["fte"] is None:
        return NO_VALUE
    marked = APPENDIX_GAP_YEARS[0] <= row["fiscal_year"] <= APPENDIX_GAP_YEARS[1]
    return f"{row['fte']:,} (Appendix)" if marked else f"{row['fte']:,}"


def render_by_year(table: pl.DataFrame) -> str:
    """FY1979–FY2026: months, mean revisions in percent, funding, FTE and productivity."""
    header = [
        "Fiscal year",
        "n F→S",
        "n F→T",
        *MEANS,
        "Budget (\\$000)",
        "Real budget (FY2025 \\$000)",
        "General fund (\\$000)",
        "Real general fund (FY2025 \\$000)",
        "Actual FTE",
        "FTE source",
        "Productivity",
        "Adjusted FTE",
        "Reimbursable FTE",
    ]
    rows = [
        [
            str(row["fiscal_year"]),
            str(row["n_f_s"]),
            str(row["n_f_t"]),
            *(_three(row[column]) for column in REVISION_COLUMNS),
            _whole(row["budget_k"]),
            _whole(row["real_budget"]),
            _whole(row["general_fund"]),
            _whole(row["real_general_fund"]),
            _fte(row),
            _text(row["fte_source"]),
            _one(row["productivity"]),
            _whole(row["fte_adjusted"]),
            _whole(row["fte_reimbursable"]),
        ]
        for row in table.sort("fiscal_year").iter_rows(named=True)
    ]
    return _table(header, rows, "l" + "r" * 6 + "r" * 4 + "rlrrr")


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


def render_fte_overlap(overlap: pl.DataFrame) -> str:
    """The Appendix's direct FTE beside Stage 4's, and the difference."""
    header = ["Fiscal year", "Appendix FTE", "Stage 4 FTE", "Difference"]
    rows = [
        [
            str(row["fiscal_year"]),
            f"{row['appendix']:,}",
            f"{row['o11']:,}",
            f"{row['difference']:,}",
        ]
        for row in overlap.sort("fiscal_year").iter_rows(named=True)
    ]
    return _table(header, rows, "lrrr")


def render_breaks(breaks: pl.DataFrame) -> str:
    """Each definition break with its treatment, in the order the table lists them."""
    header = ["Fiscal years", "Series", "Change", "Treatment", "Detail"]
    rows = [
        [
            row["fiscal_years"],
            f"`{row['series']}`",
            row["change"],
            row["treatment"],
            _text(row["detail"]),
        ]
        for row in breaks.iter_rows(named=True)
    ]
    return _table(header, rows, "lllll")


def _fit_cells(row: dict) -> list[str]:
    return [
        row["seasonal_status"],
        ARROWS[row["transition"]],
        COVARIATE_LABELS[row["covariate"]],
        FORM_LABELS[row["form"]],
        str(row["n"]),
        str(row["clusters"]),
    ]


def render_fits(table: pl.DataFrame) -> str:
    """One row per fit, with the contrast and its interval in points and in thousands of jobs."""
    header = [
        "Status",
        "Transition",
        "Covariate",
        "Form",
        "n",
        "G",
        "Contrast, 10% less (points)",
        "SE",
        "95% CI",
        "Contrast, 10% less (thousands of jobs, FY2025 level)",
        "95% CI, 10% less (thousands of jobs, FY2025 level)",
    ]
    rows = [
        [
            *_fit_cells(row),
            _three(row["contrast"]),
            _three(row["contrast_se"]),
            _interval(row["contrast_low"], row["contrast_high"]),
            _one(row["contrast_thousands"]),
            _interval(row["contrast_low_thousands"], row["contrast_high_thousands"], 1),
        ]
        for row in table.sort(FIT_KEYS).iter_rows(named=True)
    ]
    return _table(header, rows, "llllrr" + "rrrrr")


def render_bridge(table: pl.DataFrame) -> str:
    """The 16 FY2009–FY2025 fits beside Stage 4's contrast, in Stage 4's own units."""
    header = [
        "Status",
        "Transition",
        "Covariate",
        "Form",
        "n",
        "G",
        "Contrast, 10% less (points)",
        "95% CI",
        "Stage 4 contrast",
        "Stage 4 value (thousands of jobs)",
        "Stage 4 95% CI",
    ]
    rows = [
        [
            *_fit_cells(row),
            _three(row["contrast"]),
            _interval(row["contrast_low"], row["contrast_high"]),
            row["o11_label"],
            _one(row["o11_contrast"]),
            _interval(row["o11_contrast_low"], row["o11_contrast_high"], 1),
        ]
        for row in table.sort(FIT_KEYS).iter_rows(named=True)
    ]
    return _table(header, rows, "llllrr" + "rrlrr")


def render_leave_one_out(refits: pl.DataFrame) -> str:
    """For each fit, the full contrast, its range over the refits and the year that moves it most."""
    header = [
        "Status",
        "Transition",
        "Covariate",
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
            _three(row["contrast"]),
            _three(row["min_contrast"]),
            _three(row["max_contrast"]),
            f"FY{row['influential_year']}",
            _three(row["influential_contrast"]),
        ]
        for row in refits.sort(FIT_KEYS).iter_rows(named=True)
    ]
    return _table(header, rows, "llll" + "r" * 5)


def render_pandemic(table: pl.DataFrame) -> str:
    """March 2020 to December 2021 by fiscal year: months and mean revisions in percent."""
    header = ["Fiscal year", "Months", *MEANS]
    rows = [
        [
            str(row["fiscal_year"]),
            str(row["months"]),
            *(_three(row[column]) for column in REVISION_COLUMNS),
        ]
        for row in table.sort("fiscal_year").iter_rows(named=True)
    ]
    return _table(header, rows, "l" + "r" * 5)


def _month(value: date) -> str:
    return value.strftime("%Y-%m")


def render_lapse(table: pl.DataFrame) -> str:
    """Each lapse-delayed month with its release date and revisions in percent."""
    header = ["Reference month", "Fiscal year", "Release date", *MEANS]
    rows = [
        [
            _month(row["reference_month"]),
            str(row["fiscal_year"]),
            NO_VALUE
            if row["release_date"] is None
            else row["release_date"].isoformat(),
            *(_three(row[column]) for column in REVISION_COLUMNS),
        ]
        for row in table.sort("reference_month").iter_rows(named=True)
    ]
    return _table(header, rows, "lll" + "r" * 4)


def null_covariates(sample: pl.DataFrame, covs: pl.DataFrame) -> list[str]:
    """One message for each fitted fiscal year whose log covariate is null.

    A fitted year is one with main-sample months between FY1979 and FY2025. A year with none
    (FY2021) is not a cluster, so a gap there is no gap.
    """
    years = sorted(
        set(
            sample.filter(
                pl.col("sample") == MAIN,
                pl.col("fiscal_year").is_between(FIRST_YEAR, LAST_FIT_YEAR),
            )["fiscal_year"]
        )
    )
    fitted = covs.filter(pl.col("fiscal_year").is_in(years)).sort("fiscal_year")
    return [
        f"FY{row['fiscal_year']}: {column} is null"
        for row in fitted.iter_rows(named=True)
        for column in (f"log_{name}" for name in COVARIATES)
        if row[column] is None
    ]


def _stop(messages: list[str]) -> int:
    for message in messages:
        print(message, file=sys.stderr)
    return 1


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
    panel = pl.read_parquet(PANEL_DIR / "panel.parquet")
    levels = latest_levels(panel)
    revisions = absolute_revisions(panel, days)
    sample = revision_sample(revisions, days, levels)
    stage4_keyed = read_funding_table(ANNUAL_RAW_DIR)
    long = read_long_table(ANNUAL_RAW_DIR)
    _, gdpdef = read_gdpdef(ANNUAL_RAW_DIR)
    _, ophnfb = read_ophnfb(ANNUAL_RAW_DIR)
    fte_table = fte_overlap(long, stage4_keyed)
    stops = omb_stops(omb_overlap(long, stage4_keyed)) + fte_stops(fte_table)
    if stops:
        return _stop(stops)
    covs = covariates(long, stage4_keyed, gdpdef, ophnfb)
    gaps = null_covariates(sample, covs)
    if gaps:
        return _stop(gaps)
    stage4_sample = stage4.revision_sample(revisions, days)
    stage4_fits = stage4.funding_fits(
        stage4_sample,
        stage4.covariates(stage4_keyed, stage4.fiscal_year_deflator(gdpdef)),
    )
    in_percent = sample.with_columns(absolute_revision=pl.col("revision_percent"))
    blocks = {
        "o12-by-year": render_by_year(fiscal_year_table(sample, covs)),
        "o12-sources": render_sources(long),
        "o12-fte-overlap": render_fte_overlap(fte_table),
        "o12-breaks": render_breaks(breaks_table(long)),
        "o12-fits": render_fits(with_thousands(fits(sample, covs), levels)),
        "o12-bridge": render_bridge(bridge(sample, covs, stage4_fits)),
        "o12-leave-one-out": render_leave_one_out(leave_one_year_out(sample, covs)),
        "o12-pandemic": render_pandemic(stage4.pandemic_table(in_percent)),
        "o12-lapse": render_lapse(stage4.lapse_table(in_percent)),
    }
    document = FINDINGS.read_text(encoding="utf-8")
    for name, body in blocks.items():
        # Blank lines keep each table a block of its own beside the HTML-comment markers.
        document = replace_generated(document, name, f"\n{body}\n\n")
    FINDINGS.write_text(document, encoding="utf-8")
    elapsed = time.perf_counter() - started
    dropped = dropped_without_level(revisions, levels)
    print(
        f"report: {sample.height} revisions, {dropped} dropped without a level, "
        f"{elapsed:.1f} s"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["report"])
    parser.parse_args(argv)
    return report()


if __name__ == "__main__":
    raise SystemExit(main())
