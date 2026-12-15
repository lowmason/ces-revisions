"""The paper's inputs and the figures that each stage's own code gives for them."""

import json
import math
import re
from dataclasses import asdict, dataclass
from pathlib import Path

import polars as pl

from ces_revisions import birth_death_benchmark as bd
from ces_revisions import funding_staffing as stage4
from ces_revisions import funding_staffing_long as stage11
from ces_revisions import sample_coverage as sc
from ces_revisions.annual.funding_tables import (
    FUNDING_TABLE,
    read_funding_table,
    read_gdpdef,
)
from ces_revisions.annual.funding_tables_long import (
    LONG_TABLE,
    read_long_table,
    read_ophnfb,
)
from ces_revisions.collection_window import (
    CONFIDENCE,
    CONTRAST_DAYS,
    absolute_revisions,
    days_regression,
)
from ces_revisions.first_closing import (
    MAIN,
    RATE_CONTRAST_POINTS,
    WINDOW_CONTRAST_DAYS,
    month_sample,
    rate_regression,
    revision_regression,
    revision_sample,
    window_regressions,
)
from ces_revisions.scale_model.model import DEFAULT_PRIORS
from ces_revisions.seasonal_share import seasonal_shares

VINTAGE_BUILD = "scripts/vintage_sources.py build"
ANNUAL_BUILD = "scripts/annual_sources.py build"
VINTAGE_FILES = (
    "panel",
    "collection_days",
    "collection_rates",
    "stage_changes",
    "accounting_decomposition",
)
ANNUAL_FILES = ("birth_death", "benchmarks", "sample_panel")
NEWS_SHARES = "docs/runs/stage-6/news-shares.json"
SCALE_MODEL = "docs/runs/stage-1-scale-model"
REVIEW = "docs/ces-revisions-review.md"
ANNUAL_RAW = "data/annual/raw"

# Series directories of the scale model and their names in sensitivity.json.
SCALE_SERIES = {
    "nsa-f_s": ("NSA", "F_S"),
    "nsa-f_t": ("NSA", "F_T"),
    "sa-f_s": ("SA", "F_S"),
    "sa-f_t": ("SA", "F_T"),
}
# The scale model's beta is per business day, and a contrast covers CONTRAST_DAYS of them.
BASE_DAYS = 12
# The first-closing contrast of O3a starts at 8 business days (spec, O3a).
FIRST_CLOSING_BASE_DAYS = 8
KEPT_PRIOR = f"{DEFAULT_PRIORS.beta_sd}"
LEVEL = int(CONFIDENCE * 100)
# The O9 share columns and their names in entries.
SHARE_COLUMNS = {
    "share_ratio": "ratio",
    "share_adjustment": "adjustment",
    "share_nsa": "nsa",
}
TOTAL_NONFARM_SECTOR = "00"
# The vintage files that the funding readers open, found by glob under data/annual/raw.
ALFRED_VINTAGES = ("alfred/gdpdef-*.csv", "alfred/ophnfb-*.csv")
# Stage 4 states its FTE covariate in hundreds, so one unit of its contrast is 100 FTE.
FTE_CONTRAST = 100
# O12 contrasts are hundredths of a percentage point, so they print to three places.
O12_DIGITS = 3
# O14 drivers: each covariate's name carries its own years, so no RSE regime is spliced.
O14_DRIVERS = {
    "coverage": "Sample coverage",
    "rse_level": "RSE, level ({}–{})".format(*sc.COVARIATE_YEARS["rse_level"]),
    "rse_change": "RSE, one-month change ({}–{})".format(
        *sc.COVARIATE_YEARS["rse_change"]
    ),
}
O14_DIGITS = 3
O11_DRIVERS = {"budget": "Real budget authority", "fte": "Actual FTE"}
O12_DRIVERS = {
    "budget": "Real budget authority",
    "general_fund": "Real general-fund budget authority",
    "fte": "Actual direct FTE",
    "fte_adjusted": "Productivity-adjusted FTE",
}


@dataclass(frozen=True)
class PaperInputs:
    panel: pl.DataFrame
    collection_days: pl.DataFrame
    collection_rates: pl.DataFrame
    stage_changes: pl.DataFrame
    accounting_decomposition: pl.DataFrame
    birth_death: pl.DataFrame
    benchmarks: pl.DataFrame
    sample_panel: pl.DataFrame
    annual_raw_dir: Path
    news_shares: dict
    scale_model_dir: Path
    review_text: str


