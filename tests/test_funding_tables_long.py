"""Tests for the O12 readers of `ces_revisions.annual.funding_tables_long`."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import polars as pl
import pytest

from ces_revisions.annual import funding_tables_long


def _write(raw_dir: Path, name: str, lines: list[str]) -> None:
    folder = raw_dir / "alfred"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text("\n".join(lines) + "\n")


def test_read_ophnfb_reads_one_vintage(tmp_path: Path):
    _write(
        tmp_path,
        "ophnfb-2026-12-14.csv",
        [
            "observation_date,OPHNFB_20261214",
            "1947-04-01,50.25",
            "1947-01-01,50",
        ],
    )
    _write(tmp_path, "gdpdef-2026-11-25.csv", ["observation_date,G", "1947-01-01,1"])
    vintage, frame = funding_tables_long.read_ophnfb(tmp_path)
    assert vintage == date(2026, 12, 14)
    assert frame.columns == ["quarter_start", "ophnfb"]
    assert frame.schema == {"quarter_start": pl.Date, "ophnfb": pl.Float64}
    assert frame["quarter_start"].to_list() == [date(1947, 1, 1), date(1947, 4, 1)]
    assert frame["ophnfb"].to_list() == [50.0, 50.25]


def test_read_ophnfb_needs_exactly_one_vintage(tmp_path: Path):
    with pytest.raises(ValueError):
        funding_tables_long.read_ophnfb(tmp_path)
    for day in ("2026-12-14", "2026-12-15"):
        _write(
            tmp_path,
            f"ophnfb-{day}.csv",
            ["observation_date,OPHNFB_x", "1947-01-01,50"],
        )
    with pytest.raises(ValueError):
        funding_tables_long.read_ophnfb(tmp_path)


def test_history_source_roles_are_the_six_new_roles():
    assert funding_tables_long.HISTORY_SOURCE_ROLES == {
        "budget_database",
        "statute",
        "budget_appendix",
        "bureau_history",
        "budget_justification_history",
        "productivity_index",
    }
