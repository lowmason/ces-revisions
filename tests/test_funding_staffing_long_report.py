"""Tests for the O12 report command, `scripts/funding_staffing_long.py`."""

from __future__ import annotations

from datetime import date
from functools import cache

import funding_staffing_long as report_script
import polars as pl
import pytest
import vintage_data
from archive_inventory import generated_block, replace_generated

from ces_revisions import funding_staffing_long as fsl
from ces_revisions.annual.funding_tables import read_funding_table, read_gdpdef
from ces_revisions.annual.funding_tables_long import read_long_table, read_ophnfb
from ces_revisions.collection_window import absolute_revisions

SKELETON = report_script.FINDINGS
BLOCKS = (
    "o12-by-year",
    "o12-sources",
    "o12-fte-overlap",
    "o12-breaks",
    "o12-fits",
    "o12-bridge",
    "o12-leave-one-out",
    "o12-pandemic",
    "o12-lapse",
)


def _skeleton() -> str:
    """The live findings file with every block emptied and its prose replaced.

    The headings and the markers keep the real file's order. Each `##` section but Results
    holds `TODO`, and a fixed line follows each block, so the prose never drifts with the
    hand-written findings.
    """
    out: list[str] = []
    for line in SKELETON.read_text(encoding="utf-8").splitlines():
        if line.startswith(("## ", "### ")):
            out += [line, ""]
            if line.startswith("## ") and line != "## Results":
                out += ["TODO", ""]
        elif line.startswith("<!-- BEGIN GENERATED "):
            out.append(line)
        elif line.startswith("<!-- END GENERATED "):
            name = line.split()[3]
            out += [line, "", f"Prose after {name}.", ""]
    return "# Findings\n\n" + "\n".join(out) + "\n"


def _findings(tmp_path) -> str:
    """A fixed skeleton in a file that the report may rewrite."""
    text = _skeleton()
    (tmp_path / "findings.md").write_text(text, encoding="utf-8")
    return text


def _blanked(document: str) -> str:
    for name in BLOCKS:
        document = replace_generated(document, name, "")
    return document


@pytest.fixture(scope="session")
def built_panel(tmp_path_factory):
    """The Stage 3 artifacts that the report reads, written once per session."""
    panel = tmp_path_factory.mktemp("panel")
    vintage_data.long_panel().write_parquet(panel / "panel.parquet")
    vintage_data.collection_days().write_parquet(panel / "collection_days.parquet")
    return panel


def _patch(monkeypatch, tmp_path, panel) -> None:
    monkeypatch.setattr(report_script, "PANEL_DIR", panel)
    monkeypatch.setattr(report_script, "FINDINGS", tmp_path / "findings.md")


@cache
def _real_frames():
    panel, days = vintage_data.long_panel(), vintage_data.collection_days()
    levels = fsl.latest_levels(panel)
    sample = fsl.revision_sample(absolute_revisions(panel, days), days, levels)
    stage4 = read_funding_table()
    covs = fsl.covariates(
        read_long_table(),
        stage4,
        read_gdpdef()[1],
        read_ophnfb()[1],
    )
    return sample, covs, levels, stage4


def test_main_fits_have_46_years():
    sample, covs, _, _ = _real_frames()
    table = fsl.fits(sample, covs)
    assert table.height == 32
    assert set(table["clusters"]) == {46}
    sizes = {
        (row["seasonal_status"], row["transition"]): row["n"]
        for row in table.iter_rows(named=True)
    }
    assert sizes == {
        ("NSA", "F_S"): 534,
        ("NSA", "F_T"): 533,
        ("SA", "F_S"): 534,
        ("SA", "F_T"): 533,
    }


