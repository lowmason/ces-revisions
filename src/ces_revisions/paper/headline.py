"""The headline rows: each driver bound in percent of its own mean revision, and its tier."""

import math
from dataclasses import dataclass

from ces_revisions.paper.figures import Contrast

TIGHT_PERCENT = 50.0
BOUNDED_PERCENT = 100.0
TIERS = ("tight", "bounded", "uninformative")
# The native-unit interval prints with as many places as its stage's own report uses.
UNIT_DIGITS = {"thousands": 1, "ratio": 2, "percentage points": 3}
PERCENT_DIGITS = 1
NO_ROWS = "none"
NUMBER_WORDS = [
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
    "twenty",
]
TABLE_HEADER = [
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
TABLE_ALIGN = "llllllrrrll"
LEFT_OUT_NOTE = (
    "The table leaves out four results. "
    "O3a measures C1, not revision size. "
    "The O13 total-private slope is near 1 by accounting. "
    "O5 and O9 are decompositions."
)


@dataclass(frozen=True)
class HeadlineRow(Contrast):
    low_percent: float
    high_percent: float
    tier: str
    excludes_zero: bool


def relative_interval(contrast: Contrast) -> tuple[float, float]:
    """The interval in percent of the row's mean, or of 1 for a ratio."""
    if contrast.unit == "ratio":
        return (contrast.low - 1) * 100, (contrast.high - 1) * 100
    return (
        contrast.low / contrast.mean_abs * 100,
        contrast.high / contrast.mean_abs * 100,
    )


def grade(low_percent: float, high_percent: float) -> str:
    """Tight within the first cut, bounded within the second, else uninformative.

    A bound exactly at a cut counts as inside it.
    """
    if not (math.isfinite(low_percent) and math.isfinite(high_percent)):
        raise ValueError(
            f"cannot grade the bounds {low_percent} and {high_percent}: not finite"
        )
    reach = max(abs(low_percent), abs(high_percent))
    if reach <= TIGHT_PERCENT:
        return "tight"
    if reach <= BOUNDED_PERCENT:
        return "bounded"
    return "uninformative"


def _check_denominator(contrast: Contrast) -> None:
    """A mean over other rows than the fit's own is no denominator for the fit."""
    name = f"{contrast.outcome} {contrast.driver} {contrast.series}"
    if contrast.mean_abs is None or contrast.mean_abs <= 0:
        raise ValueError(f"{name} has no positive mean absolute revision")
    if not math.isfinite(contrast.mean_abs):
        raise ValueError(f"{name} has a mean absolute revision that is not finite")
    if contrast.mean_n != contrast.fit_n:
        raise ValueError(
            f"{name} takes its mean over {contrast.mean_n} rows "
            f"but its fit uses {contrast.fit_n}"
        )
    if contrast.mean_clusters != contrast.fit_clusters:
        raise ValueError(
            f"{name} takes its mean over {contrast.mean_clusters} clusters "
            f"but its fit uses {contrast.fit_clusters}"
        )


def headline_rows(contrasts: list[Contrast]) -> list[HeadlineRow]:
    """Grade each contrast; refuse a row whose mean is not over its fit's own sample."""
    rows = []
    for contrast in contrasts:
        if not (math.isfinite(contrast.low) and math.isfinite(contrast.high)):
            raise ValueError(
                f"{contrast.outcome} {contrast.driver} {contrast.series} "
                "has an interval bound that is not finite"
            )
        if contrast.unit != "ratio":
            _check_denominator(contrast)
        low, high = relative_interval(contrast)
        rows.append(
            HeadlineRow(
                **vars(contrast),
                low_percent=low,
                high_percent=high,
                tier=grade(low, high),
                excludes_zero=low > 0 or high < 0,
            )
        )
    return rows


def _digits(unit: str) -> int:
    if unit not in UNIT_DIGITS:
        raise ValueError(f"no print precision for the unit {unit!r}")
    return UNIT_DIGITS[unit]


def _interval(low: float, high: float, digits: int) -> dict:
    return {"kind": "interval", "low": low, "high": high, "digits": digits}


def _table_row(row: HeadlineRow) -> list:
    digits = _digits(row.unit)
    mean = (
        "n/a"
        if row.mean_abs is None
        else {"kind": "number", "value": row.mean_abs, "digits": digits}
    )
    return [
        row.outcome,
        row.driver,
        row.contrast,
        row.series,
        row.sample,
        row.unit,
        _interval(row.low, row.high, digits),
        mean,
        _interval(row.low_percent, row.high_percent, PERCENT_DIGITS),
        "yes" if row.excludes_zero else "no",
        row.tier,
    ]


def _table(rows: list[HeadlineRow]) -> dict:
    return {
        "kind": "table",
        "header": TABLE_HEADER,
        "align": TABLE_ALIGN,
        "rows": [_table_row(row) for row in rows],
    }


def _joined(items: list[str]) -> str:
    """Items in a plain list: none, one, `a and b`, or `a, b and c`."""
    if not items:
        return NO_ROWS
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def _word(count: int) -> str:
    return NUMBER_WORDS[count] if count < len(NUMBER_WORDS) else str(count)


def tier_summary(tiers: list[str]) -> str:
    """The tiers of one outcome's rows in words, such as `two tight and two bounded rows`."""
    parts = [f"{_word(tiers.count(tier))} {tier}" for tier in TIERS if tier in tiers]
    return f"{_joined(parts)} {'row' if len(tiers) == 1 else 'rows'}"


def _outcome_slug(outcome: str) -> str:
    return outcome.lower().replace(" ", "-")


def _outcomes(rows: list[HeadlineRow]) -> list[str]:
    return list(dict.fromkeys(row.outcome for row in rows))


def tier_definitions() -> str:
    tight, bounded = f"{TIGHT_PERCENT:g}", f"{BOUNDED_PERCENT:g}"
    return (
        f"A row is tight when both ends of its interval lie within ±{tight}% "
        "of the mean absolute revision of its own series. "
        "For the scale model's ratio rows, the percent is the distance from a ratio of one. "
        f"It is bounded when both ends lie within ±{bounded}%. "
        f"It is uninformative when either end lies beyond ±{bounded}%. "
        "A bound exactly at a cut counts as inside it. "
        "A tight row also counts as bounded."
    )


def _count(value: int) -> dict:
    return {"kind": "count", "value": value}


def _cut(percent: float) -> dict:
    return {"kind": "percent", "value": percent / 100, "digits": 0, "scale": 100}


def headline_entries(rows: list[HeadlineRow]) -> dict[str, dict]:
    """The table, the counts, the lists and the tier text. Tier words appear only here."""
    tiers = [row.tier for row in rows]
    uninformative = list(
        dict.fromkeys(
            f"{row.driver} ({row.outcome})"
            for row in rows
            if row.tier == "uninformative"
        )
    )
    excluding = [
        f"{row.outcome} {row.driver} ({row.series})"
        for row in rows
        if row.excludes_zero
    ]
    uninformative_rows = [
        f"{row.outcome} {row.driver} ({row.series})"
        for row in rows
        if row.tier == "uninformative"
    ]
    entries: dict[str, dict] = {
        "headline-table": _table(rows),
        "headline-table-note": {"kind": "text", "value": LEFT_OUT_NOTE},
        "headline-row-count": _count(len(rows)),
        "headline-bounded-count": _count(tiers.count("tight") + tiers.count("bounded")),
        "headline-tight-count": _count(tiers.count("tight")),
        "headline-excluding-zero-count": _count(len(excluding)),
        "headline-uninformative-drivers": {
            "kind": "text",
            "value": _joined(uninformative),
        },
        "headline-uninformative-rows": {
            "kind": "text",
            "value": _joined(uninformative_rows),
        },
        "headline-excluding-zero-rows": {"kind": "text", "value": _joined(excluding)},
        "tier-definitions": {"kind": "text", "value": tier_definitions()},
        "headline-tight-cut": _cut(TIGHT_PERCENT),
        "headline-bounded-cut": _cut(BOUNDED_PERCENT),
    }
    for outcome in _outcomes(rows):
        own = [row.tier for row in rows if row.outcome == outcome]
        entries[f"{_outcome_slug(outcome)}-tiers"] = {
            "kind": "text",
            "value": tier_summary(own),
        }
    return entries
