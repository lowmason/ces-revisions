"""Tests for the O13 report command and its seven generated tables."""

from functools import cache

import birth_death_benchmark as report_script
import polars as pl
import pytest
from annual_data import artifact
from archive_inventory import generated_block, replace_generated

from ces_revisions import birth_death_benchmark as bdb

BLOCKS = report_script.BLOCKS


def _findings(tmp_path) -> str:
    text = "Intro text.\n\n" + "".join(
        f"<!-- BEGIN GENERATED {name} -->\nold\n<!-- END GENERATED {name} -->\n\nBetween {name}.\n\n"
        for name in BLOCKS
    )
    (tmp_path / "findings.md").write_text(text, encoding="utf-8")
    return text


def _built_panel(tmp_path, monkeypatch, benchmarks: pl.DataFrame | None = None) -> None:
    panel = tmp_path / "panel"
    panel.mkdir()
    artifact("birth_death").write_parquet(panel / "birth_death.parquet")
    (artifact("benchmarks") if benchmarks is None else benchmarks).write_parquet(
        panel / "benchmarks.parquet"
    )
    monkeypatch.setattr(report_script, "PANEL_DIR", panel)
    monkeypatch.setattr(report_script, "FINDINGS", tmp_path / "findings.md")


@cache
def _expected() -> dict[str, str]:
    birth_death, benchmarks = artifact("birth_death"), artifact("benchmarks")
    in_force = bdb.forecasts_in_force(birth_death)
    total = bdb.total_private_sample(birth_death, benchmarks, in_force)
    proxy = bdb.proxy_sample(in_force, benchmarks)
    sums = bdb.forecast_sums(in_force)
    return {
        "o13-total-private-by-year": report_script.render_total_private_by_year(total),
        "o13-total-private-fit": report_script.render_total_private_fit(total),
        "o13-total-private-leave-one-out": (
            report_script.render_total_private_leave_one_out(total)
        ),
        "o13-proxy-by-year": report_script.render_proxy_by_year(proxy),
        "o13-proxy-fits": report_script.render_proxy_fits(proxy),
        "o13-method-changes": report_script.render_method_changes(),
        "o13-reconciliation": report_script.render_reconciliation(
            bdb.forecast_reconciliation(sums, birth_death),
            bdb.anchor_differences(benchmarks),
        ),
    }


def _rows(block: str) -> list[list[str]]:
    return [
        [cell.strip() for cell in line.strip("|").split("|")]
        for line in block.splitlines()
        if line.startswith("|") and not line.startswith("|---")
    ]


def _row(block: str, first: str, nth: int = 0) -> list[str]:
    return [row for row in _rows(block) if row[0] == first][nth]


