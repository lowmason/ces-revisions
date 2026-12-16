"""The paper's document checks, tried on toy documents: each rule passes a clean one and fails a broken one."""

import pytest
from paper_document import (
    outcome_comments,
    owner_rule_blocks,
    stray_numbers,
    strip_generated,
    tier_word_misuse,
)

CLEAN = """## 2. Introduction
<!-- outcome O1 -->
Over FY1979–FY2025 (O12, Stage 11) the C1 rate and CR1 errors (owner, 2026-11-17) gave
<!-- BEGIN FIGURE o1-interval -->−23.1 to 20.4<!-- END FIGURE o1-interval --> with `exp(7β)` and $`\\beta_1`$,
a bounded null, see [the review](../ces-revisions-review.md#gap-table-2).

## References
- Kropf et al. 2002. Journal 41(3), 1–20.
"""


def test_clean_document_has_no_stray_numbers():
    assert stray_numbers(CLEAN) == []
    assert tier_word_misuse(CLEAN) == []
    assert outcome_comments(CLEAN) == {"O1"}


@pytest.mark.parametrize(
    "line",
    [
        "a mean of 40 thousand",
        "for 10 points more C1",
        "a 95% interval",
        "in 1975",
        "| NSA F→S | 3.2 |",
        "### Results 7",
    ],
)
def test_typed_numbers_are_caught(line):
    assert stray_numbers(CLEAN + "\n## Notes\n" + line + "\n")


@pytest.mark.parametrize(
    "line", ["the O1 rows are tight", "an uninformative bound", "O12 is bounded"]
)
def test_tier_words_outside_spans_are_caught(line):
    assert tier_word_misuse(line + "\n")


# strip_generated: one test for each step


def test_strip_removes_figure_spans_and_keeps_the_text_around_them():
    text = "before <!-- BEGIN FIGURE a-b -->40\n41<!-- END FIGURE a-b --> mid <!-- BEGIN FIGURE c -->42<!-- END FIGURE c --> after"
    out = strip_generated(text)
    assert "40" not in out
    assert "41" not in out
    assert "42" not in out
    assert "BEGIN" not in out
    assert "before" in out
    assert "mid" in out
    assert "after" in out


@pytest.mark.parametrize(
    "fence",
    [
        "```python\nx = 40\n```",
        "```math\n\\beta = 40\n```",
        "```\nplain 40\n```",
        "~~~\ntilde 40\n~~~",
    ],
)
def test_strip_removes_fenced_blocks(fence):
    out = strip_generated(f"before\n{fence}\nafter\n")
    assert "40" not in out
    assert "before" in out
    assert "after" in out


def test_strip_removes_inline_math_and_keeps_the_text_around_it():
    out = strip_generated("with $`x_{40}`$ and more")
    assert "40" not in out
    assert "$" not in out
    assert "with" in out
    assert "and more" in out


@pytest.mark.parametrize("span", ["`exp(40)`", "``a ` 40``"])
def test_strip_removes_code_spans(span):
    out = strip_generated(f"see {span} here")
    assert "40" not in out
    assert "see" in out
    assert "here" in out


def test_strip_removes_a_code_span_that_wraps_over_a_line():
    assert stray_numbers("see `exp(\n40)` here\n") == []


def test_strip_keeps_text_after_an_unclosed_backtick():
    assert stray_numbers("a stray ` tick\nthen 40 here\n") == ["2: 40"]
    assert stray_numbers("a stray ` tick\n\nthen 40 here ` b\n") == ["3: 40"]


def test_strip_removes_html_comments_including_multiline_ones():
    out = strip_generated("a <!-- outcome O1 -->b <!-- note\n40\n-->c")
    assert "40" not in out
    assert "outcome" not in out
    assert "a" in out
    assert "b" in out
    assert "c" in out


def test_strip_removes_link_and_image_targets_but_keeps_their_text():
    out = strip_generated(
        "[review text](../a-40.md#sec-40) and ![alt text](forest-40.png) done"
    )
    assert "40" not in out
    assert "[review text]" in out
    assert "![alt text]" in out
    assert "done" in out


