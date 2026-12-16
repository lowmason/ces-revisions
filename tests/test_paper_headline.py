from dataclasses import asdict

import pytest

from ces_revisions.paper import figures, headline
from ces_revisions.paper.figures import Contrast, OutcomeFigures, compute_figures
from ces_revisions.paper.headline import (
    BOUNDED_PERCENT,
    TIERS,
    TIGHT_PERCENT,
    headline_entries,
    headline_rows,
    relative_interval,
    tier_summary,
)
from ces_revisions.paper.render import render_entry


def contrast(low, high, mean=10.0, unit="thousands", n=(5, 5), clusters=(3, 3)):
    return Contrast(
        "O1",
        "Window",
        "x",
        "NSA F→S",
        "s",
        low,
        high,
        unit,
        mean,
        n[0],
        n[1],
        clusters[0],
        clusters[1],
    )


def made(outcome, driver, series, low, high, **kwargs):
    base = contrast(low, high, **kwargs)
    return Contrast(
        **{**asdict(base), "outcome": outcome, "driver": driver, "series": series}
    )


@pytest.mark.parametrize(
    "low, high, tier",
    [
        (-5.0, 5.0, "tight"),
        (-5.0, 5.0001, "bounded"),
        (-10.0, 10.0, "bounded"),
        (-10.0, 10.01, "uninformative"),
        (-12.0, 1.0, "uninformative"),
    ],
)
def test_grade_edges(low, high, tier):
    (row,) = headline_rows([contrast(low, high)])
    assert row.tier == tier


def test_ratio_rows_are_relative_to_one():
    (row,) = headline_rows(
        [
            contrast(
                0.47,
                1.38,
                mean=None,
                unit="ratio",
                n=(None, None),
                clusters=(None, None),
            )
        ]
    )
    assert (row.low_percent, row.high_percent) == pytest.approx((-53.0, 38.0))
    assert row.tier == "bounded" and not row.excludes_zero


def test_mismatched_denominator_rows_refuse():
    with pytest.raises(ValueError, match="NSA F→S"):
        headline_rows([contrast(-1, 1, n=(5, 6))])


def test_counts_and_lists():
    rows = headline_rows([contrast(-1, 1), contrast(2, 30)])
    entries = headline_entries(rows)
    assert entries["headline-row-count"]["value"] == 2
    assert entries["headline-bounded-count"]["value"] == 1
    assert entries["headline-tight-count"]["value"] == 1
    assert entries["headline-excluding-zero-count"]["value"] == 1


# --- the grade's cuts, each side and each end -------------------------------------


@pytest.mark.parametrize(
    "low, high, tier",
    [
        (-50.0, 50.0, "tight"),
        (-50.01, 0.0, "bounded"),
        (0.0, 50.01, "bounded"),
        (-100.0, 100.0, "bounded"),
        (-100.01, 0.0, "uninformative"),
        (0.0, 100.01, "uninformative"),
        (-120.0, 20.0, "uninformative"),
        (-20.0, 120.0, "uninformative"),
    ],
)
def test_grade_checks_each_end_and_counts_a_bound_at_a_cut_as_inside(low, high, tier):
    assert headline.grade(low, high) == tier


def test_the_cuts_are_fifty_and_one_hundred_and_the_tiers_run_in_order():
    assert (TIGHT_PERCENT, BOUNDED_PERCENT) == (50.0, 100.0)
    assert TIERS == ("tight", "bounded", "uninformative")


def test_grade_reads_the_module_constants(monkeypatch):
    monkeypatch.setattr(headline, "TIGHT_PERCENT", 20.0)
    monkeypatch.setattr(headline, "BOUNDED_PERCENT", 30.0)
    assert headline.grade(-20.0, 20.0) == "tight"
    assert headline.grade(-20.0, 25.0) == "bounded"
    assert headline.grade(-20.0, 31.0) == "uninformative"


def test_relative_interval_divides_a_native_interval_by_its_mean():
    assert relative_interval(contrast(-3.0, 6.0, mean=12.0)) == (-25.0, 50.0)


