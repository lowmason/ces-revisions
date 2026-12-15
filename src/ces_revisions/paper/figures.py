"""The paper's inputs and the figures that each stage's own code gives for them."""

import json
import math
from dataclasses import dataclass
from pathlib import Path

import polars as pl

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


def input_paths(root: Path) -> list[Path]:
    """Every file `load_inputs` reads."""
    return [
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