def test_strip_removes_the_references_section_up_to_the_next_h2():
    text = "## Body\nbody 1\n\n## References\nref 2\n### Sub\nref 3\n\n## Appendix\napp 4\n"
    out = strip_generated(text)
    assert "body 1" in out
    assert "ref" not in out
    assert "Sub" not in out
    assert "app 4" in out
    assert "## Appendix" in out


def test_strip_removes_references_at_the_end_of_the_document():
    out = strip_generated("## Body\nb\n## References\nref 2\n")
    assert "ref" not in out
    assert "## Body" in out


def test_strip_removes_a_numbered_references_heading():
    out = strip_generated("## 7. References\nref 2\n## 8. Notes\nnote 3\n")
    assert "ref" not in out
    assert "note 3" in out
    assert "ref" not in strip_generated("## 7.1 References\nref 2\n")


def test_strip_does_not_treat_other_headings_as_references():
    assert "x 1" in strip_generated("### References\nx 1\n")
    assert "x 1" in strip_generated("## References and more\nx 1\n")
    assert "x 1" in strip_generated("See References\nx 1\n")


def test_strip_keeps_the_line_count():
    text = (
        "a\n<!-- BEGIN FIGURE f -->1\n2<!-- END FIGURE f -->\n```\nx\ny\n```\n"
        "<!-- c\nd -->\n## References\nz\n"
    )
    assert strip_generated(text).count("\n") == text.count("\n")


# stray_numbers: the allow-list, item by item


@pytest.mark.parametrize(
    "line",
    [
        "in 1979 and 2026",
        "FY1979 and FY2026",
        "FY2009",
        "1979–2025",
        "FY2009–FY2025",
        "O1, O16, O12a and O3b",
        "Stage 8 and Stage 11",
        "C1 C2 C3 CR1 HC3 X-13",
        "**O1** and *C2* and _C3_ and **Stage 8**",
        "set (owner, 2026-11-17) here",
        "O1 | C2 | Stage 8",
        "third and first",
    ],
)
def test_allowed_tokens_are_not_stray(line):
    assert stray_numbers(line + "\n") == []


@pytest.mark.parametrize(
    ("line", "flagged"),
    [
        ("in 1978", "1978"),
        ("in 2027", "2027"),
        ("in 1975", "1975"),
        ("in 1900", "1900"),
        ("in 2030", "2030"),
        ("in 2100", "2100"),
        ("FY1978", "1978"),
        ("FY2027", "2027"),
        ("1975–2025", "1975"),
        ("2009–2030", "2030"),
        ("FY2009–FY2030", "2030"),
        ("FY1975–FY2025", "1975"),
        ("2009–25", "25"),
        ("in 12026", "12026"),
        ("in 20261", "20261"),
        ("FY09", "09"),
    ],
)
def test_years_outside_1979_to_2026_are_stray(line, flagged):
    assert stray_numbers(line + "\n") == [f"1: {flagged}"]


@pytest.mark.parametrize(
    ("line", "flagged"),
    [
        ("O0", "0"),
        ("O17", "17"),
        ("O99", "99"),
        ("O123", "123"),
        ("O12c", "12"),
        ("Stage 123", "123"),
        ("stage 8", "8"),
        ("Stages 5", "5"),
        ("C4", "4"),
        ("C0", "0"),
        ("CR2", "2"),
        ("HC4", "4"),
        ("X-12", "12"),
        ("(owner 2026-11-17)", "11"),
        ("(owner, 2026-1-17)", "1"),
        ("2026-11-17", "11"),
        ("(owner, 2026-11-17", "11"),
    ],
)
def test_near_misses_of_the_allow_list_are_stray(line, flagged):
    assert f"1: {flagged}" in stray_numbers(line + "\n")


def test_a_year_inside_a_decimal_or_a_word_is_stray():
    assert stray_numbers("a 2020.5 b\n") == ["1: 2020.5"]
    assert stray_numbers("a 3.2020 b\n") == ["1: 3.2020"]
    assert stray_numbers("a X2020 b\n") == ["1: 2020"]
    assert stray_numbers("a 2020. b\n") == []