@dataclass(frozen=True)
class Contrast:
    outcome: str
    driver: str
    contrast: str
    series: str
    sample: str
    low: float
    high: float
    unit: str
    mean_abs: float | None
    mean_n: int | None
    fit_n: int | None
    mean_clusters: int | None
    fit_clusters: int | None


@dataclass(frozen=True)
class OutcomeFigures:
    entries: dict[str, dict]
    contrasts: list[Contrast]


def _vintage_path(root: Path, name: str) -> Path:
    return root / "data" / "panel" / f"{name}.parquet"


def _annual_path(root: Path, name: str) -> Path:
    return root / "data" / "annual" / "panel" / f"{name}.parquet"


def _scale_files(root: Path) -> list[Path]:
    base = root / SCALE_MODEL
    return [base / "sensitivity.json"] + [
        base / series / name
        for series in SCALE_SERIES
        for name in ("summary.csv", f"fit-beta{KEPT_PRIOR}.json")
    ]


def _funding_files(root: Path) -> list[Path]:
    """The keyed funding tables and ALFRED vintages that `funding_figures` reads."""
    base = root / ANNUAL_RAW
    return [
        base / FUNDING_TABLE,
        base / LONG_TABLE,
        *(path for pattern in ALFRED_VINTAGES for path in sorted(base.glob(pattern))),
    ]


def input_paths(root: Path) -> list[Path]:
    """Every file `load_inputs` reads."""
    return [
        *_funding_files(root),
        *(_vintage_path(root, name) for name in VINTAGE_FILES),
        *(_annual_path(root, name) for name in ANNUAL_FILES),
        root / NEWS_SHARES,
        root / REVIEW,
        *_scale_files(root),
    ]


def _require(path: Path, root: Path, build: str | None) -> Path:
    if not path.is_file():
        hint = f"; run `uv run python {build}`" if build else ""
        raise FileNotFoundError(f"{path.relative_to(root).as_posix()} is missing{hint}")
    return path


def load_inputs(root: Path) -> PaperInputs:
    """Read the built panels and the committed files under `root`."""
    vintage = {
        name: pl.read_parquet(_require(_vintage_path(root, name), root, VINTAGE_BUILD))
        for name in VINTAGE_FILES
    }
    annual = {
        name: pl.read_parquet(_require(_annual_path(root, name), root, ANNUAL_BUILD))
        for name in ANNUAL_FILES
    }
    for path in (*_scale_files(root), root / NEWS_SHARES, root / REVIEW):
        _require(path, root, None)
    for pattern in ALFRED_VINTAGES:
        if not list((root / ANNUAL_RAW).glob(pattern)):
            raise FileNotFoundError(f"{ANNUAL_RAW}/{pattern} matches no file")
    for path in _funding_files(root):
        _require(path, root, None)
    return PaperInputs(
        **vintage,
        **annual,
        annual_raw_dir=root / ANNUAL_RAW,
        news_shares=json.loads((root / NEWS_SHARES).read_text()),
        scale_model_dir=root / SCALE_MODEL,
        review_text=(root / REVIEW).read_text(),
    )


def _slug(status: str, stage: str) -> str:
    return f"{status}-{stage}".lower().replace("_", "-")


def _label(status: str, stage: str) -> str:
    return f"{status} {stage.replace('_', '→')}"


def _interval(low: float, high: float, digits: int) -> dict:
    return {
        "kind": "interval",
        "low": low,
        "high": high,
        "digits": digits,
        "level": CONFIDENCE,
    }


def o1_figures(inputs: PaperInputs) -> OutcomeFigures:
    """The collection-window figures of the four O1 series."""
    revisions = absolute_revisions(inputs.panel, inputs.collection_days)
    controlled = days_regression(revisions, interval_control=True)
    plain = days_regression(revisions)
    main = revisions.filter(pl.col("period") == "main")
    entries: dict[str, dict] = {
        "o1-contrast-days": {"kind": "count", "value": CONTRAST_DAYS},
        "o1-confidence": {
            "kind": "percent",
            "value": CONFIDENCE,
            "digits": 0,
            "scale": 100,
        },
    }
    contrasts = []
    for fit, bare in zip(
        controlled.iter_rows(named=True), plain.iter_rows(named=True), strict=True
    ):
        status, stage = fit["seasonal_status"], fit["transition"]
        rows = main.filter(
            (pl.col("seasonal_status") == status) & (pl.col("transition") == stage)
        )
        mean_abs = rows["absolute_revision"].mean()
        slug = f"o1-{_slug(status, stage)}"
        entries |= {
            f"{slug}-mean": {"kind": "number", "value": mean_abs, "digits": 1},
            f"{slug}-interval": _interval(fit["contrast_low"], fit["contrast_high"], 1),
            f"{slug}-interval-no-control": _interval(
                bare["contrast_low"], bare["contrast_high"], 1
            ),
            f"{slug}-n": {"kind": "count", "value": fit["n"]},
            f"{slug}-clusters": {"kind": "count", "value": fit["clusters"]},
        }
        years = rows["reference_month"].dt.year()
        contrasts.append(
            Contrast(
                outcome="O1",
                driver="Collection window",
                contrast=f"{BASE_DAYS} → {BASE_DAYS + CONTRAST_DAYS} business days",
                series=_label(status, stage),
                sample=f"{years.min()}–{years.max()}, main period",
                low=fit["contrast_low"],
                high=fit["contrast_high"],
                unit="thousands",
                mean_abs=mean_abs,
                mean_n=rows.height,
                fit_n=fit["n"],
                mean_clusters=years.n_unique(),
                fit_clusters=fit["clusters"],
            )
        )
    return OutcomeFigures(entries, contrasts)