def test_relative_interval_of_a_ratio_ignores_the_mean_and_is_relative_to_one():
    ratio = contrast(0.5, 2.0, mean=999.0, unit="ratio")
    assert relative_interval(ratio) == (-50.0, 100.0)


def test_a_ratio_row_that_excludes_one_excludes_zero_in_percent():
    above, below, across = (
        headline_rows(
            [
                contrast(
                    low,
                    high,
                    mean=None,
                    unit="ratio",
                    n=(None, None),
                    clusters=(None, None),
                )
            ]
        )[0]
        for low, high in ((1.1, 1.3), (0.5, 0.9), (0.9, 1.1))
    )
    assert (above.excludes_zero, below.excludes_zero, across.excludes_zero) == (
        True,
        True,
        False,
    )


@pytest.mark.parametrize(
    "low, high, excludes",
    [(1.0, 2.0, True), (-2.0, -1.0, True), (-1.0, 2.0, False), (0.0, 2.0, False)],
)
def test_excludes_zero_needs_a_whole_interval_on_one_side(low, high, excludes):
    (row,) = headline_rows([contrast(low, high)])
    assert row.excludes_zero is excludes


def test_a_negative_interval_is_graded_by_its_far_end():
    (row,) = headline_rows([contrast(-30.0, -2.0)])
    assert (row.low_percent, row.high_percent) == (-300.0, -20.0)
    assert row.tier == "uninformative" and row.excludes_zero


def test_headline_row_keeps_every_contrast_field_and_adds_four():
    (row,) = headline_rows([contrast(-1.0, 1.0)])
    base = asdict(contrast(-1.0, 1.0))
    full = asdict(row)
    assert {key: full[key] for key in base} == base
    assert set(full) - set(base) == {
        "low_percent",
        "high_percent",
        "tier",
        "excludes_zero",
    }


# --- the denominator refusals ----------------------------------------------------


def test_a_row_with_a_different_row_count_refuses_and_names_the_counts():
    with pytest.raises(ValueError, match=r"O1 Window NSA F→S.*5 rows.*fit uses 6"):
        headline_rows([contrast(-1, 1, n=(5, 6))])


def test_a_row_with_different_clusters_refuses_on_its_own():
    with pytest.raises(ValueError, match=r"O1 Window NSA F→S.*3 clusters.*fit uses 4"):
        headline_rows([contrast(-1, 1, n=(5, 5), clusters=(3, 4))])


def test_a_row_with_the_same_n_and_clusters_does_not_refuse():
    assert len(headline_rows([contrast(-1, 1, n=(7, 7), clusters=(2, 2))])) == 1


@pytest.mark.parametrize("mean", [None, 0.0, -1.0])
def test_a_native_row_with_no_positive_mean_refuses(mean):
    with pytest.raises(ValueError, match="no positive mean"):
        headline_rows([contrast(-1, 1, mean=mean)])


def test_a_ratio_row_is_not_checked_for_a_denominator():
    row = contrast(0.9, 1.1, mean=None, unit="ratio", n=(None, 4), clusters=(1, None))
    assert len(headline_rows([row])) == 1


# --- the tier summary's wording ---------------------------------------------------


@pytest.mark.parametrize(
    "tiers, text",
    [
        (["tight"], "one tight row"),
        (["uninformative"], "one uninformative row"),
        (["bounded", "bounded"], "two bounded rows"),
        (["tight", "bounded", "tight", "bounded"], "two tight and two bounded rows"),
        (["bounded", "uninformative"], "one bounded and one uninformative rows"),
        (
            ["uninformative", "bounded", "tight", "tight"],
            "two tight, one bounded and one uninformative rows",
        ),
        (["tight"] * 16, "sixteen tight rows"),
        (["bounded"] * 21, "21 bounded rows"),
        (["tight", "uninformative"], "one tight and one uninformative rows"),
    ],
)
def test_tier_summary_wording(tiers, text):
    assert tier_summary(tiers) == text


# --- the entries, with exact text on fixed rows ---------------------------------


