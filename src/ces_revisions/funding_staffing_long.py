"""O12's derived funding and staffing series, FY1979 to FY2026, and their stop checks.

O12 (`specs/ces-revision-drivers-stage-11.md`) joins the long keyed table of
`ces_revisions.annual.funding_tables_long` to Stage 4's keyed table, which this module
reads and never changes. It derives budget authority, the general fund and raw FTE, and
it compares the sources where they overlap. A difference past a tolerance is a stop for
an owner ruling.
"""

from __future__ import annotations

import polars as pl

FIRST_YEAR = 1979
OMB_LAST_YEAR = 2015
CBJ_FIRST_YEAR = 2009
LAST_FIT_YEAR = 2025
PLAN_YEAR = 2026
OMB_TOLERANCE = 500
OMB_EXPLAINED = (2010, 2011)
OVERLAP_TOLERANCE = 50

_TRUST_FIRST_YEAR = 1984
_TRUST_LAST_YEAR = 1997
_FINAL_FIRST_YEAR = 1998
_FINAL_LAST_YEAR = 2008
_FTE_APPENDIX_FIRST_YEAR = 1980
_FTE_LAST_APPENDIX_OVERLAP_YEAR = 2016


def _values(frame: pl.DataFrame, series: str, years: range) -> dict[int, int]:
    """One series' values for those of the years that have a row.

    A year with no row is left out, not refused: the tests of the keyed table check that
    every year has its row.
    """
    return {
        row["fiscal_year"]: row["value"]
        for row in frame.filter(pl.col("series") == series).iter_rows(named=True)
        if row["fiscal_year"] in years
    }


def budget_k(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame:
    """Budget authority in thousands of dollars, FY1979 to FY2026, and how each year is built."""
    omb_years = range(FIRST_YEAR, _FINAL_FIRST_YEAR)
    omb = _values(long, "budget_authority_general_funds_omb", omb_years)
    trust = _values(
        long,
        "budget_authority_trust_funds_enacted",
        range(_TRUST_FIRST_YEAR, _TRUST_LAST_YEAR + 1),
    )
    final = _values(
        long,
        "budget_authority_total_final",
        range(_FINAL_FIRST_YEAR, _FINAL_LAST_YEAR + 1),
    )
    total = _values(
        stage4, "budget_authority_total", range(CBJ_FIRST_YEAR, PLAN_YEAR + 1)
    )
    rows: list[tuple[int, int, str]] = []
    rows += [(y, v, "general fund") for y, v in omb.items() if y < _TRUST_FIRST_YEAR]
    rows += [
        (y, omb[y] + t, "general fund + trust fund")
        for y, t in trust.items()
        if y in omb
    ]
    rows += [(y, v, "final appropriation") for y, v in final.items()]
    rows += [(y, v, "O11 total") for y, v in total.items()]
    rows.sort()
    return pl.DataFrame(
        rows,
        schema={
            "fiscal_year": pl.Int32,
            "budget_k": pl.Int64,
            "construction": pl.String,
        },
        orient="row",
    )


def general_fund(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame:
    """The general fund in thousands of dollars: OMB's to FY2015, Stage 4's after."""
    omb = _values(
        long,
        "budget_authority_general_funds_omb",
        range(FIRST_YEAR, OMB_LAST_YEAR + 1),
    )
    o11 = _values(
        stage4,
        "budget_authority_general_funds",
        range(OMB_LAST_YEAR + 1, PLAN_YEAR + 1),
    )
    rows = [(year, value, "OMB") for year, value in omb.items()]
    rows += [(year, value, "O11") for year, value in o11.items()]
    return pl.DataFrame(
        rows,
        schema={
            "fiscal_year": pl.Int32,
            "general_fund": pl.Int64,
            "source": pl.String,
        },
        orient="row",
    )


def raw_fte(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame:
    """Raw FTE, FY1979 to FY2025: derived for FY1979, then the Appendix, then Stage 4's."""
    direct = _values(long, "workyears_direct_total", range(FIRST_YEAR, FIRST_YEAR + 1))
    overtime = _values(
        long, "workyears_overtime_holiday", range(FIRST_YEAR, FIRST_YEAR + 1)
    )
    appendix = _values(
        long,
        "fte_direct_actual",
        range(_FTE_APPENDIX_FIRST_YEAR, CBJ_FIRST_YEAR),
    )
    o11 = _values(stage4, "fte_actual", range(CBJ_FIRST_YEAR, LAST_FIT_YEAR + 1))
    rows = [
        (year, direct[year] - overtime[year], "derived")
        for year in direct
        if year in overtime
    ]
    rows += [(year, value, "Appendix") for year, value in appendix.items()]
    rows += [(year, value, "O11") for year, value in o11.items()]
    return pl.DataFrame(
        rows,
        schema={"fiscal_year": pl.Int32, "fte": pl.Int64, "source": pl.String},
        orient="row",
    )


def omb_overlap(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame:
    """OMB's general fund against Stage 4's, FY2009 to FY2015; `difference` is OMB less O11."""
    years = range(CBJ_FIRST_YEAR, OMB_LAST_YEAR + 1)
    omb = _values(long, "budget_authority_general_funds_omb", years)
    o11 = _values(stage4, "budget_authority_general_funds", years)
    return pl.DataFrame(
        [
            (year, omb[year], o11[year], omb[year] - o11[year], year in OMB_EXPLAINED)
            for year in years
            if year in omb and year in o11
        ],
        schema={
            "fiscal_year": pl.Int32,
            "omb": pl.Int64,
            "o11": pl.Int64,
            "difference": pl.Int64,
            "explained": pl.Boolean,
        },
        orient="row",
    )


def omb_stops(overlap: pl.DataFrame) -> list[str]:
    """One message for each unexplained year whose OMB difference passes the tolerance."""
    return [
        f"FY{row['fiscal_year']}: OMB general fund differs from O11's by "
        f"{row['difference']:,} thousand dollars (limit {OMB_TOLERANCE})"
        for row in overlap.iter_rows(named=True)
        if not row["explained"] and abs(row["difference"]) > OMB_TOLERANCE
    ]


def fte_overlap(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame:
    """The Appendix's direct FTE against Stage 4's, FY2009 to FY2016; `difference` is Appendix less O11."""
    years = range(CBJ_FIRST_YEAR, _FTE_LAST_APPENDIX_OVERLAP_YEAR + 1)
    appendix = _values(long, "fte_direct_actual", years)
    o11 = _values(stage4, "fte_actual", years)
    return pl.DataFrame(
        [
            (year, appendix[year], o11[year], appendix[year] - o11[year])
            for year in years
            if year in appendix and year in o11
        ],
        schema={
            "fiscal_year": pl.Int32,
            "appendix": pl.Int64,
            "o11": pl.Int64,
            "difference": pl.Int64,
        },
        orient="row",
    )


def fte_stops(overlap: pl.DataFrame) -> list[str]:
    """One message for each year whose FTE difference passes the tolerance."""
    return [
        f"FY{row['fiscal_year']}: Appendix FTE differs from O11's by "
        f"{row['difference']:,} (limit {OVERLAP_TOLERANCE})"
        for row in overlap.iter_rows(named=True)
        if abs(row["difference"]) > OVERLAP_TOLERANCE
    ]