def scale_model_figures(inputs: PaperInputs) -> OutcomeFigures:
    """The scale-ratio point and 95% interval of each series, at the prior that was kept."""
    sensitivity = json.loads((inputs.scale_model_dir / "sensitivity.json").read_text())
    entries: dict[str, dict] = {}
    contrasts = []
    for directory, (status, stage) in SCALE_SERIES.items():
        key = f"{status}:{stage}"
        if not sensitivity[key]["passed"]:
            raise ValueError(f"the scale model's sensitivity check failed for {key}")
        base = inputs.scale_model_dir / directory
        summary = pl.read_csv(base / "summary.csv").rename({"": "parameter"})
        point = summary.filter(pl.col("parameter") == "scale_ratio")["mean"][0]
        fit = json.loads((base / f"fit-beta{KEPT_PRIOR}.json").read_text())
        low, high = (
            math.exp(CONTRAST_DAYS * end) for end in fit["estimates"]["beta"]["eti95"]
        )
        slug = f"o1-scale-{_slug(status, stage)}"
        entries |= {
            f"{slug}-point": {"kind": "number", "value": point, "digits": 2},
            f"{slug}-interval": _interval(low, high, 2),
        }
        contrasts.append(
            Contrast(
                outcome="O1 scale model",
                driver="Collection window",
                contrast=f"{BASE_DAYS} → {BASE_DAYS + CONTRAST_DAYS} business days",
                series=_label(status, stage),
                sample=f"{fit['first_month'][:4]} on",
                low=low,
                high=high,
                unit="ratio",
                mean_abs=None,
                mean_n=None,
                fit_n=None,
                mean_clusters=None,
                fit_clusters=None,
            )
        )
    return OutcomeFigures(entries, contrasts)


def _revision_contrast(
    outcome: str,
    driver: str,
    contrast: str,
    rows: pl.DataFrame,
    fit: dict,
) -> Contrast:
    """One row of the headline table: the fit's interval beside its own sample's mean."""
    status, stage = fit["seasonal_status"], fit["transition"]
    years = rows["reference_month"].dt.year()
    return Contrast(
        outcome=outcome,
        driver=driver,
        contrast=contrast,
        series=_label(status, stage),
        sample=f"{years.min()}–{years.max()}, main period",
        low=fit["contrast_low"],
        high=fit["contrast_high"],
        unit="thousands",
        mean_abs=rows["absolute_revision"].mean(),
        mean_n=rows.height,
        fit_n=fit["n"],
        mean_clusters=years.n_unique(),
        fit_clusters=fit["clusters"],
    )