def test_report_fills_every_block(tmp_path, monkeypatch, built_panel, capsys):
    skeleton = _findings(tmp_path)
    _patch(monkeypatch, tmp_path, built_panel)
    assert report_script.main(["report"]) == 0
    document = (tmp_path / "findings.md").read_text(encoding="utf-8")
    sample, covs, levels, _ = _real_frames()
    for name in BLOCKS:
        lines = generated_block(document, name).strip().splitlines()
        assert len(lines) >= 3, name
        assert all(line.startswith("|") for line in lines), name
        assert len({line.count("|") for line in lines}) == 1, name
    assert generated_block(document, "o12-fits") == (
        f"\n{report_script.render_fits(fsl.with_thousands(fsl.fits(sample, covs), levels))}\n\n"
    )
    assert generated_block(document, "o12-by-year") == (
        f"\n{report_script.render_by_year(fsl.fiscal_year_table(sample, covs))}\n\n"
    )
    assert "\nTODO\n" in document
    assert _blanked(document) == _blanked(skeleton)
    out = capsys.readouterr().out
    dropped = fsl.dropped_without_level(
        absolute_revisions(vintage_data.long_panel(), vintage_data.collection_days()),
        levels,
    )
    assert out.startswith(
        f"report: {sample.height} revisions, {dropped} dropped without a level, "
    )
    assert out.rstrip().endswith(" s")


def test_report_has_the_expected_table_sizes(
    tmp_path, monkeypatch, built_panel, capsys
):
    _findings(tmp_path)
    _patch(monkeypatch, tmp_path, built_panel)
    assert report_script.main(["report"]) == 0
    document = (tmp_path / "findings.md").read_text(encoding="utf-8")
    rows = {
        name: len(generated_block(document, name).strip().splitlines()) - 2
        for name in BLOCKS
    }
    assert rows["o12-by-year"] == 48
    assert rows["o12-fte-overlap"] == 8
    assert rows["o12-breaks"] == 12
    assert rows["o12-fits"] == 32
    assert rows["o12-bridge"] == 16
    assert rows["o12-leave-one-out"] == 32


def test_report_gives_pandemic_and_lapse_months_in_percent(
    tmp_path, monkeypatch, built_panel
):
    _findings(tmp_path)
    _patch(monkeypatch, tmp_path, built_panel)
    assert report_script.main(["report"]) == 0
    document = (tmp_path / "findings.md").read_text(encoding="utf-8")
    sample, _, _, _ = _real_frames()

    def mean(**filters) -> str:
        rows = sample.filter(
            pl.col("seasonal_status") == "NSA", pl.col("transition") == "F_S"
        ).filter(**filters)
        return f"{rows['revision_percent'].mean():.3f}"

    pandemic = generated_block(document, "o12-pandemic")
    row = next(x for x in pandemic.splitlines() if x.startswith("| 2020 |"))
    assert row.split("|")[3].strip() == mean(sample="pandemic", fiscal_year=2020)
    lapse = generated_block(document, "o12-lapse")
    row = next(x for x in lapse.splitlines() if x.startswith("| 2013-09 |"))
    assert row.split("|")[4].strip() == mean(reference_month=date(2013, 9, 1))


def test_bridge_fits_run_over_fy2009_to_fy2025(tmp_path, monkeypatch, built_panel):
    _findings(tmp_path)
    _patch(monkeypatch, tmp_path, built_panel)
    assert report_script.main(["report"]) == 0
    document = (tmp_path / "findings.md").read_text(encoding="utf-8")
    rows = generated_block(document, "o12-bridge").strip().splitlines()[2:]
    cells = [[c.strip() for c in row.strip("|").split("|")] for row in rows]
    assert {(c[4], c[5]) for c in cells} == {("179", "16")}
    assert {c[2] for c in cells} == {"Real budget", "Raw FTE"}


