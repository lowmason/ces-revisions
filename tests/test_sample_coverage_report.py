"""Tests for the O14 report command and its seven generated tables."""

from functools import cache

import polars as pl
import sample_coverage as report_script
import vintage_data
from annual_data import artifact
from archive_inventory import generated_block, replace_generated

from ces_revisions import sample_coverage as sc

BLOCKS = report_script.BLOCKS


def _findings(tmp_path) -> str:
    text = "Intro text.\n\n" + "".join(
        f"<!-- BEGIN GENERATED {name} -->\nold\n<!-- END GENERATED {name} -->\n\nBetween {name}.\n\n"
        for name in BLOCKS
    )
    (tmp_path / "findings.md").write_text(text, encoding="utf-8")
    return text


def _built(tmp_path, monkeypatch, changes: pl.DataFrame | None = None) -> None:
    vintage, annual = tmp_path / "vintage", tmp_path / "annual"
    vintage.mkdir()
    annual.mkdir()
    (vintage_data.stage_changes() if changes is None else changes).write_parquet(
        vintage / "stage_changes.parquet"
    )
    vintage_data.long_panel().write_parquet(vintage / "panel.parquet")
    vintage_data.collection_days().write_parquet(vintage / "collection_days.parquet")
    artifact("sample_panel").write_parquet(annual / "sample_panel.parquet")
    monkeypatch.setattr(report_script, "VINTAGE_PANEL_DIR", vintage)
    monkeypatch.setattr(report_script, "ANNUAL_PANEL_DIR", annual)
    monkeypatch.setattr(report_script, "FINDINGS", tmp_path / "findings.md")


@cache
def _frames() -> tuple[pl.DataFrame, pl.DataFrame]:
    sample = sc.revision_sample(
        vintage_data.stage_changes(),
        vintage_data.long_panel(),
        vintage_data.collection_days(),
    )
    return sample, sc.covariates(artifact("sample_panel"))


@cache
def _expected() -> dict[str, str]:
    sample, covariates = _frames()
    fits = sc.association_fits(sample, covariates)
    return {
        "o14-by-sector-year": report_script.render_by_sector_year(
            sc.sector_year_table(sample, covariates)
        ),
        "o14-within-fits": report_script.render_within_fits(fits),
        "o14-ruled-out": report_script.render_ruled_out(sc.ruled_out(fits)),
        "o14-across-fits": report_script.render_across_fits(fits),
        "o14-leave-one-out": report_script.render_leave_one_out(
            sc.leave_one_out(sample, covariates)
        ),
        "o14-benchmark-months": report_script.render_benchmark_months(
            sc.benchmark_month_refits(sample, covariates)
        ),
        "o14-apart": report_script.render_apart(sc.apart_table(sample, covariates)),
    }


def _rows(block: str) -> list[list[str]]:
    return [
        [cell.strip() for cell in line.strip("|").split("|")]
        for line in block.splitlines()
        if line.startswith("|") and not line.startswith("|---")
    ]


def _data_rows(block: str) -> list[dict[str, str]]:
    header, *rows = _rows(block)
    return [dict(zip(header, row, strict=True)) for row in rows]


def test_blocks_are_named_in_the_specs_order():
    assert BLOCKS == (
        "o14-by-sector-year",
        "o14-within-fits",
        "o14-ruled-out",
        "o14-across-fits",
        "o14-leave-one-out",
        "o14-benchmark-months",
        "o14-apart",
    )