def test_report_refuses_without_a_built_panel(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(report_script, "PANEL_DIR", tmp_path)
    assert report_script.main(["report"]) == 1
    assert "scripts/annual_sources.py build" in capsys.readouterr().err


def test_a_failed_check_writes_nothing(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    changed = (
        pl.when(
            (pl.col("benchmark_year") == 2015)
            & (pl.col("benchmark_status") == "final")
            & (pl.col("row_kind") == "sector_contribution")
            & (pl.col("sector") == "30")
        )
        .then(pl.col("revision_thousands") + 1)
        .otherwise(pl.col("revision_thousands"))
        .alias("revision_thousands")
    )
    _built_panel(tmp_path, monkeypatch, artifact("benchmarks").with_columns(changed))
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert "contribution:" in err
    assert "2015" in err
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_report_fills_every_generated_block(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    _built_panel(tmp_path, monkeypatch)
    assert report_script.main(["report"]) == 0
    document = (tmp_path / "findings.md").read_text(encoding="utf-8")
    expected = _expected()
    for name in BLOCKS:
        assert generated_block(document, name) == f"\n{expected[name]}\n\n"
        document = replace_generated(document, name, generated_block(before, name))
    assert document == before
    out = capsys.readouterr().out
    assert out.startswith("report: ")
    assert "total private n 17" in out
    assert "proxy n 220" in out


def test_report_tables_hold_the_known_figures():
    blocks = _expected()
    by_year = blocks["o13-total-private-by-year"]
    header = _rows(by_year)[0]
    row_2011 = _row(by_year, "2011")
    assert row_2011[header.index("Error")] == "10"
    assert "straddles" in row_2011[header.index("Change marks")]
    row_2026 = _row(by_year, "2026")
    assert row_2026[header.index("Forecast")] == "899"
    revision = row_2026[header.index("Private revision")]
    assert "−79" in revision
    assert "total nonfarm, preliminary" in revision

    reconciliation = blocks["o13-reconciliation"]
    assert _row(reconciliation, "2009")[1:3] == ["717", "711"]
    assert _row(reconciliation, "2010")[1:3] == ["336", "331"]
    assert _row(reconciliation, "2019", 1)[1:3] == ["−505", "−489"]
    assert _row(reconciliation, "2025", 1)[1:3] == ["−862", "−861"]

    assert "| 17 |" in blocks["o13-total-private-fit"]
    leave_out = _rows(blocks["o13-total-private-leave-one-out"])
    assert [row[1] for row in leave_out[1:5]] == ["14", "8", "13", "16"]
    assert "Without 2011" in blocks["o13-total-private-leave-one-out"]
    assert "(17 refits)" in blocks["o13-total-private-leave-one-out"]

    fits = blocks["o13-proxy-fits"]
    assert "Primary" in fits
    assert "Secondary" in fits
    assert "| 220 |" in fits
    for label in ("Primary", "Secondary"):
        group = [row for row in _rows(fits) if row[0].startswith(label)]
        header = _rows(fits)[0]
        clusters = [row[header.index("G")] for row in group]
        assert [clusters.count(g) for g in ("14", "13", "18", "21")] == [1, 1, 1, 4]
        assert sum("22 refits" in row[1] for row in group) == 3


def test_no_proxy_header_says_error():
    blocks = _expected()
    for name in ("o13-proxy-by-year", "o13-proxy-fits"):
        lines = blocks[name].splitlines()
        headers = [
            line for i, line in enumerate(lines[:-1]) if lines[i + 1].startswith("|---")
        ]
        assert headers
        assert not any("error" in line.lower() for line in headers)
    assert not [name for name in BLOCKS if "proxy" in name and "error" in name]


def _expected_frames():
    birth_death, benchmarks = artifact("birth_death"), artifact("benchmarks")
    in_force = bdb.forecasts_in_force(birth_death)
    total = bdb.total_private_sample(birth_death, benchmarks, in_force)
    return total, bdb.proxy_sample(in_force, benchmarks)


def test_total_private_fit_table_holds_the_fitted_slope_and_both_p_values():
    total, _ = _expected_frames()
    fit = bdb.fit_total_private(total)
    block = _expected()["o13-total-private-fit"]
    header = _rows(block)[0]
    row = _row(block, "Revision on error")
    assert row[header.index("Slope")] == report_script._two(fit.slope)
    assert row[header.index("p (slope = 0)")] == report_script._p(fit.p_zero)
    assert row[header.index("p (slope = 1)")] == report_script._p(fit.p_one)
    assert fit.p_zero != fit.p_one


def test_proxy_fit_table_gives_each_fit_its_own_form():
    _, proxy = _expected_frames()
    primary = bdb.fit_proxy(proxy, year_effects=True)
    secondary = bdb.fit_proxy(proxy, year_effects=False)
    assert report_script._two(primary.slope) != report_script._two(secondary.slope)
    block = _expected()["o13-proxy-fits"]
    header = _rows(block)[0]
    full = [row for row in _rows(block) if row[1] == "Full fit"]
    assert [row[header.index("Slope per 100 thousand")] for row in full] == [
        report_script._two(primary.slope),
        report_script._two(secondary.slope),
    ]


@pytest.mark.parametrize("present", report_script.INPUTS)
def test_report_refuses_when_one_input_is_missing(
    present, tmp_path, monkeypatch, capsys
):
    panel = tmp_path / "panel"
    panel.mkdir()
    artifact(present.removesuffix(".parquet")).write_parquet(panel / present)
    monkeypatch.setattr(report_script, "PANEL_DIR", panel)
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert "scripts/annual_sources.py build" in err
    other = next(name for name in report_script.INPUTS if name != present)
    assert other in err
