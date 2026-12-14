"""Readers of the O12 long-history funding and staffing sources.

O12 extends O11's funding and staffing question back to fiscal 1979
(`specs/ces-revision-drivers-stage-11.md`). This module holds the catalog roles of its
sources and the reader of its productivity series.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import polars as pl

from ces_revisions.annual import raw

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