def collection_chain_figures(inputs: PaperInputs) -> OutcomeFigures:
    """O3a, O3b and O4: C1 on the window, the revision on C1, and the revision on the window."""
    months = month_sample(inputs.collection_days, inputs.collection_rates)
    revisions = revision_sample(
        absolute_revisions(inputs.panel, inputs.collection_days), months
    )
    main_months = months.filter(pl.col("period") == MAIN)
    main = revisions.filter(pl.col("period") == MAIN)
    rate = rate_regression(months).row(0, named=True)
    entries: dict[str, dict] = {
        "o3a-contrast-days": {"kind": "count", "value": WINDOW_CONTRAST_DAYS},
        "o3a-base-days": {"kind": "count", "value": FIRST_CLOSING_BASE_DAYS},
        "o3a-top-days": {
            "kind": "count",
            "value": FIRST_CLOSING_BASE_DAYS + WINDOW_CONTRAST_DAYS,
        },
        "o3a-slope": {"kind": "number", "value": rate["coefficient"], "digits": 2},
        "o3a-slope-se": {"kind": "number", "value": rate["se"], "digits": 2},
        "o3a-c1-interval": _interval(rate["contrast_low"], rate["contrast_high"], 1),
        "o3a-c1-mean": {
            "kind": "number",
            "value": main_months["c1"].mean(),
            "digits": 1,
        },
        "o3a-n": {"kind": "count", "value": rate["n"]},
        "o3a-clusters": {"kind": "count", "value": rate["clusters"]},
        "o3b-contrast-points": {"kind": "count", "value": RATE_CONTRAST_POINTS},
        "o4-contrast-days": {"kind": "count", "value": WINDOW_CONTRAST_DAYS},
    }
    rate_contrast = f"{RATE_CONTRAST_POINTS} more points of C1"
    window_contrast = f"{WINDOW_CONTRAST_DAYS} more days to first closing"

    def rows_of(fit: dict) -> pl.DataFrame:
        return main.filter(
            (pl.col("seasonal_status") == fit["seasonal_status"])
            & (pl.col("transition") == fit["transition"])
        )

    contrasts = []
    for fit in revision_regression(revisions).iter_rows(named=True):
        slug = _slug(fit["seasonal_status"], fit["transition"])
        entries[f"o3b-{slug}-interval"] = _interval(
            fit["contrast_low"], fit["contrast_high"], 1
        )
        contrasts.append(
            _revision_contrast(
                "O3b", "First-closing collection rate", rate_contrast, rows_of(fit), fit
            )
        )
    windows = []
    for fit in window_regressions(revisions).iter_rows(named=True):
        slug = _slug(fit["seasonal_status"], fit["transition"])
        if fit["window"] == "first_closing_days":
            entries[f"o4-{slug}-w-interval"] = _interval(
                fit["contrast_low"], fit["contrast_high"], 1
            )
            windows.append(
                _revision_contrast(
                    "O4", "Window to first closing", window_contrast, rows_of(fit), fit
                )
            )
        else:
            entries[f"o4-{slug}-d-interval"] = _interval(
                fit["contrast_low"], fit["contrast_high"], 1
            )
    return OutcomeFigures(entries, contrasts + windows)


def news_share_figures(inputs: PaperInputs) -> OutcomeFigures:
    """The O5 news shares of the first print: median and interval, at the stage's own level."""
    level = inputs.news_shares["interval_prob"]
    entries: dict[str, dict] = {
        "o5-level": {"kind": "percent", "value": level, "digits": 0, "scale": 100}
    }
    for column in ("share_s", "share_t"):
        share = inputs.news_shares[column]
        slug = f"o5-{column.replace('_', '-')}"
        entries[f"{slug}-median"] = {
            "kind": "number",
            "value": share["median"],
            "digits": 3,
        }
        entries[f"{slug}-interval"] = {
            "kind": "interval",
            "low": share["lower"],
            "high": share["upper"],
            "digits": 3,
            "level": level,
        }
    return OutcomeFigures(entries, [])


def seasonal_share_figures(inputs: PaperInputs) -> OutcomeFigures:
    """The O9 medians of the supersector adjustment shares, and the counts outside [0, 1].

    The medians cover supersector rows (sector other than total nonfarm), one for each
    transition and regime that has such rows. The counts cover every row, as the stage's
    bounds table does. No share is clipped.
    """
    shares = seasonal_shares(inputs.accounting_decomposition)
    supersectors = shares.filter(pl.col("sector") != TOTAL_NONFARM_SECTOR)
    entries: dict[str, dict] = {"o9-rows": {"kind": "count", "value": shares.height}}
    for (transition, regime), group in supersectors.group_by(
        ["transition", "regime"], maintain_order=True
    ):
        name = f"{transition}-{regime}".lower().replace("_", "-")
        entries[f"o9-share-adjustment-median-{name}"] = {
            "kind": "number",
            "value": group["share_adjustment"].median(),
            "digits": 2,
        }
    for column, label in SHARE_COLUMNS.items():
        values = shares[column]
        entries[f"o9-share-{label}-below-0"] = {
            "kind": "count",
            "value": int((values < 0).sum()),
        }
        entries[f"o9-share-{label}-above-1"] = {
            "kind": "count",
            "value": int((values > 1).sum()),
        }
    return OutcomeFigures(entries, [])