def test_a_date_outside_the_owner_parentheses_flags_both_of_its_digit_runs():
    assert stray_numbers("2026-11-17\n") == ["1: 11", "1: 17"]


@pytest.mark.parametrize(
    "heading",
    ["## 2. Introduction", "### 2.1 Data", "#### 3.2.1. Method", "## 12 Results"],
)
def test_a_heading_may_start_with_its_section_number(heading):
    assert stray_numbers(heading + "\n") == []


@pytest.mark.parametrize(
    "heading",
    [
        "# 1. Title",
        "##### 1. Deep",
        "## Results 7",
        "## Part 2. Results",
        "text ## 2. Not a heading",
        "##2. No space",
    ],
)
def test_other_headings_with_numbers_are_stray(heading):
    assert stray_numbers(heading + "\n")


def test_only_the_leading_number_of_a_heading_is_allowed():
    assert stray_numbers("## 2. Results for 40 rows\n") == ["1: 40"]


# stray_numbers: what real prose holds


@pytest.mark.parametrize(
    ("line", "flagged"),
    [
        ("a mean of 40 thousand", "40"),
        ("a 95% interval", "95"),
        ("| NSA F→S | 3.2 |", "3.2"),
        ("**40** rows", "40"),
        ("*40* rows", "40"),
        ("_40_ rows", "40"),
        ("the 3rd print", "3"),
        ("a note[^1] here", "1"),
        ("a [link 40](x.md) here", "40"),
        ("an ![alt 40](x.png) image", "40"),
        ("worth \\$544.3 million", "544.3"),
        ("a count of 1,234 rows", "1,234"),
        ("−23.1 to 20.4 outside the span", "23.1"),
    ],
)
def test_typed_numbers_are_reported_whole(line, flagged):
    assert f"1: {flagged}" in stray_numbers(line + "\n")


def test_one_digit_run_is_one_entry():
    assert stray_numbers("a 3.2 b\n") == ["1: 3.2"]
    assert stray_numbers("a 1,234 b\n") == ["1: 1,234"]


def test_ordinal_words_have_no_digits():
    assert stray_numbers("the first, second and third print\n") == []


@pytest.mark.parametrize(
    "stripped",
    [
        "<!-- BEGIN FIGURE f -->40<!-- END FIGURE f -->",
        "```python\nx = 40\n```",
        "```math\n40\n```",
        "$`x_{40}`$",
        "`40`",
        "<!-- note 40 -->",
        "[text](page-40.md)",
        "![alt](forest-40.png)",
        "<!-- outcome O1 -->",
        "## References\nKropf 41(3), 1–20\n",
    ],
)
def test_digits_in_stripped_regions_are_not_stray(stripped):
    assert stray_numbers(stripped + "\n") == []


def test_stray_numbers_after_the_references_section_are_still_found():
    text = "## References\nref 2\n\n## Appendix\napp 4\n"
    assert stray_numbers(text) == ["5: 4"]


def test_stray_numbers_report_their_line_after_multiline_removals():
    text = (
        "first 11\n"  # 1
        "<!-- BEGIN FIGURE f -->\n"  # 2
        "7\n"  # 3
        "<!-- END FIGURE f -->\n"  # 4
        "```\n"  # 5
        "8\n"  # 6
        "```\n"  # 7
        "<!-- multi\n"  # 8
        "9 -->\n"  # 9
        "last 12\n"  # 10
    )
    assert stray_numbers(text) == ["1: 11", "10: 12"]


# tier_word_misuse


@pytest.mark.parametrize(
    "line",
    [
        "Tight rows",
        "TIGHT rows",
        "Uninformative rows",
        "UNINFORMATIVE",
        "Bounded rows",
        "BOUNDED rows",
        "rows are tight.",
        "(tight)",
        "tight-ish",
        "a bounded null and bounded rows",
        "bounded",
    ],
)
def test_tier_words_are_caught_in_any_case(line):
    assert tier_word_misuse(line + "\n")