def sample_rows():
    return headline_rows(
        [
            made("O1", "Collection window", "NSA F→S", -1.0, 1.0),  # tight, in zero
            made(
                "O1", "Collection window", "NSA F→T", 2.0, 4.0
            ),  # tight, excludes zero
            made("O11", "Real budget authority", "NSA F→S", -9.0, 4.0),  # bounded
            made("O11", "Actual FTE", "SA F→S", -20.0, 4.0),  # uninformative
            made("O12", "Actual FTE", "SA F→T", 30.0, 40.0),  # uninformative
            made("O12", "Real budget authority", "SA F→T", -1.0, 12.0),  # uninformative
        ]
    )


def test_the_counts_count_tight_inside_the_bounded_total():
    entries = headline_entries(sample_rows())
    counts = {
        name: entries[f"headline-{name}-count"]
        for name in ("row", "bounded", "tight", "excluding-zero")
    }
    assert {name: entry["value"] for name, entry in counts.items()} == {
        "row": 6,
        "bounded": 3,
        "tight": 2,
        "excluding-zero": 2,
    }
    assert all(entry["kind"] == "count" for entry in counts.values())


def test_the_uninformative_drivers_are_listed_once_each_with_their_outcome():
    rows = sample_rows() + headline_rows(
        [made("O11", "Actual FTE", "SA F→T", -40.0, 1.0)]
    )
    text = headline_entries(rows)["headline-uninformative-drivers"]
    assert text == {
        "kind": "text",
        "value": "Actual FTE (O11), Actual FTE (O12) and Real budget authority (O12)",
    }


def test_the_uninformative_driver_list_reads_for_none_and_for_one():
    none = headline_entries(headline_rows([contrast(-1, 1)]))
    assert none["headline-uninformative-drivers"]["value"] == "none"
    one = headline_entries(headline_rows([contrast(-20, 1)]))
    assert one["headline-uninformative-drivers"]["value"] == "Window (O1)"
    two = headline_entries(
        headline_rows([contrast(-20, 1), made("O4", "Other", "s", -20, 1)])
    )
    assert (
        two["headline-uninformative-drivers"]["value"] == "Window (O1) and Other (O4)"
    )


def test_the_rows_that_exclude_zero_are_listed_in_order():
    text = headline_entries(sample_rows())["headline-excluding-zero-rows"]
    assert text == {
        "kind": "text",
        "value": "O1 Collection window (NSA F→T) and O12 Actual FTE (SA F→T)",
    }


def test_the_uninformative_rows_are_listed_in_order_and_no_other_row_is():
    text = headline_entries(sample_rows())["headline-uninformative-rows"]
    assert text == {
        "kind": "text",
        "value": (
            "O11 Actual FTE (SA F→S), O12 Actual FTE (SA F→T) "
            "and O12 Real budget authority (SA F→T)"
        ),
    }
    assert "Collection window" not in text["value"]
    assert "NSA F→S" not in text["value"]


def test_the_uninformative_row_list_is_none_when_every_row_is_inside():
    entries = headline_entries(headline_rows([contrast(-1, 1)]))
    assert entries["headline-uninformative-rows"]["value"] == "none"


def test_the_excluding_zero_list_is_none_when_no_row_excludes_zero():
    entries = headline_entries(headline_rows([contrast(-1, 1)]))
    assert entries["headline-excluding-zero-rows"]["value"] == "none"
    assert entries["headline-excluding-zero-count"]["value"] == 0


def test_each_outcome_with_a_row_has_a_tier_summary_and_no_other_does():
    entries = headline_entries(sample_rows())
    tiers = {name: e["value"] for name, e in entries.items() if name.endswith("-tiers")}
    assert tiers == {
        "o1-tiers": "two tight rows",
        "o11-tiers": "one bounded and one uninformative rows",
        "o12-tiers": "two uninformative rows",
    }


def test_tier_summary_names_use_the_outcome_slug():
    rows = headline_rows(
        [
            made("O1 scale model", "Collection window", "NSA F→S", -1.0, 1.0),
            made("O3b", "Rate", "NSA F→S", -1.0, 1.0),
        ]
    )
    names = {name for name in headline_entries(rows) if name.endswith("-tiers")}
    assert names == {"o1-scale-model-tiers", "o3b-tiers"}