def _fit_sample(fits: pl.DataFrame, keys: dict) -> tuple[int, int]:
    """The n and clusters that every fit of `keys` shares, or an error when they differ."""
    own = fits.filter(*(pl.col(key) == value for key, value in keys.items()))
    sizes = own.select("n", "clusters").unique()
    if sizes.height != 1:
        raise ValueError(f"the fits of {keys} do not share one sample")
    return sizes["n"][0], sizes["clusters"][0]


def _excluding_zero(fits: pl.DataFrame) -> int:
    """How many fits have an interval wholly above or wholly below zero."""
    return fits.filter(
        (pl.col("contrast_low") > 0) | (pl.col("contrast_high") < 0)
    ).height


def _span_contrasts(
    outcome: str,
    drivers: dict[str, str],
    contrast_text: dict[str, str],
    unit: str,
    main: pl.DataFrame,
    fits: pl.DataFrame,
    spans: pl.DataFrame,
    column: str,
    digits: int,
) -> tuple[list[Contrast], dict[str, dict]]:
    """One contrast and one entry for each span of the no-trend and trend intervals."""
    contrasts, entries = [], {}
    for span in spans.iter_rows(named=True):
        status, stage = span["seasonal_status"], span["transition"]
        covariate = span["covariate"]
        rows = main.filter(
            (pl.col("seasonal_status") == status) & (pl.col("transition") == stage)
        )
        fit_n, fit_clusters = _fit_sample(
            fits,
            {
                "seasonal_status": status,
                "transition": stage,
                "covariate": covariate,
            },
        )
        years = rows["fiscal_year"]
        entries[
            f"{outcome.lower()}-{covariate.replace('_', '-')}-{_slug(status, stage)}-span"
        ] = _interval(span["low"], span["high"], digits)
        contrasts.append(
            Contrast(
                outcome=outcome,
                driver=drivers[covariate],
                contrast=contrast_text[covariate],
                series=_label(status, stage),
                sample=f"FY{years.min()}–FY{years.max()}, main sample",
                low=span["low"],
                high=span["high"],
                unit=unit,
                mean_abs=rows[column].mean(),
                mean_n=rows.height,
                fit_n=fit_n,
                mean_clusters=years.n_unique(),
                fit_clusters=fit_clusters,
            )
        )
    return contrasts, entries


def _fits_table(fits: pl.DataFrame, drivers: dict[str, str], digits: int) -> dict:
    """A fits table: each row's contrast and interval, with its n and clusters."""
    rows = [
        [
            _label(row["seasonal_status"], row["transition"]),
            drivers[row["covariate"]],
            row["form"].replace("_", " "),
            {"kind": "count", "value": row["n"]},
            {"kind": "count", "value": row["clusters"]},
            {"kind": "number", "value": row["contrast"], "digits": digits},
            _interval(row["contrast_low"], row["contrast_high"], digits),
        ]
        for row in fits.iter_rows(named=True)
    ]
    return {
        "kind": "table",
        "header": [
            "Series",
            "Driver",
            "Form",
            "n",
            "Clusters",
            "Contrast",
            "95% interval",
        ],
        "align": "lllrrrr",
        "rows": rows,
    }


def _bridge_table(bridge: pl.DataFrame) -> dict:
    rows = [
        [
            _label(row["seasonal_status"], row["transition"]),
            row["covariate"],
            row["form"].replace("_", " "),
            _interval(row["contrast_low"], row["contrast_high"], O12_DIGITS),
            row["o11_label"],
            _interval(row["o11_contrast_low"], row["o11_contrast_high"], 1),
        ]
        for row in bridge.iter_rows(named=True)
    ]
    return {
        "kind": "table",
        "header": [
            "Series",
            "Covariate",
            "Form",
            "O12 interval (percentage points)",
            "O11 contrast",
            "O11 interval (thousands)",
        ],
        "align": "lllrlr",
        "rows": rows,
    }