@pytest.mark.parametrize(
    "line",
    [
        "a bounded null result",
        "A Bounded Null result",
        "a BOUNDED NULL result",
        "a bounded  null with two spaces",
        "tightly coupled",
        "a tighter bound",
        "unbounded rows",
        "uninformatively",
        "untight",
        "boundedness",
    ],
)
def test_the_phrase_bounded_null_and_other_words_are_not_tier_misuse(line):
    assert tier_word_misuse(line + "\n") == []


def test_bounded_before_a_line_break_is_misuse_even_if_null_starts_the_next_line():
    assert tier_word_misuse("a bounded\nnull row\n") == ["1: a bounded"]


def test_bounded_nulls_in_the_plural_is_misuse():
    assert tier_word_misuse("some bounded nulls\n")


def test_tier_misuse_reports_line_number_and_text():
    text = "fine\nthe rows are tight\nfine again\nan uninformative one\n"
    assert tier_word_misuse(text) == [
        "2: the rows are tight",
        "4: an uninformative one",
    ]


@pytest.mark.parametrize(
    "stripped",
    [
        "<!-- BEGIN FIGURE f -->tight<!-- END FIGURE f -->",
        "```\ntight\n```",
        "```math\nbounded\n```",
        "$`bounded`$",
        "`uninformative`",
        "<!-- tight -->",
        "[text](tight.md)",
        "![alt](bounded.png)",
        "## References\nuninformative bounds\n",
    ],
)
def test_tier_words_in_stripped_regions_are_not_misuse(stripped):
    assert tier_word_misuse(stripped + "\n") == []


def test_tier_word_in_a_heading_after_references_is_still_found():
    assert tier_word_misuse("## References\nx\n\n## Tight rows\n") == [
        "4: ## Tight rows"
    ]


# outcome_comments


def test_outcome_comments_names_each_comment():
    text = "<!-- outcome O1 -->\ntext\n<!-- outcome O12 -->\n<!-- outcome O13a -->\n<!--outcome O3b-->\n"
    assert outcome_comments(text) == {"O1", "O12", "O13a", "O3b"}


def test_outcome_comments_ignores_other_comments_and_plain_text():
    text = (
        "<!-- note O2 -->\nplain outcome O3\n<!-- BEGIN FIGURE o4 -->x<!-- END FIGURE o4 -->\n"
        "<!-- outcome -->\n"
    )
    assert outcome_comments(text) == set()


def test_outcome_comments_counts_a_repeated_name_once_and_empty_is_empty():
    assert outcome_comments("<!-- outcome O1 -->\n<!-- outcome O1 -->\n") == {"O1"}
    assert outcome_comments("") == set()


# owner_rule_blocks


def test_owner_rule_blocks_returns_each_paragraph_with_both_phrases():
    text = (
        "Intro paragraph.\n\n"
        "First closing falls one week before the release (owner, 2026-11-17).\n\n"
        "Another paragraph.\n\n"
        "The first closing is a week before the release again.\n"
    )
    assert owner_rule_blocks(text) == [
        "First closing falls one week before the release (owner, 2026-11-17).",
        "The first closing is a week before the release again.",
    ]


def test_owner_rule_blocks_needs_both_phrases_in_one_paragraph():
    text = "The first closing is early.\n\nIt came a week before the release.\n"
    assert owner_rule_blocks(text) == []


def test_owner_rule_blocks_ignores_a_paragraph_with_one_phrase():
    assert owner_rule_blocks("first closing only\n") == []
    assert owner_rule_blocks("a week before only\n") == []
    assert owner_rule_blocks("") == []


def test_owner_rule_blocks_is_case_insensitive_and_joins_wrapped_lines():
    text = "FIRST\nClosing is one WEEK\nbefore the release.\n"
    assert owner_rule_blocks(text) == [
        "FIRST\nClosing is one WEEK\nbefore the release."
    ]


def test_owner_rule_blocks_splits_paragraphs_on_blank_lines_with_spaces():
    text = "first closing\n   \nweek before\n"
    assert owner_rule_blocks(text) == []