def test_the_cuts_are_percent_figures_that_print_as_the_constants():
    entries = headline_entries(sample_rows())
    assert render_entry(entries["headline-tight-cut"]) == "50%"
    assert render_entry(entries["headline-bounded-cut"]) == "100%"
    assert entries["headline-tight-cut"]["kind"] == "percent"


def test_the_definitions_are_built_from_the_constants(monkeypatch):
    text = headline_entries(sample_rows())["tier-definitions"]["value"]
    assert text == (
        "A row is tight when both ends of its interval lie within ±50% "
        "of the mean absolute revision of its own series. "
        "For the scale model's ratio rows, the percent is the distance from a ratio of one. "
        "It is bounded when both ends lie within ±100%. "
        "It is uninformative when either end lies beyond ±100%. "
        "A bound exactly at a cut counts as inside it. "
        "A tight row also counts as bounded."
    )
    monkeypatch.setattr(headline, "TIGHT_PERCENT", 40.0)
    monkeypatch.setattr(headline, "BOUNDED_PERCENT", 75.5)
    new = headline_entries(sample_rows())
    assert "±40%" in new["tier-definitions"]["value"]
    assert "±75.5%" in new["tier-definitions"]["value"]
    assert render_entry(new["headline-tight-cut"]) == "40%"
    assert render_entry(new["headline-bounded-cut"]) == "76%"


def test_the_note_names_each_row_left_out_and_its_reason():
    note = headline_entries(sample_rows())["headline-table-note"]
    assert note == {
        "kind": "text",
        "value": (
            "The table leaves out four results. "
            "O3a measures C1, not revision size. "
            "The O13 total-private slope is near 1 by accounting. "
            "O5 and O9 are decompositions."
        ),
    }


def test_the_table_has_these_columns_and_one_row_for_each_headline_row():
    table = headline_entries(sample_rows())["headline-table"]
    assert table["kind"] == "table"
    assert table["header"] == [
        "Outcome",
        "Driver",
        "Contrast",
        "Series",
        "Sample",
        "Unit",
        "95% interval",
        "Mean absolute revision",
        "Interval in % of mean",
        "Excludes zero",
        "Tier",
    ]
    assert table["align"] == "llllllrrrll"
    assert len(table["rows"]) == 6
    assert all(len(row) == len(table["header"]) for row in table["rows"])


def test_a_native_row_prints_its_interval_mean_percent_zero_flag_and_tier():
    table = headline_entries(sample_rows())["headline-table"]
    first, second = table["rows"][:2]
    assert [render_entry(c) if isinstance(c, dict) else c for c in first] == [
        "O1",
        "Collection window",
        "x",
        "NSA F→S",
        "s",
        "thousands",
        "−1.0 to 1.0",
        "10.0",
        "−10.0 to 10.0",
        "no",
        "tight",
    ]
    assert second[9] == "yes" and second[10] == "tight"
    assert render_entry(second[8]) == "20.0 to 40.0"


def test_a_ratio_row_prints_two_places_a_missing_mean_and_a_percent_off_one():
    row = made(
        "O1 scale model",
        "Collection window",
        "NSA F→S",
        0.47,
        1.38,
        mean=None,
        unit="ratio",
        n=(None, None),
        clusters=(None, None),
    )
    (cells,) = headline_entries(headline_rows([row]))["headline-table"]["rows"]
    assert [render_entry(c) if isinstance(c, dict) else c for c in cells][5:] == [
        "ratio",
        "0.47 to 1.38",
        "n/a",
        "−53.0 to 38.0",
        "no",
        "bounded",
    ]


def test_a_percentage_point_row_prints_three_places():
    row = made(
        "O12",
        "Actual FTE",
        "SA F→T",
        -0.0123,
        0.0456,
        mean=0.1,
        unit="percentage points",
    )
    (cells,) = headline_entries(headline_rows([row]))["headline-table"]["rows"]
    assert render_entry(cells[6]) == "−0.012 to 0.046"
    assert render_entry(cells[7]) == "0.100"