def funding_figures(inputs: PaperInputs) -> OutcomeFigures:
    """The O11 and O12 fits, spans and contrasts, called as the stages' `report` commands do."""
    raw = inputs.annual_raw_dir
    days = inputs.collection_days
    revisions = absolute_revisions(inputs.panel, days)
    keyed = read_funding_table(raw)
    long = read_long_table(raw)
    _, gdpdef = read_gdpdef(raw)
    _, ophnfb = read_ophnfb(raw)

    o11_sample = stage4.revision_sample(revisions, days)
    o11_covs = stage4.covariates(keyed, stage4.fiscal_year_deflator(gdpdef))
    o11_fits = stage4.funding_fits(o11_sample, o11_covs)
    o11_main = o11_sample.filter(pl.col("sample") == MAIN)

    levels = stage11.latest_levels(inputs.panel)
    o12_sample = stage11.revision_sample(revisions, days, levels)
    o12_covs = stage11.covariates(long, keyed, gdpdef, ophnfb)
    o12_fits = stage11.fits(o12_sample, o12_covs)
    o12_bridge = stage11.bridge(o12_sample, o12_covs, o11_fits)
    o12_main = o12_sample.filter(
        (pl.col("sample") == MAIN)
        & pl.col("fiscal_year").is_between(stage11.FIRST_YEAR, stage11.LAST_FIT_YEAR)
    )

    shrink = 1 - math.exp(stage11.CONTRAST_FACTOR)
    percent = {"kind": "percent", "value": shrink, "digits": 0, "scale": 100}
    budget_text = f"{round(shrink * 100)}% less"
    o11_text = {
        "budget": f"{budget_text} real budget authority",
        "fte": f"{FTE_CONTRAST} fewer actual FTE",
    }
    o12_text = {
        covariate: f"{budget_text} {name[0].lower()}{name[1:]}"
        for covariate, name in O12_DRIVERS.items()
    }
    o11_contrasts, o11_spans = _span_contrasts(
        "O11",
        O11_DRIVERS,
        o11_text,
        "thousands",
        o11_main,
        o11_fits,
        stage4.ruled_out(o11_fits),
        "absolute_revision",
        1,
    )
    o12_contrasts, o12_spans = _span_contrasts(
        "O12",
        O12_DRIVERS,
        o12_text,
        "percentage points",
        o12_main,
        o12_fits,
        stage11.ruled_out(o12_fits),
        "revision_percent",
        O12_DIGITS,
    )
    excluding_zero = _excluding_zero(o12_fits)
    entries: dict[str, dict] = {
        "o11-budget-contrast-percent": percent,
        "o11-fte-contrast-count": {"kind": "count", "value": FTE_CONTRAST},
        "o11-fit-count": {"kind": "count", "value": o11_fits.height},
        "o11-fits": _fits_table(o11_fits, O11_DRIVERS, 1),
        "o12-contrast-percent": percent,
        "o12-first-year": {"kind": "text", "value": f"FY{stage11.FIRST_YEAR}"},
        "o12-last-year": {"kind": "text", "value": f"FY{stage11.LAST_FIT_YEAR}"},
        "o12-bridge-first-year": {
            "kind": "text",
            "value": f"FY{stage11.BRIDGE_FIRST_YEAR}",
        },
        "o12-fit-count": {"kind": "count", "value": o12_fits.height},
        "o12-bridge-count": {"kind": "count", "value": o12_bridge.height},
        "o12-excluding-zero-count": {"kind": "count", "value": excluding_zero},
        "o12-fits": _fits_table(o12_fits, O12_DRIVERS, O12_DIGITS),
        "o12-bridge": _bridge_table(o12_bridge),
        **o11_spans,
        **o12_spans,
    }
    return OutcomeFigures(entries, o11_contrasts + o12_contrasts)


def _unit_entry(value: float) -> dict:
    """A contrast size as a figure, printed with as many places as it has."""
    digits = 0 if float(value).is_integer() else len(f"{value}".split(".")[1])
    return {"kind": "number", "value": value, "digits": digits}


