"""O14: revision size against sample coverage and the relative standard error of Table 1.

`report` (offline) reads the built data/panel/ and data/annual/panel/, runs the five checks of
`ces_revisions.sample_coverage`, and rewrites the seven generated blocks of the O14 findings
file: the table by supersector and benchmark year, the within-sector fits, the span the data
rule out, the across-sector fits, the leave-one-out refits, the benchmark-month check and the
months kept apart. Build both panels first with
`uv run python scripts/vintage_sources.py build` and
`uv run python scripts/annual_sources.py build`.
"""

import argparse
import sys
import time

import polars as pl
from archive_inventory import replace_generated

from ces_revisions import sample_coverage as sc
from ces_revisions.annual import raw as annual_raw
from ces_revisions.vintages import raw as vintage_raw

ROOT = vintage_raw.ROOT
FINDINGS = ROOT / "specs" / "findings" / "ces-revision-drivers-stage-6-findings.md"
VINTAGE_PANEL_DIR = vintage_raw.PANEL_DIR
ANNUAL_PANEL_DIR = annual_raw.PANEL_DIR
VINTAGE_INPUTS = ("stage_changes.parquet", "panel.parquet", "collection_days.parquet")
ANNUAL_INPUTS = ("sample_panel.parquet",)
NO_VALUE = "–"
BLOCKS = (
    "o14-by-sector-year",
    "o14-within-fits",
    "o14-ruled-out",
    "o14-across-fits",
    "o14-leave-one-out",
    "o14-benchmark-months",
    "o14-apart",
)
SECTOR_LABELS = {
    "00": "Total nonfarm",
    "10": "Mining and logging",
    "20": "Construction",
    "30": "Manufacturing",
    "40": "Trade, transportation and utilities",
    "50": "Information",
    "55": "Financial activities",
    "60": "Professional and business services",
    "65": "Private education and health services",
    "70": "Leisure and hospitality",
    "80": "Other services",
    "90": "Government",
}
COVARIATE_LABELS = {
    "coverage": "Coverage per 10 points",
    "rse_level": "Level RSE per 0.1 point, few clusters",
    "rse_change": "Change RSE per 0.1 point, few clusters",
}
FORM_LABELS = {"trend": "Trend", "year": "Year effects"}
ARROWS = {"F_S": "F→S", "F_T": "F→T"}
REGIME_LABELS = {"level": "level", "one_month_change": "one-month change"}
GROUP_LABELS = {"pandemic": "Pandemic", "lapse": "Lapse-delayed"}
MEAN_HEADERS = ["NSA F→S", "NSA F→T", "SA F→S", "SA F→T"]
OPTIMISTIC = "Sector-year 95% CI (optimistic)"


def _three(value: float | None) -> str:
    return NO_VALUE if value is None else f"{value:.3f}".replace("-", "−")


def _one(value: float | None) -> str:
    return NO_VALUE if value is None else f"{value:.1f}"


def _published(value: float | None) -> str:
    """A coverage value as BLS prints it: a whole percent."""
    return NO_VALUE if value is None else f"{value:g}"


def _interval(low: float, high: float) -> str:
    return f"{_three(low)} to {_three(high)}"


def _sector(code: str) -> str:
    return f"{code} {SECTOR_LABELS[code]}"


def _table(header: list[str], rows: list[list[str]], align: str) -> str:
    """A Markdown table whose columns align as `align` says, one `l` or `r` per column."""
    if len(align) != len(header):
        raise ValueError(f"{len(header)} columns but {len(align)} alignments")
    rule = "".join("---|" if side == "l" else "---:|" for side in align)
    lines = [f"| {' | '.join(header)} |", "|" + rule]
    lines.extend(f"| {' | '.join(cells)} |" for cells in rows)
    return "\n".join(lines)


def render_by_sector_year(table: pl.DataFrame) -> str:
    """Each sector and benchmark year: months, mean revisions, coverage, RSE and marks."""
    header = [
        "Sector",
        "Benchmark year",
        "n F→S",
        "n F→T",
        *MEAN_HEADERS,
        "Coverage (%)",
        "RSE (%)",
        "RSE regime",
        "Marks",
    ]
    rows = [
        [
            _sector(row["sector"]),
            str(row["benchmark_year"]),
            str(row["months_f_s"]),
            str(row["months_f_t"]),
            *(_three(row[column]) for column in sc.REVISION_COLUMNS),
            _published(row["coverage"]),
            _one(row["rse_value"]),
            REGIME_LABELS.get(row["rse_measure"], NO_VALUE),
            row["marks"] or NO_VALUE,
        ]
        for row in table.sort("sector", "benchmark_year").iter_rows(named=True)
    ]
    return _table(header, rows, "l" + "r" * 9 + "ll")