def test_a_unit_with_no_precision_refuses():
    with pytest.raises(ValueError, match="fathoms"):
        headline_entries(headline_rows([contrast(-1, 1, unit="fathoms")]))


def test_the_rendered_table_has_the_tier_words_and_the_note_has_none():
    entries = headline_entries(sample_rows())
    assert "uninformative" in render_entry(entries["headline-table"])
    assert not any(
        word in render_entry(entries["headline-table-note"]) for word in TIERS
    )


# --- compute_figures ---------------------------------------------------------------


def fake(entries, contrasts=()):
    return lambda inputs: OutcomeFigures(dict(entries), list(contrasts))


def test_compute_figures_merges_every_outcome_and_adds_the_headline(monkeypatch):
    monkeypatch.setattr(
        figures,
        "OUTCOME_FUNCTIONS",
        (
            fake({"a": {"kind": "count", "value": 1}}, [contrast(-1, 1)]),
            fake({"b": {"kind": "count", "value": 2}}, [contrast(2, 30)]),
        ),
    )
    result = compute_figures(None)
    assert list(result) == ["figures", "headline"]
    assert result["figures"]["a"] == {"kind": "count", "value": 1}
    assert result["figures"]["b"] == {"kind": "count", "value": 2}
    assert result["figures"]["headline-row-count"]["value"] == 2
    assert [row["tier"] for row in result["headline"]] == ["tight", "uninformative"]
    assert result["headline"] == [
        asdict(row) for row in headline_rows([contrast(-1, 1), contrast(2, 30)])
    ]


def test_compute_figures_refuses_a_name_two_outcomes_make(monkeypatch):
    entry = {"kind": "count", "value": 1}
    monkeypatch.setattr(
        figures, "OUTCOME_FUNCTIONS", (fake({"same": entry}), fake({"same": entry}))
    )
    with pytest.raises(ValueError, match="same"):
        compute_figures(None)


def test_compute_figures_refuses_an_outcome_entry_that_takes_a_headline_name(
    monkeypatch,
):
    monkeypatch.setattr(
        figures,
        "OUTCOME_FUNCTIONS",
        (fake({"headline-row-count": {"kind": "count", "value": 9}}),),
    )
    with pytest.raises(ValueError, match="headline-row-count"):
        compute_figures(None)


def test_compute_figures_runs_each_outcome_function_on_the_inputs(monkeypatch):
    seen = []

    def spy(inputs):
        seen.append(inputs)
        return OutcomeFigures({}, [])

    monkeypatch.setattr(figures, "OUTCOME_FUNCTIONS", (spy, spy))
    compute_figures("inputs")
    assert seen == ["inputs", "inputs"]


# --- non-finite inputs refuse -----------------------------------------------------

NAN = float("nan")
INF = float("inf")


@pytest.mark.parametrize(
    "low, high", [(NAN, 10.0), (10.0, NAN), (-INF, 1.0), (1.0, INF)]
)
def test_grade_refuses_a_bound_that_is_not_finite(low, high):
    with pytest.raises(ValueError, match="finite"):
        headline.grade(low, high)


@pytest.mark.parametrize(
    "low, high", [(NAN, 1.0), (-1.0, NAN), (-INF, 1.0), (-1.0, INF)]
)
def test_a_row_with_a_bound_that_is_not_finite_refuses_and_names_the_row(low, high):
    with pytest.raises(ValueError, match=r"O1 Window NSA F→S.*finite"):
        headline_rows([contrast(low, high)])


@pytest.mark.parametrize("low, high", [(NAN, 1.0), (0.5, NAN)])
def test_a_ratio_row_with_a_bound_that_is_not_finite_refuses(low, high):
    row = contrast(
        low, high, mean=None, unit="ratio", n=(None, None), clusters=(None, None)
    )
    with pytest.raises(ValueError, match=r"O1 Window NSA F→S.*finite"):
        headline_rows([row])


@pytest.mark.parametrize("mean", [NAN, INF])
def test_a_native_row_with_a_mean_that_is_not_finite_refuses(mean):
    with pytest.raises(ValueError, match=r"O1 Window NSA F→S.*finite"):
        headline_rows([contrast(-1.0, 1.0, mean=mean)])