def birth_death_figures(inputs: PaperInputs) -> OutcomeFigures:
    """O13: the total-private slope and variance split, and the supersector proxy fits.

    The total-private slope is near 1 by accounting, so it is an entry and no contrast.
    The one contrast is the proxy's primary fit (with year effects), whose denominator is
    the mean absolute revision over every row of the proxy sample.
    """
    in_force = bd.forecasts_in_force(inputs.birth_death)
    total = bd.total_private_sample(inputs.birth_death, inputs.benchmarks, in_force)
    proxy = bd.proxy_sample(in_force, inputs.benchmarks)
    private = bd.fit_total_private(total)
    decomposition = bd.variance_decomposition(total)
    entries: dict[str, dict] = {
        "o13-total-private-slope": {
            "kind": "number",
            "value": private.slope,
            "digits": 2,
        },
        "o13-total-private-interval": _interval(private.low, private.high, 2),
        "o13-total-private-n": {"kind": "count", "value": private.n},
        "o13-total-private-r-squared": {
            "kind": "number",
            "value": private.r_squared,
            "digits": 2,
        },
        "o13-forecast-unit": _unit_entry(bd.FORECAST_UNIT),
    }
    names = ("revision", "error", "remainder", "covariance")
    for name, row in zip(names, decomposition.iter_rows(named=True), strict=True):
        entries[f"o13-variance-{name}"] = {
            "kind": "number",
            "value": row["value"],
            "digits": 0,
        }
        entries[f"o13-variance-{name}-share"] = {
            "kind": "number",
            "value": row["share"],
            "digits": 2,
        }
    fits = {
        label: bd.fit_proxy(proxy, year_effects=year_effects)
        for label, year_effects in (("primary", True), ("secondary", False))
    }
    for label, fit in fits.items():
        prefix = f"o13-proxy-{label}"
        entries |= {
            f"{prefix}-theta": {"kind": "number", "value": fit.slope, "digits": 2},
            f"{prefix}-interval": _interval(fit.low, fit.high, 2),
            f"{prefix}-n": {"kind": "count", "value": fit.n},
            f"{prefix}-clusters": {"kind": "count", "value": fit.clusters},
        }
    primary = fits["primary"]
    years = proxy["benchmark_year"]
    contrast = Contrast(
        outcome="O13",
        driver="Birth–death forecast size",
        contrast=f"{bd.FORECAST_UNIT:g} thousand more forecast",
        series="Supersectors",
        sample=f"{years.min()}–{years.max()}",
        low=primary.low,
        high=primary.high,
        unit="thousands",
        mean_abs=proxy["revision"].abs().mean(),
        mean_n=proxy.height,
        fit_n=primary.n,
        mean_clusters=years.n_unique(),
        fit_clusters=primary.clusters,
    )
    return OutcomeFigures(entries, [contrast])


def _coverage_fits_table(fits: pl.DataFrame, reading: str) -> dict:
    """The 24 fits of one reading, each in the stage's own direction and unit."""
    rows = []
    for fit in fits.filter(pl.col("reading") == reading).iter_rows(named=True):
        covariate = fit["covariate"]
        unit = f"{sc.CONTRAST_UNIT[covariate]:g} points more"
        rows.append(
            [
                _label(fit["seasonal_status"], fit["transition"]),
                f"{O14_DRIVERS[covariate]} (per {unit})",
                fit["form"],
                {"kind": "count", "value": fit["n"]},
                {"kind": "count", "value": fit["clusters"]},
                {"kind": "number", "value": fit["contrast"], "digits": O14_DIGITS},
                _interval(fit["low"], fit["high"], O14_DIGITS),
            ]
        )
    return {
        "kind": "table",
        "header": [
            "Series",
            "Covariate",
            "Form",
            "n",
            "Clusters",
            "Contrast",
            "95% interval",
        ],
        "align": "lllrrrr",
        "rows": rows,
    }


def sample_coverage_figures(inputs: PaperInputs) -> OutcomeFigures:
    """O14: the within-sector spans as contrasts, and both readings' fits as tables.

    Coverage is written for less coverage, so its span is turned. The across-sector
    fits are secondary and enter the appendix tables only.
    """
    panel = inputs.panel.filter(
        pl.col("source") == "cesvinall",
        pl.col("measure") == "level",
        pl.col("release_stage") == "F",
    )
    sample = sc.revision_sample(inputs.stage_changes, panel, inputs.collection_days)
    covariates = sc.covariates(inputs.sample_panel)
    fits = sc.association_fits(sample, covariates)
    spans = sc.ruled_out(fits)
    entries: dict[str, dict] = {
        "o14-within-fit-count": {
            "kind": "count",
            "value": fits.filter(pl.col("reading") == "within").height,
        },
        "o14-across-fit-count": {
            "kind": "count",
            "value": fits.filter(pl.col("reading") == "across").height,
        },
        "o14-within-fits": _coverage_fits_table(fits, "within"),
        "o14-across-fits": _coverage_fits_table(fits, "across"),
    }
    contrasts = []
    for covariate in sc.COVARIATES:
        unit = sc.CONTRAST_UNIT[covariate]
        slug = covariate.replace("_", "-")
        entries[f"o14-{slug}-unit"] = _unit_entry(unit)
        frame = sc.fit_frame(sample, covariates, covariate)
        regime = {
            "coverage": "",
            "rse_level": " (level)",
            "rse_change": " (one-month change)",
        }[covariate]
        text = (
            f"{unit:g} points less coverage"
            if covariate == "coverage"
            else f"{unit:g} points more RSE{regime}"
        )
        for span in spans.filter(pl.col("covariate") == covariate).iter_rows(
            named=True
        ):
            status, stage = span["seasonal_status"], span["transition"]
            rows = frame.filter(
                (pl.col("seasonal_status") == status) & (pl.col("transition") == stage)
            )
            keys = {
                "seasonal_status": status,
                "transition": stage,
                "covariate": covariate,
                "reading": "within",
            }
            fit_n, fit_clusters = _fit_sample(fits, keys)
            low, high = span["low"], span["high"]
            if covariate == "coverage":
                low, high = -high, -low
            entries[f"o14-{slug}-{_slug(status, stage)}-span"] = _interval(
                low, high, O14_DIGITS
            )
            years = rows["benchmark_year"]
            contrasts.append(
                Contrast(
                    outcome="O14",
                    driver=O14_DRIVERS[covariate],
                    contrast=text,
                    series=_label(status, stage),
                    sample=f"benchmark years {years.min()}–{years.max()}, main sample",
                    low=low,
                    high=high,
                    unit="percentage points",
                    mean_abs=rows["revision"].mean(),
                    mean_n=rows.height,
                    fit_n=fit_n,
                    mean_clusters=years.n_unique(),
                    fit_clusters=fit_clusters,
                )
            )
    return OutcomeFigures(entries, contrasts)