def test_report_refuses_without_the_vintage_build(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    _built(tmp_path, monkeypatch)
    (tmp_path / "vintage" / "collection_days.parquet").unlink()
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert "scripts/vintage_sources.py build" in err
    assert "collection_days.parquet" in err
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_report_refuses_without_the_annual_build(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    _built(tmp_path, monkeypatch)
    (tmp_path / "annual" / "sample_panel.parquet").unlink()
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert "scripts/annual_sources.py build" in err
    assert "sample_panel.parquet" in err
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_report_names_both_builds_when_both_are_missing(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    monkeypatch.setattr(report_script, "VINTAGE_PANEL_DIR", tmp_path / "none")
    monkeypatch.setattr(report_script, "ANNUAL_PANEL_DIR", tmp_path / "also-none")
    monkeypatch.setattr(report_script, "FINDINGS", tmp_path / "findings.md")
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert "scripts/vintage_sources.py build" in err
    assert "scripts/annual_sources.py build" in err
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_a_failed_check_writes_nothing(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    changes = vintage_data.stage_changes()
    one = changes.filter(
        pl.col("source") == "cesvinall",
        pl.col("status") == "observed",
        pl.col("sector") == "10",
        pl.col("release_stage") == "F",
        pl.col("reference_month") == pl.date(2015, 6, 1),
    ).head(1)
    assert one.height == 1
    _built(tmp_path, monkeypatch, pl.concat([changes, one]))
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert "keys:" in err
    assert "2015-06" in err
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_report_fills_every_generated_block(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    _built(tmp_path, monkeypatch)
    assert report_script.main(["report"]) == 0
    document = (tmp_path / "findings.md").read_text(encoding="utf-8")
    expected = _expected()
    for name in BLOCKS:
        assert generated_block(document, name) == f"\n{expected[name]}\n\n"
        document = replace_generated(document, name, generated_block(before, name))
    assert document == before
    out = capsys.readouterr().out
    assert out.startswith("report: ")
    for line in (
        "coverage n 2563 and 2552, G 21",
        "level RSE n 830, G 7",
        "change RSE n 748 and 737, G 7",
    ):
        assert line in out


def test_report_tables_hold_the_known_counts():
    blocks = _expected()
    by_year = _data_rows(blocks["o14-by-sector-year"])
    assert len(by_year) == 276
    in_2012 = [row for row in by_year if row["Benchmark year"] == "2012"]
    assert len(in_2012) == 12
    assert all("no table" in row["Marks"] for row in in_2012)
    assert not any(
        "no table" in row["Marks"] for row in by_year if row["Benchmark year"] != "2012"
    )
    within = _data_rows(blocks["o14-within-fits"])
    assert len(within) == 24

    def sizes(covariate: str, transition: str) -> set[tuple[str, str]]:
        return {
            (row["n"], row["G"])
            for row in within
            if row["Covariate"].startswith(covariate)
            and row["Transition"] == transition
        }

    assert sizes("Coverage", "F→S") == {("2563", "21")}
    assert sizes("Coverage", "F→T") == {("2552", "21")}
    assert sizes("Level RSE", "F→S") == {("830", "7")}
    assert sizes("Change RSE", "F→S") == {("748", "7")}
    assert sizes("Change RSE", "F→T") == {("737", "7")}
    assert "secondary" in blocks["o14-across-fits"].splitlines()[0]
    assert len(_data_rows(blocks["o14-across-fits"])) == 24
    assert len(_data_rows(blocks["o14-apart"])) == 24


def test_labels_and_formats_of_the_fit_tables():
    blocks = _expected()
    within = _data_rows(blocks["o14-within-fits"])
    for row in within:
        assert ("few clusters" in row["Covariate"]) == ("RSE" in row["Covariate"])
    header = _rows(blocks["o14-within-fits"])[0]
    assert any("optimistic" in cell for cell in header)
    assert all(len(row["Contrast"].split(".")[-1]) == 3 for row in within)
    across = _rows(blocks["o14-across-fits"])[0]
    assert any("optimistic" in cell for cell in across)
    ruled = _data_rows(blocks["o14-ruled-out"])
    assert len(ruled) == 12
    assert all(row["Lowest bound"].split(".")[-1].isdigit() for row in ruled)


def test_missing_values_print_as_no_value():
    by_year = _data_rows(_expected()["o14-by-sector-year"])
    row = next(
        r for r in by_year if r["Benchmark year"] == "2012" and r["Sector"][:2] == "10"
    )
    assert row["Coverage (%)"] == report_script.NO_VALUE
    assert row["NSA F→S"] != report_script.NO_VALUE
    assert report_script.NO_VALUE == "–"
    no_rse = next(r for r in by_year if "no RSE" in r["Marks"])
    assert no_rse["RSE (%)"] == report_script.NO_VALUE
    assert no_rse["RSE regime"] == report_script.NO_VALUE
    unmarked = [r for r in by_year if r["Marks"] == report_script.NO_VALUE]
    assert unmarked


def test_decimals_follow_the_published_precision():
    by_year = _data_rows(_expected()["o14-by-sector-year"])
    with_rse = [r for r in by_year if r["RSE (%)"] != report_script.NO_VALUE]
    assert with_rse
    assert all(len(r["RSE (%)"].split(".")[-1]) == 1 for r in with_rse)
    revised = [r for r in by_year if r["NSA F→S"] != report_script.NO_VALUE]
    assert all(len(r["NSA F→S"].split(".")[-1]) == 3 for r in revised)
    covered = [r for r in by_year if r["Coverage (%)"] != report_script.NO_VALUE]
    assert all("." not in r["Coverage (%)"] for r in covered)