def test_report_refuses_without_the_builds(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    _patch(monkeypatch, tmp_path, tmp_path)
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert err.startswith("missing panel.parquet, collection_days.parquet in ")
    assert "scripts/vintage_sources.py build" in err
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_report_refuses_with_one_build_missing(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    (tmp_path / "panel.parquet").write_bytes(b"")
    _patch(monkeypatch, tmp_path, tmp_path)
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert "collection_days.parquet" in err
    assert "missing panel.parquet" not in err
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_report_refuses_with_the_panel_missing(tmp_path, monkeypatch, capsys):
    before = _findings(tmp_path)
    (tmp_path / "collection_days.parquet").write_bytes(b"")
    _patch(monkeypatch, tmp_path, tmp_path)
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert err.startswith("missing panel.parquet in ")
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_report_refuses_on_an_fte_stop(tmp_path, monkeypatch, built_panel, capsys):
    before = _findings(tmp_path)
    _patch(monkeypatch, tmp_path, built_panel)
    monkeypatch.setattr(report_script, "fte_stops", lambda overlap: ["FTE stop one"])
    assert report_script.main(["report"]) == 1
    assert "FTE stop one" in capsys.readouterr().err
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_report_refuses_on_an_omb_stop(tmp_path, monkeypatch, built_panel, capsys):
    before = _findings(tmp_path)
    _patch(monkeypatch, tmp_path, built_panel)
    monkeypatch.setattr(report_script, "omb_stops", lambda overlap: ["OMB stop one"])
    assert report_script.main(["report"]) == 1
    assert "OMB stop one" in capsys.readouterr().err
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_report_lists_every_stop_message(tmp_path, monkeypatch, built_panel, capsys):
    before = _findings(tmp_path)
    _patch(monkeypatch, tmp_path, built_panel)
    monkeypatch.setattr(report_script, "omb_stops", lambda overlap: ["OMB a", "OMB b"])
    monkeypatch.setattr(report_script, "fte_stops", lambda overlap: ["FTE a"])
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert all(message in err for message in ("OMB a", "OMB b", "FTE a"))
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


def test_report_refuses_on_a_null_adjusted_fte_and_names_the_year(
    tmp_path, monkeypatch, built_panel, capsys
):
    before = _findings(tmp_path)
    _patch(monkeypatch, tmp_path, built_panel)
    real = fsl.covariates

    def with_a_gap(*args):
        covs = real(*args)
        return covs.with_columns(
            pl.when(pl.col("fiscal_year") == 2000)
            .then(None)
            .otherwise(pl.col("log_fte_adjusted"))
            .alias("log_fte_adjusted")
        )

    monkeypatch.setattr(report_script, "covariates", with_a_gap)
    assert report_script.main(["report"]) == 1
    err = capsys.readouterr().err
    assert "FY2000" in err
    assert "log_fte_adjusted" in err
    assert (tmp_path / "findings.md").read_text(encoding="utf-8") == before


# Hermetic tests of the renderers.


def _by_year_frame(rows: list[dict]) -> pl.DataFrame:
    schema = {
        "fiscal_year": pl.Int32,
        "n_f_s": pl.Int64,
        "n_f_t": pl.Int64,
        "NSA_F_S": pl.Float64,
        "NSA_F_T": pl.Float64,
        "SA_F_S": pl.Float64,
        "SA_F_T": pl.Float64,
        "budget_k": pl.Int64,
        "real_budget": pl.Float64,
        "general_fund": pl.Int64,
        "real_general_fund": pl.Float64,
        "fte": pl.Int64,
        "fte_source": pl.String,
        "productivity": pl.Float64,
        "fte_adjusted": pl.Float64,
        "fte_reimbursable": pl.Int64,
    }
    return pl.DataFrame(rows, schema=schema)


def _year(year: int, **override) -> dict:
    row = {
        "fiscal_year": year,
        "n_f_s": 12,
        "n_f_t": 11,
        "NSA_F_S": 0.1234,
        "NSA_F_T": 0.2,
        "SA_F_S": 0.05,
        "SA_F_T": 0.3333,
        "budget_k": 1_234_567,
        "real_budget": 2_345_678.4,
        "general_fund": 1_000_000,
        "real_general_fund": 1_500_000.6,
        "fte": 2_210,
        "fte_source": "O11",
        "productivity": 87.66,
        "fte_adjusted": 1_999.6,
        "fte_reimbursable": 14,
    }
    return row | override


def _cells(block: str, year: int) -> list[str]:
    line = next(x for x in block.splitlines() if x.startswith(f"| {year} |"))
    return [cell.strip() for cell in line.strip("|").split("|")]


def test_by_year_formats_each_cell():
    block = report_script.render_by_year(_by_year_frame([_year(2012)]))
    assert _cells(block, 2012) == [
        "2012",
        "12",
        "11",
        "0.123",
        "0.200",
        "0.050",
        "0.333",
        "1,234,567",
        "2,345,678",
        "1,000,000",
        "1,500,001",
        "2,210",
        "O11",
        "87.7",
        "2,000",
        "14",
    ]


def test_by_year_marks_the_appendix_gap_years_and_only_those():
    years = [1998, 1999, 2008, 2009]
    rows = [_year(y, fte_source="Appendix" if y < 2009 else "O11") for y in years]
    block = report_script.render_by_year(_by_year_frame(rows))
    marked = {y: _cells(block, y)[11] for y in years}
    assert marked == {
        1998: "2,210",
        1999: "2,210 (Appendix)",
        2008: "2,210 (Appendix)",
        2009: "2,210",
    }


def test_by_year_marks_each_missing_value_with_a_dash():
    gap = _year(
        2026,
        NSA_F_S=None,
        real_budget=None,
        general_fund=None,
        real_general_fund=None,
        fte=None,
        fte_source=None,
        productivity=None,
        fte_adjusted=None,
        fte_reimbursable=None,
    )
    cells = _cells(report_script.render_by_year(_by_year_frame([gap])), 2026)
    assert cells[3] == "–"
    assert cells[8:] == ["–"] * 8
    assert cells[7] == "1,234,567"


def test_by_year_shows_a_zero_as_zero_not_as_missing():
    row = _year(2012, fte_reimbursable=0, general_fund=0)
    cells = _cells(report_script.render_by_year(_by_year_frame([row])), 2012)
    assert cells[9] == "0"
    assert cells[15] == "0"


def test_by_year_sorts_by_fiscal_year():
    block = report_script.render_by_year(
        _by_year_frame([_year(2001), _year(1999), _year(2000)])
    )
    years = [line.split("|")[1].strip() for line in block.splitlines()[2:]]
    assert years == ["1999", "2000", "2001"]


def test_by_year_header_escapes_dollar_signs():
    header = report_script.render_by_year(_by_year_frame([_year(2012)])).splitlines()[0]
    assert "\\$000" in header
    assert "$000" not in header.replace("\\$000", "")


def test_table_refuses_mismatched_alignment():
    with pytest.raises(ValueError, match="alignments"):
        report_script._table(["a", "b"], [["1", "2"]], "l")


def test_sources_lists_each_keyed_value_sorted():
    long = pl.DataFrame(
        {
            "fiscal_year": [2001, 1980, 1980],
            "series": ["b_series", "z_series", "a_series"],
            "value": [1_234_567, 5, 7],
            "unit": ["thousands of dollars", "FTE", "FTE"],
            "source_file": ["dol/x.pdf", "dol/y.pdf", "dol/z.pdf"],
            "source_locator": ["p. 3", "p. 4", "p. 5"],
        }
    )
    lines = report_script.render_sources(long).splitlines()
    assert [line.split("|")[1].strip() for line in lines[2:]] == [
        "1980",
        "1980",
        "2001",
    ]
    assert lines[2] == "| 1980 | `a_series` | 7 | FTE | `dol/z.pdf` | p. 5 |"
    assert lines[4] == (
        "| 2001 | `b_series` | 1,234,567 | thousands of dollars | `dol/x.pdf` | p. 3 |"
    )


def test_fte_overlap_shows_both_sources_and_the_difference():
    overlap = pl.DataFrame(
        {
            "fiscal_year": [2010, 2009],
            "appendix": [2_200, 2_224],
            "o11": [2_210, 2_210],
            "difference": [-10, 14],
        }
    )
    lines = report_script.render_fte_overlap(overlap).splitlines()
    assert lines[2] == "| 2009 | 2,224 | 2,210 | 14 |"
    assert lines[3] == "| 2010 | 2,200 | 2,210 | -10 |"


def test_breaks_table_gives_each_row_and_a_dash_for_no_detail():
    breaks = fsl.breaks_table(
        pl.DataFrame(
            [
                (year, series, 100 + year, "FTE", "d", date(year, 9, 30), "x", "x")
                for year in (1992, 1993)
                for series in ("fte_direct_actual", "fte_reimbursable_actual")
            ],
            schema=["fiscal_year", "series", "value", "unit", "concept"]
            + ["reference_date", "source_file", "source_locator"],
            orient="row",
        )
    )
    lines = report_script.render_breaks(breaks).splitlines()
    assert len(lines) == 2 + len(fsl.DEFINITION_BREAKS)
    assert lines[2].startswith("| FY1984 | `budget_k` |")
    assert lines[2].endswith("| kept, no break term | – |")
    osha = next(line for line in lines if line.startswith("| FY1993 |"))
    assert "actual FTE, direct and reimbursable: FY1992 2,092 and 2,092" in osha


def _fit_row(**override) -> dict:
    row = {
        "seasonal_status": "NSA",
        "transition": "F_S",
        "covariate": "budget",
        "form": "no_trend",
        "n": 534,
        "clusters": 46,
        "coefficient": 0.5,
        "se": 0.01234,
        "contrast": -0.01234,
        "contrast_se": 0.001,
        "contrast_low": -0.0341,
        "contrast_high": 0.0099,
        "contrast_thousands": -19.54,
        "contrast_low_thousands": -54.04,
        "contrast_high_thousands": 15.66,
    }
    return row | override


def test_fits_render_one_row_per_fit_with_each_figure():
    fits = pl.DataFrame(
        [
            _fit_row(),
            _fit_row(
                covariate="fte_adjusted",
                form="trend",
                transition="F_T",
                seasonal_status="SA",
                n=533,
            ),
        ]
    )
    lines = report_script.render_fits(fits).splitlines()
    assert lines[2] == (
        "| NSA | F→S | Real budget | No trend | 534 | 46 | -0.012 | 0.001 "
        "| -0.034 to 0.010 | -19.5 | -54.0 to 15.7 |"
    )
    assert lines[3] == (
        "| SA | F→T | Adjusted FTE | Trend | 533 | 46 | -0.012 | 0.001 "
        "| -0.034 to 0.010 | -19.5 | -54.0 to 15.7 |"
    )


def test_every_covariate_has_a_label():
    assert set(report_script.COVARIATE_LABELS) == set(fsl.COVARIATES)


def test_bridge_sits_beside_stage_4s_contrast():
    bridge = pl.DataFrame(
        [
            _fit_row(
                covariate="fte",
                form="trend",
                o11_contrast=-1.26,
                o11_contrast_low=-8.5,
                o11_contrast_high=1.9,
                o11_label="100 fewer FTE",
            )
        ]
    )
    lines = report_script.render_bridge(bridge).splitlines()
    assert "Stage 4" in lines[0]
    assert lines[2] == (
        "| NSA | F→S | Raw FTE | Trend | 534 | 46 | -0.012 | -0.034 to 0.010 "
        "| 100 fewer FTE | -1.3 | -8.5 to 1.9 |"
    )


def test_leave_one_out_names_the_year_that_moves_the_contrast():
    refits = pl.DataFrame(
        {
            "seasonal_status": ["SA"],
            "transition": ["F_T"],
            "covariate": ["general_fund"],
            "form": ["trend"],
            "contrast": [-0.0123],
            "min_contrast": [-0.05],
            "max_contrast": [0.0212],
            "influential_year": [2013],
            "influential_contrast": [-0.05],
            "refit_clusters": [45],
        }
    )
    assert report_script.render_leave_one_out(refits).splitlines()[2] == (
        "| SA | F→T | Real general fund | Trend | -0.012 | -0.050 | 0.021 | FY2013 | -0.050 |"
    )


def test_pandemic_and_lapse_tables_use_percent():
    pandemic = pl.DataFrame(
        {
            "fiscal_year": [2020],
            "months": [7],
            "NSA_F_S": [0.4567],
            "NSA_F_T": [None],
            "SA_F_S": [0.1],
            "SA_F_T": [0.2],
        },
        schema_overrides={"NSA_F_T": pl.Float64},
    )
    assert report_script.render_pandemic(pandemic).splitlines()[2] == (
        "| 2020 | 7 | 0.457 | – | 0.100 | 0.200 |"
    )
    lapse = pl.DataFrame(
        {
            "reference_month": [date(2013, 9, 1)],
            "fiscal_year": [2014],
            "release_date": [None],
            "NSA_F_S": [0.0123],
            "NSA_F_T": [0.0],
            "SA_F_S": [0.2],
            "SA_F_T": [0.3],
        },
        schema_overrides={"release_date": pl.Date},
    )
    assert report_script.render_lapse(lapse).splitlines()[2] == (
        "| 2013-09 | 2014 | – | 0.012 | 0.000 | 0.200 | 0.300 |"
    )


def test_null_covariates_names_each_year_with_a_gap_in_the_main_sample():
    sample = pl.DataFrame(
        {
            "fiscal_year": [1999, 2000, 2021, 2026, 1999],
            "sample": ["main", "main", "pandemic", "fy2026", "lapse"],
        }
    )
    covs = pl.DataFrame(
        {
            "fiscal_year": [1999, 2000, 2021, 2026],
            "log_budget": [1.0, 1.0, None, None],
            "log_general_fund": [1.0, None, None, None],
            "log_fte": [None, 1.0, None, None],
            "log_fte_adjusted": [1.0, 1.0, 1.0, None],
        }
    )
    assert report_script.null_covariates(sample, covs) == [
        "FY1999: log_fte is null",
        "FY2000: log_general_fund is null",
    ]


def test_the_skeleton_has_every_block_in_order_and_todo_prose():
    text = SKELETON.read_text(encoding="utf-8")
    positions = [text.index(f"<!-- BEGIN GENERATED {name} -->") for name in BLOCKS]
    assert positions == sorted(positions)
    for name in BLOCKS:
        assert f"<!-- END GENERATED {name} -->" in text
    for heading in (
        "## Question",
        "## Answer",
        "## Data and sources",
        "## Results",
        "## Limits",
        "## Measured cost",
    ):
        assert heading in text
    assert "stage11" not in text and "stage_11" not in text
    derived = _skeleton()
    derived_positions = [
        derived.index(f"<!-- BEGIN GENERATED {name} -->") for name in BLOCKS
    ]
    assert derived_positions == sorted(derived_positions)
    assert derived.count("\nTODO\n") == 5


def test_main_requires_the_report_command():
    with pytest.raises(SystemExit):
        report_script.main([])


def test_the_o12_contrast_headers_name_the_shift():
    fits_header = report_script.render_fits(pl.DataFrame([_fit_row()])).splitlines()[0]
    bridge_row = _fit_row(
        o11_contrast=1.0,
        o11_contrast_low=0.0,
        o11_contrast_high=2.0,
        o11_label="100 fewer FTE",
    )
    bridge_header = report_script.render_bridge(
        pl.DataFrame([bridge_row])
    ).splitlines()[0]
    assert "Contrast, 10% less (points)" in fits_header
    assert "Contrast, 10% less (thousands of jobs, FY2025 level)" in fits_header
    assert "95% CI, 10% less (thousands of jobs, FY2025 level)" in fits_header
    assert "Contrast, 10% less (points)" in bridge_header


def test_fits_right_align_every_figure_column():
    lines = report_script.render_fits(pl.DataFrame([_fit_row()])).splitlines()
    assert lines[1] == "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|"