REVIEW_FINDINGS_LINK = "../specs/findings/"
REVIEW_BIBLIOGRAPHY_GROUPS = (
    "Peer-reviewed",
    "Agency documentation",
    "Grey literature",
)
_REVIEW_FENCE = re.compile(r"(?ms)^```.*?^```[ \t]*$")
_REVIEW_HEADING = re.compile(r"^(#{1,6}) (.+?)\s*$")


def _review_section(lines: list[str], title: str, level: int) -> list[str]:
    """The lines under heading `title` at `level`, up to the next heading at that level or above."""
    marker = f"{'#' * level} {title}"
    if marker not in lines:
        raise ValueError(f"the review has no heading {marker!r}")
    start = lines.index(marker) + 1
    end = next(
        (
            index
            for index in range(start, len(lines))
            if (match := _REVIEW_HEADING.match(lines[index]))
            and len(match.group(1)) <= level
        ),
        len(lines),
    )
    return lines[start:end]


def _review_table_rows(lines: list[str]) -> list[str]:
    """The body rows of the one pipe table in `lines`, after its header and separator."""
    tables, block = [], []
    for line in [*lines, ""]:
        if line.lstrip().startswith("|"):
            block.append(line)
            continue
        if len(block) >= 2:
            tables.append(block[2:])
        block = []
    if len(tables) != 1:
        raise ValueError(
            f"the gap table section holds {len(tables)} tables, not one table"
        )
    return tables[0]


def review_figures(inputs: PaperInputs) -> OutcomeFigures:
    """O15: the review's gap-table rows, the rows with project findings, and the bibliography entries.

    Fenced blocks are blanked line for line first, so nothing inside one counts.
    """
    text = _REVIEW_FENCE.sub(
        lambda match: "\n" * match.group(0).count("\n"), inputs.review_text
    )
    lines = text.splitlines()
    rows = _review_table_rows(_review_section(lines, "Gap table", 2))
    bibliography = _review_section(lines, "Annotated bibliography", 2)
    entries = [
        line
        for group in REVIEW_BIBLIOGRAPHY_GROUPS
        for line in _review_section(bibliography, group, 3)
        if line.startswith("- ")
    ]
    return OutcomeFigures(
        {
            "o15-gap-rows": {"kind": "count", "value": len(rows)},
            "o15-gap-rows-with-findings": {
                "kind": "count",
                "value": sum(REVIEW_FINDINGS_LINK in row for row in rows),
            },
            "o15-bibliography-entries": {"kind": "count", "value": len(entries)},
        },
        [],
    )


OUTCOME_FUNCTIONS = (
    o1_figures,
    scale_model_figures,
    collection_chain_figures,
    news_share_figures,
    seasonal_share_figures,
    funding_figures,
    birth_death_figures,
    sample_coverage_figures,
    review_figures,
)


def _merge(figures: dict[str, dict], entries: dict[str, dict]) -> None:
    for name, entry in entries.items():
        if name in figures:
            raise ValueError(f"figure entry {name!r} is made twice")
        figures[name] = entry


def compute_figures(inputs: PaperInputs) -> dict:
    """Every outcome's entries and the headline entries, with the headline rows."""
    from ces_revisions.paper.headline import headline_entries, headline_rows

    figures: dict[str, dict] = {}
    contrasts: list[Contrast] = []
    for outcome in OUTCOME_FUNCTIONS:
        result = outcome(inputs)
        _merge(figures, result.entries)
        contrasts += result.contrasts
    rows = headline_rows(contrasts)
    _merge(figures, headline_entries(rows))
    return {"figures": figures, "headline": [asdict(row) for row in rows]}