def _fit_rows(fits: pl.DataFrame, reading: str) -> list[list[str]]:
    return [
        [
            COVARIATE_LABELS[row["covariate"]],
            row["seasonal_status"],
            ARROWS[row["transition"]],
            FORM_LABELS[row["form"]],
            str(row["n"]),
            str(row["clusters"]),
            _three(row["contrast"]),
            _three(row["se"]),
            _interval(row["low"], row["high"]),
            _interval(row["sector_year_low"], row["sector_year_high"]),
        ]
        for row in fits.filter(pl.col("reading") == reading)
        .sort(sc.FIT_KEYS)
        .iter_rows(named=True)
    ]


def _fit_table(fits: pl.DataFrame, reading: str, first: str) -> str:
    header = [
        first,
        "Status",
        "Transition",
        "Form",
        "n",
        "G",
        "Contrast",
        "SE",
        "95% CI",
        OPTIMISTIC,
    ]
    return _table(header, _fit_rows(fits, reading), "llll" + "r" * 6)


def render_within_fits(fits: pl.DataFrame) -> str:
    """The 24 primary fits: contrast, SE, interval, n, G and the sector-year interval."""
    return _fit_table(fits, "within", "Covariate")


def render_across_fits(fits: pl.DataFrame) -> str:
    """The 24 secondary fits, labeled secondary in the heading row."""
    return _fit_table(fits, "across", "Covariate (secondary)")


def render_ruled_out(spans: pl.DataFrame) -> str:
    """For each covariate, status and transition, the span of the two forms' within intervals."""
    header = ["Covariate", "Status", "Transition", "Lowest bound", "Highest bound"]
    rows = [
        [
            COVARIATE_LABELS[row["covariate"]],
            row["seasonal_status"],
            ARROWS[row["transition"]],
            _three(row["low"]),
            _three(row["high"]),
        ]
        for row in spans.sort("covariate", "seasonal_status", "transition").iter_rows(
            named=True
        )
    ]
    return _table(header, rows, "lll" + "rr")


def _left_out(row: dict) -> str:
    if row["dropped"] == "benchmark_year":
        return f"Benchmark year {row['influential']}"
    return f"Supersector {_sector(row['influential'])}"


def render_leave_one_out(refits: pl.DataFrame) -> str:
    """For each within fit and kind of unit, the refits' range and the unit that moves it most."""
    header = [
        "Covariate",
        "Status",
        "Transition",
        "Form",
        "Left out",
        "Refits",
        "Full fit",
        "Smallest",
        "Largest",
        "Most influential",
        "Contrast without it",
    ]
    rows = [
        [
            COVARIATE_LABELS[row["covariate"]],
            row["seasonal_status"],
            ARROWS[row["transition"]],
            FORM_LABELS[row["form"]],
            "Benchmark years" if row["dropped"] == "benchmark_year" else "Supersectors",
            str(row["refits"]),
            _three(row["contrast"]),
            _three(row["min_contrast"]),
            _three(row["max_contrast"]),
            _left_out(row),
            _three(row["influential_contrast"]),
        ]
        for row in refits.sort([*sc.FIT_KEYS, "dropped"]).iter_rows(named=True)
    ]
    return _table(header, rows, "lllll" + "r" * 6)


def render_benchmark_months(refits: pl.DataFrame) -> str:
    """Each within fit beside its refit without the benchmark-affected months."""
    header = [
        "Covariate",
        "Status",
        "Transition",
        "Form",
        "n",
        "Contrast",
        "95% CI",
        "Refit n",
        "Refit contrast",
        "Refit 95% CI",
        "Change",
    ]
    rows = [
        [
            COVARIATE_LABELS[row["covariate"]],
            row["seasonal_status"],
            ARROWS[row["transition"]],
            FORM_LABELS[row["form"]],
            str(row["n"]),
            _three(row["contrast"]),
            _interval(row["low"], row["high"]),
            str(row["refit_n"]),
            _three(row["refit_contrast"]),
            _interval(row["refit_low"], row["refit_high"]),
            _three(row["refit_contrast"] - row["contrast"]),
        ]
        for row in refits.sort(sc.FIT_KEYS).iter_rows(named=True)
    ]
    return _table(header, rows, "llll" + "r" * 7)


