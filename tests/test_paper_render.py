import pytest

from ces_revisions.paper.render import (
    FIGURE,
    format_number,
    quoted_names,
    render_entry,
    render_table,
    render_texts,
    replace_figures,
    unused_figures,
)


def test_format_number_uses_true_minus_and_separators():
    assert format_number(-23.14, 1) == "−23.1"
    assert format_number(1234567, 0) == "1,234,567"
    assert format_number(-0.04, 1) == "0.0"


def test_render_entry_kinds():
    assert (
        render_entry(
            {"kind": "interval", "low": -0.47, "high": 1.38, "digits": 2, "level": 0.95}
        )
        == "−0.47 to 1.38"
    )
    assert (
        render_entry({"kind": "percent", "value": 0.9, "digits": 0, "scale": 100})
        == "90%"
    )
    assert render_entry({"kind": "count", "value": 53}) == "53"
    with pytest.raises(ValueError):
        render_entry({"kind": "nope"})


def test_render_table():
    table = {
        "kind": "table",
        "header": ["Series", "Mean"],
        "align": "lr",
        "rows": [["NSA F→S", {"kind": "number", "value": 40.26, "digits": 1}]],
    }
    assert (
        render_table(table) == "\n| Series | Mean |\n|---|---:|\n| NSA F→S | 40.3 |\n"
    )


def test_replace_fills_every_span_across_lines():
    doc = "A <!-- BEGIN FIGURE a -->old<!-- END FIGURE a --> B\n<!-- BEGIN FIGURE t -->\nx\n<!-- END FIGURE t -->\n"
    out = replace_figures(doc, {"a": "1", "t": "\n| x |\n"})
    assert (
        out
        == "A <!-- BEGIN FIGURE a -->1<!-- END FIGURE a --> B\n<!-- BEGIN FIGURE t -->\n| x |\n<!-- END FIGURE t -->\n"
    )


def test_replace_refuses_unknown_and_unclosed_spans():
    with pytest.raises(ValueError, match="b"):
        replace_figures("<!-- BEGIN FIGURE b -->x<!-- END FIGURE b -->", {})
    with pytest.raises(ValueError):
        replace_figures("<!-- BEGIN FIGURE a -->x", {"a": "1"})


def test_unused_figures():
    assert unused_figures(
        "<!-- BEGIN FIGURE a -->x<!-- END FIGURE a -->", {"a": "1", "z": "2"}
    ) == ["z"]


def test_format_number_negative_zero_and_boundaries():
    assert format_number(-0.0, 1) == "0.0"
    assert format_number(0.0, 0) == "0"
    assert format_number(-0.4, 0) == "0"
    assert format_number(-1234.5, 1) == "−1,234.5"
    assert format_number(-0.06, 1) == "−0.1"


def test_render_entry_number_text_and_percent_scale():
    assert render_entry({"kind": "number", "value": -2.345, "digits": 1}) == "−2.3"
    assert render_entry({"kind": "text", "value": "as is | 1"}) == "as is | 1"
    assert (
        render_entry({"kind": "percent", "value": 12.5, "digits": 1, "scale": 1})
        == "12.5%"
    )
    assert (
        render_entry({"kind": "percent", "value": -0.125, "digits": 1, "scale": 100})
        == "−12.5%"
    )


def test_render_entry_interval_with_negative_high_and_separators():
    entry = {
        "kind": "interval",
        "low": -2500.0,
        "high": -1000.0,
        "digits": 0,
        "level": 0.9,
    }
    assert render_entry(entry) == "−2,500 to −1,000"


def test_render_table_cells_strings_and_entries_and_empty_rows():
    table = {
        "kind": "table",
        "header": ["A", "B", "C"],
        "align": "lrl",
        "rows": [
            ["x", {"kind": "count", "value": 1234}, {"kind": "text", "value": "t"}],
            ["y", {"kind": "percent", "value": 0.5, "digits": 0, "scale": 100}, "z"],
        ],
    }
    assert render_table(table) == (
        "\n| A | B | C |\n|---|---:|---|\n| x | 1,234 | t |\n| y | 50% | z |\n"
    )
    empty = {"kind": "table", "header": ["A"], "align": "l", "rows": []}
    assert render_table(empty) == "\n| A |\n|---|\n"


def test_render_entry_dispatches_tables():
    table = {"kind": "table", "header": ["A"], "align": "r", "rows": [["1"]]}
    assert render_entry(table) == render_table(table)


def test_render_texts_renders_every_entry_including_tables():
    figures = {
        "n": {"kind": "count", "value": 53},
        "t": {"kind": "table", "header": ["A"], "align": "l", "rows": [["1"]]},
    }
    assert render_texts(figures) == {"n": "53", "t": "\n| A |\n|---|\n| 1 |\n"}


def test_quoted_names_in_document_order_with_repeats():
    doc = (
        "<!-- BEGIN FIGURE b-1 -->x<!-- END FIGURE b-1 --> "
        "<!-- BEGIN FIGURE a_2 -->y<!-- END FIGURE a_2 --> "
        "<!-- BEGIN FIGURE b-1 -->z<!-- END FIGURE b-1 -->"
    )
    assert quoted_names(doc) == ["b-1", "a_2", "b-1"]
    assert quoted_names("no spans") == []


def test_figure_pattern_spans_lines_and_requires_matching_name():
    assert FIGURE.search("<!-- BEGIN FIGURE a -->\nx\n<!-- END FIGURE a -->")
    assert FIGURE.search("<!-- BEGIN FIGURE a -->x<!-- END FIGURE b -->") is None


def test_replace_repeats_and_keeps_text_outside_spans():
    doc = "x <!-- BEGIN FIGURE a -->1<!-- END FIGURE a --> y <!-- BEGIN FIGURE a -->2<!-- END FIGURE a --> z"
    assert replace_figures(doc, {"a": "9"}) == (
        "x <!-- BEGIN FIGURE a -->9<!-- END FIGURE a --> y <!-- BEGIN FIGURE a -->9<!-- END FIGURE a --> z"
    )
    assert replace_figures("plain", {}) == "plain"


def test_replace_text_with_backslash_is_literal():
    out = replace_figures(
        "<!-- BEGIN FIGURE a -->x<!-- END FIGURE a -->", {"a": r"\1 \g<0>"}
    )
    assert out == r"<!-- BEGIN FIGURE a -->\1 \g<0><!-- END FIGURE a -->"


def test_replace_refuses_unclosed_span_among_closed_ones_and_names_it():
    doc = "<!-- BEGIN FIGURE a -->1<!-- END FIGURE a --> <!-- BEGIN FIGURE c -->2"
    with pytest.raises(ValueError, match="c"):
        replace_figures(doc, {"a": "1", "c": "2"})
    mismatched = "<!-- BEGIN FIGURE c -->2<!-- END FIGURE d -->"
    with pytest.raises(ValueError, match="c"):
        replace_figures(mismatched, {"c": "2"})


def test_unused_figures_sorted_and_empty():
    doc = "<!-- BEGIN FIGURE a -->x<!-- END FIGURE a -->"
    assert unused_figures(doc, {"z": "1", "a": "1", "m": "1"}) == ["m", "z"]
    assert unused_figures(doc, {"a": "1"}) == []


def test_replace_names_the_unclosed_span_when_its_name_repeats():
    doc = "<!-- BEGIN FIGURE a -->1<!-- END FIGURE a --> <!-- BEGIN FIGURE a -->2"
    with pytest.raises(ValueError, match="no matching END"):
        replace_figures(doc, {"a": "1"})