def render_apart(table: pl.DataFrame) -> str:
    """The pandemic and lapse-delayed months: mean revisions by sector, with coverage."""
    header = ["Sector", "Group", "Months", *MEAN_HEADERS, "Coverage (%)"]
    rows = [
        [
            _sector(row["sector"]),
            GROUP_LABELS[row["group"]],
            str(row["months"]),
            *(_three(row[column]) for column in sc.REVISION_COLUMNS),
            _one(row["coverage"]),
        ]
        for row in table.iter_rows(named=True)
    ]
    return _table(header, rows, "ll" + "r" * 6)


def _missing(directory, names, build: str) -> list[str]:
    absent = [name for name in names if not (directory / name).exists()]
    if not absent:
        return []
    return [
        (
            f"missing {', '.join(absent)} in {directory}: run "
            f"`uv run python scripts/{build}.py build` first"
        )
    ]


def _counts(fits: pl.DataFrame, covariate: str, column: str) -> str:
    """The distinct values of `column` over the covariate's fits, in F→S then F→T order."""
    rows = fits.filter(
        (pl.col("covariate") == covariate) & (pl.col("reading") == "within")
    ).sort("transition")
    values = list(dict.fromkeys(rows[column].to_list()))
    return " and ".join(str(value) for value in values)


def _sizes(fits: pl.DataFrame) -> str:
    parts = []
    for covariate, label in (
        ("coverage", "coverage"),
        ("rse_level", "level RSE"),
        ("rse_change", "change RSE"),
    ):
        n = _counts(fits, covariate, "n")
        clusters = _counts(fits, covariate, "clusters")
        parts.append(f"{label} n {n}, G {clusters}")
    return "; ".join(parts)


def report() -> int:
    started = time.perf_counter()
    problems = _missing(
        VINTAGE_PANEL_DIR, VINTAGE_INPUTS, "vintage_sources"
    ) + _missing(ANNUAL_PANEL_DIR, ANNUAL_INPUTS, "annual_sources")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    changes = pl.read_parquet(VINTAGE_PANEL_DIR / "stage_changes.parquet")
    panel = (
        pl.scan_parquet(VINTAGE_PANEL_DIR / "panel.parquet")
        .filter(
            pl.col("source") == "cesvinall",
            pl.col("measure") == "level",
            pl.col("release_stage") == "F",
        )
        .collect()
    )
    days = pl.read_parquet(VINTAGE_PANEL_DIR / "collection_days.parquet")
    sample_panel = pl.read_parquet(ANNUAL_PANEL_DIR / "sample_panel.parquet")
    sample = sc.revision_sample(changes, panel, days)
    failures = sc.run_checks(changes, panel, sample_panel, sample)
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    covariates = sc.covariates(sample_panel)
    fits = sc.association_fits(sample, covariates)
    blocks = {
        "o14-by-sector-year": render_by_sector_year(
            sc.sector_year_table(sample, covariates)
        ),
        "o14-within-fits": render_within_fits(fits),
        "o14-ruled-out": render_ruled_out(sc.ruled_out(fits)),
        "o14-across-fits": render_across_fits(fits),
        "o14-leave-one-out": render_leave_one_out(sc.leave_one_out(sample, covariates)),
        "o14-benchmark-months": render_benchmark_months(
            sc.benchmark_month_refits(sample, covariates)
        ),
        "o14-apart": render_apart(sc.apart_table(sample, covariates)),
    }
    document = FINDINGS.read_text(encoding="utf-8")
    for name in BLOCKS:
        # Blank lines keep each table a block of its own beside the HTML-comment markers.
        document = replace_generated(document, name, f"\n{blocks[name]}\n\n")
    FINDINGS.write_text(document, encoding="utf-8")
    elapsed = time.perf_counter() - started
    print(f"report: {_sizes(fits)}, {elapsed:.1f} s")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["report"])
    parser.parse_args(argv)
    return report()


if __name__ == "__main__":
    raise SystemExit(main())
