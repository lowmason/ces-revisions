"""Tests for the O11 fetch and promote commands of `scripts/funding_sources.py`."""

from __future__ import annotations

import csv
import json
import tempfile
from datetime import UTC, date, datetime
from pathlib import Path

import archive_inventory
import funding_sources
import pytest
from fake_https import serve_https

from ces_revisions.annual import raw

NOW = datetime(2026, 11, 18, 12, tzinfo=UTC)
PDF = b"%PDF-1.7 synthetic"
CBJ_TEXT = (
    "U.S. Department of Labor, Bureau of Labor Statistics\n"
    "   SUMMARY BUDGET AUTHORITY AND FTE BY ACTIVITY\n"
)
BRIEF_TEXT = "BUREAU OF LABOR STATISTICS\nAuthorized FTE  Actual FTE\n"
CONTACT = "someone@example.org"
BRIEF_URL = (
    "https://www.dol.gov/sites/dolgov/files/general/foia/"
    "presidential-transition-docs/bls.pdf"
)


class FakeSource:
    """Answers each URL with a PDF body and gives its text, recording each request."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, raw_dir: Path | None = None):
        # An empty raw directory by default, so the committed catalog skips nothing.
        empty = Path(tempfile.mkdtemp(prefix="o11-raw-"))
        monkeypatch.setattr(raw, "RAW_DIR", empty if raw_dir is None else raw_dir)
        self.bodies: dict[str, bytes] = {}
        self.texts: dict[str, str] = {}
        self.requests: list[tuple[str, str, object]] = []
        monkeypatch.setattr(funding_sources, "retrying_download", self.download)
        monkeypatch.setattr(funding_sources, "load_contact_email", lambda: CONTACT)
        monkeypatch.setattr(funding_sources, "pdf_to_text", self.pdf_to_text)
        monkeypatch.setattr(funding_sources.shutil, "which", lambda name: "/pdftotext")

    def download(
        self, url: str, contact: str, *, hosts=archive_inventory.is_bls_host
    ) -> tuple[bytes, str]:
        self.requests.append((url, contact, hosts))
        return self.bodies.get(url, PDF), "Wed, 01 Oct 2025 00:00:00 GMT"

    def pdf_to_text(self, pdf: Path) -> Path:
        text = pdf.with_suffix(".txt")
        default = BRIEF_TEXT if pdf.name.startswith("bls-transition") else CBJ_TEXT
        text.write_text(self.texts.get(pdf.name, default))
        return text


def _urls() -> list[str]:
    return [payload.url for payload in funding_sources.dol_payloads()]


def _provenance(staging: Path) -> list[dict[str, str]]:
    path = staging / "provenance.csv"
    if not path.exists():
        return []
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def test_dol_payloads_are_the_fifteen_cbjs_and_the_brief():
    payloads = funding_sources.dol_payloads()
    assert len(payloads) == 16
    cbjs = [payload for payload in payloads if payload.role == "budget_justification"]
    assert [payload.source_id for payload in cbjs] == [
        f"cbj-{year}" for year in (*range(2011, 2024), 2025, 2026)
    ]
    assert cbjs[0].url == (
        "https://www.dol.gov/sites/dolgov/files/general/budget/2011/CBJ-2011-V3-01.pdf"
    )
    assert cbjs[0].file == "dol/cbj-2011-v3-01.pdf"
    assert cbjs[0].source_locator == "FY2011 BLS budget justification"
    brief = payloads[-1]
    assert (brief.source_id, brief.role, brief.url, brief.file) == (
        "bls-transition-brief",
        "transition_brief",
        BRIEF_URL,
        "dol/bls-transition-brief.pdf",
    )
    assert {payload.group for payload in payloads} == {"dol"}


def test_dol_requests_carry_the_contact_to_dol_hosts_only(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    assert funding_sources.fetch_dol(NOW, tmp_path) == 0
    assert {(contact, hosts) for _, contact, hosts in source.requests} == {
        (CONTACT, archive_inventory.is_dol_host)
    }
    dol = "https://www.dol.gov/moved-from"
    bls = "https://www.bls.gov/moved"
    seen = serve_https(monkeypatch, {dol: bls})
    archive_inventory.open_url(
        dol, timeout=5, contact=CONTACT, hosts=archive_inventory.is_dol_host
    ).close()
    assert seen == [
        (dol, f"ces-revisions/0.1.0 ({CONTACT})"),
        (bls, "ces-revisions/0.1.0"),
    ]


def test_fetch_dol_needs_a_contact_before_any_request(
    monkeypatch, tmp_path: Path, capsys
):
    source = FakeSource(monkeypatch)
    monkeypatch.setattr(funding_sources, "load_contact_email", lambda: None)
    assert funding_sources.fetch_dol(NOW, tmp_path) == 1
    assert source.requests == []
    assert "BLS_CONTACT_EMAIL" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("url", "is_dol"),
    [
        ("https://www.dol.gov/x.pdf", True),
        ("https://dol.gov/", True),
        ("https://notdol.gov/", False),
        ("https://www.dol.gov.example.com/", False),
        ("https://example.com/www.dol.gov/", False),
    ],
)
def test_only_dol_gov_and_its_subdomains_are_dol_hosts(url: str, is_dol: bool):
    assert archive_inventory.is_dol_host(url) is is_dol


def test_a_contents_line_alone_fails_the_cbj_check():
    text = (
        "Bureau of Labor Statistics\n"
        "Summary Budget Authority and FTE by Activity ........ 5\n"
    )
    with pytest.raises(ValueError, match="summary table"):
        funding_sources.validate_cbj_text(text)
    funding_sources.validate_cbj_text(
        (raw.RAW_DIR / "dol" / "cbj-2024-v3-01.txt").read_text()
    )


def test_the_checks_need_the_bureau_and_fte():
    with pytest.raises(ValueError, match="Bureau of Labor Statistics"):
        funding_sources.validate_cbj_text(
            "   SUMMARY BUDGET AUTHORITY AND FTE BY ACTIVITY\n"
        )
    with pytest.raises(ValueError, match="Bureau of Labor Statistics"):
        funding_sources.validate_brief_text("Actual FTE\n")
    with pytest.raises(ValueError, match="FTE"):
        funding_sources.validate_brief_text("Bureau of Labor Statistics\n")
    funding_sources.validate_brief_text(BRIEF_TEXT)


def test_an_html_page_saved_as_a_pdf_stages_nothing(
    monkeypatch, tmp_path: Path, capsys
):
    source = FakeSource(monkeypatch)
    first = _urls()[0]
    source.bodies[first] = b"<html>error</html>"
    assert funding_sources.fetch_dol(NOW, tmp_path) == 1
    assert first in capsys.readouterr().err
    assert not any((tmp_path / "raw").rglob("*.pdf"))
    assert _provenance(tmp_path) == []


def test_a_failed_payload_stops_the_run_and_keeps_the_earlier_ones(
    monkeypatch, tmp_path: Path, capsys
):
    source = FakeSource(monkeypatch)
    urls = _urls()
    source.texts["cbj-2013-v3-01.pdf"] = "Bureau of Labor Statistics\nno table\n"
    assert funding_sources.fetch_dol(NOW, tmp_path) == 1
    assert urls[2] in capsys.readouterr().err
    assert [row["source_id"] for row in _provenance(tmp_path)] == [
        "cbj-2011",
        "cbj-2012",
    ]
    assert (tmp_path / "raw" / "dol" / "cbj-2012-v3-01.pdf").read_bytes() == PDF
    assert (tmp_path / "raw" / "dol" / "cbj-2012-v3-01.txt").exists()
    assert not (tmp_path / "raw" / "dol" / "cbj-2013-v3-01.pdf").exists()
    assert not (tmp_path / "raw" / "dol" / "cbj-2013-v3-01.txt").exists()
    assert (tmp_path / "unvouched" / "dol" / "cbj-2013-v3-01.pdf").exists()
    assert [url for url, *_ in source.requests] == urls[:3]


def test_a_rerun_fetches_only_unstaged_payloads(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    source.texts["cbj-2013-v3-01.pdf"] = "Bureau of Labor Statistics\nno table\n"
    assert funding_sources.fetch_dol(NOW, tmp_path) == 1
    del source.texts["cbj-2013-v3-01.pdf"]
    source.requests.clear()
    assert funding_sources.fetch_dol(NOW, tmp_path) == 0
    assert [url for url, *_ in source.requests] == _urls()[2:]
    rows = _provenance(tmp_path)
    assert len(rows) == 16
    assert rows[0] == {
        "group": "dol",
        "source_id": "cbj-2011",
        "role": "budget_justification",
        "url": _urls()[0],
        "file": "dol/cbj-2011-v3-01.pdf",
        "source_locator": "FY2011 BLS budget justification",
        "last_modified": "Wed, 01 Oct 2025 00:00:00 GMT",
        "fetched_at": "2026-11-18T12:00:00Z",
    }


def test_a_missing_pdftotext_stops_before_any_request(
    monkeypatch, tmp_path: Path, capsys
):
    source = FakeSource(monkeypatch)
    monkeypatch.setattr(funding_sources.shutil, "which", lambda name: None)
    assert funding_sources.fetch_dol(NOW, tmp_path) == 1
    assert "poppler" in capsys.readouterr().err
    assert source.requests == []


CATALOG_HEADER = (
    "source_id,role,benchmark_year,status,url,file,capture_timestamp,"
    "original_url,source_locator"
)
CATALOG_ROW = (
    "one,technical_notes,2025,available,https://www.bls.gov/one.htm,"
    "bls/one.htm,,,Tables 1 4 and 5"
)
OLD = "2026-09-16T14:54:07Z"


def _raw_dir(tmp_path: Path) -> Path:
    raw_dir = tmp_path / "annual-raw"
    (raw_dir / "bls").mkdir(parents=True)
    (raw_dir / "bls" / "one.htm").write_bytes(b"<html>one</html>")
    (raw_dir / raw.SOURCE_CATALOG).write_text(f"{CATALOG_HEADER}\n{CATALOG_ROW}\n")
    raw.manifest_frame(raw_dir, fetched_at=OLD).write_csv(raw_dir / raw.MANIFEST)
    return raw_dir


def _manifest(raw_dir: Path) -> dict[str, dict[str, str]]:
    with (raw_dir / raw.MANIFEST).open(newline="") as handle:
        return {row["file"]: row for row in csv.DictReader(handle)}


def _staged(monkeypatch, tmp_path: Path) -> Path:
    FakeSource(monkeypatch)
    staging = tmp_path / "staging"
    assert funding_sources.fetch_dol(datetime(2026, 11, 17, tzinfo=UTC), staging) == 0
    return staging


def test_promote_adds_files_catalog_and_manifest_rows(monkeypatch, tmp_path: Path):
    staging = _staged(monkeypatch, tmp_path)
    raw_dir = _raw_dir(tmp_path)
    before = _manifest(raw_dir)
    assert funding_sources.promote(["dol"], NOW, staging, raw_dir) == 0
    for payload in funding_sources.dol_payloads():
        assert (raw_dir / payload.file).read_bytes() == PDF
        assert (raw_dir / payload.file).with_suffix(".txt").exists()
    lines = (raw_dir / raw.SOURCE_CATALOG).read_text().splitlines()
    assert lines[:2] == [CATALOG_HEADER, CATALOG_ROW]
    assert len(lines) == 18
    assert lines[2] == (
        "cbj-2011,budget_justification,,available,"
        "https://www.dol.gov/sites/dolgov/files/general/budget/2011/CBJ-2011-V3-01.pdf,"
        "dol/cbj-2011-v3-01.pdf,,,FY2011 BLS budget justification"
    )
    after = _manifest(raw_dir)
    assert after["bls/one.htm"] == before["bls/one.htm"]
    catalog = after[raw.SOURCE_CATALOG]
    assert catalog["sha256"] == raw.file_sha256(raw_dir / raw.SOURCE_CATALOG)
    assert catalog["fetched_at"] == "2026-11-18T12:00:00Z"
    new = {file: row for file, row in after.items() if file.startswith("dol/")}
    assert len(new) == 32
    assert {row["fetched_at"] for row in new.values()} == {"2026-11-17T00:00:00Z"}
    files = sorted(
        str(path.relative_to(raw_dir))
        for path in raw_dir.rglob("*")
        if path.is_file() and path.name != raw.MANIFEST
    )
    assert sorted(after) == files
    for file, row in after.items():
        assert row["sha256"] == raw.file_sha256(raw_dir / file)
        assert row["bytes"] == str((raw_dir / file).stat().st_size)


def _snapshot(directory: Path) -> dict[str, bytes]:
    return {
        str(path.relative_to(directory)): path.read_bytes()
        for path in directory.rglob("*")
        if path.is_file()
    }


def test_promote_refuses_an_incomplete_group(monkeypatch, tmp_path: Path, capsys):
    staging = _staged(monkeypatch, tmp_path)
    (staging / "raw" / "dol" / "cbj-2019-v3-01.txt").unlink()
    raw_dir = _raw_dir(tmp_path)
    before = _snapshot(raw_dir)
    assert funding_sources.promote(["dol"], NOW, staging, raw_dir) == 1
    assert "cbj-2019" in capsys.readouterr().err
    assert _snapshot(raw_dir) == before


def test_promote_refuses_an_unstaged_payload(monkeypatch, tmp_path: Path):
    source = FakeSource(monkeypatch)
    source.texts["cbj-2026-v3-01.pdf"] = "Bureau of Labor Statistics\n"
    staging = tmp_path / "staging"
    assert funding_sources.fetch_dol(NOW, staging) == 1
    raw_dir = _raw_dir(tmp_path)
    before = _snapshot(raw_dir)
    assert funding_sources.promote(["dol"], NOW, staging, raw_dir) == 1
    assert _snapshot(raw_dir) == before


def test_promote_refuses_to_overwrite(monkeypatch, tmp_path: Path, capsys):
    staging = _staged(monkeypatch, tmp_path)
    raw_dir = _raw_dir(tmp_path)
    target = raw_dir / "dol" / "cbj-2015-v3-01.pdf"
    target.parent.mkdir()
    target.write_bytes(b"committed")
    before = _snapshot(raw_dir)
    assert funding_sources.promote(["dol"], NOW, staging, raw_dir) == 1
    assert "dol/cbj-2015-v3-01.pdf" in capsys.readouterr().err
    assert target.read_bytes() == b"committed"
    assert _snapshot(raw_dir) == before


def test_promote_refuses_a_catalogued_source(monkeypatch, tmp_path: Path):
    staging = _staged(monkeypatch, tmp_path)
    raw_dir = _raw_dir(tmp_path)
    catalog = raw_dir / raw.SOURCE_CATALOG
    catalog.write_text(
        catalog.read_text()
        + "cbj-2011,budget_justification,,missing,https://x,elsewhere.pdf,,,\n"
    )
    before = _snapshot(raw_dir)
    assert funding_sources.promote(["dol"], NOW, staging, raw_dir) == 1
    assert _snapshot(raw_dir) == before


def test_each_payload_keeps_its_derived_file_beside_it():
    assert funding_sources.derived("dol/cbj-2011-v3-01.pdf") == "dol/cbj-2011-v3-01.txt"
    assert (
        funding_sources.derived("alfred/gdpdef-2026-10-29.zip")
        == "alfred/gdpdef-2026-10-29.csv"
    )


def test_main_dispatches_each_command(monkeypatch):
    calls = []
    monkeypatch.setattr(
        funding_sources, "fetch_dol", lambda now: calls.append(("fetch-dol",)) or 0
    )
    monkeypatch.setattr(
        funding_sources,
        "promote",
        lambda groups, now: calls.append(("promote", groups)) or 0,
    )
    monkeypatch.setattr(
        funding_sources,
        "fetch_alfred",
        lambda vintage, now: calls.append(("fetch-alfred", vintage)) or 0,
    )
    assert funding_sources.main(["fetch-dol"]) == 0
    assert funding_sources.main(["promote", "dol", "alfred"]) == 0
    assert funding_sources.main(["fetch-alfred", "--vintage", "2026-11-25"]) == 0
    assert calls == [
        ("fetch-dol",),
        ("promote", ["dol", "alfred"]),
        ("fetch-alfred", VINTAGE),
    ]


def test_a_committed_source_is_never_fetched_again(monkeypatch, tmp_path: Path):
    raw_dir = tmp_path / "annual-raw"
    (raw_dir / "dol").mkdir(parents=True)
    (raw_dir / raw.SOURCE_CATALOG).write_text(
        f"{CATALOG_HEADER}\n"
        "cbj-2011,budget_justification,,available,https://x,dol/cbj-2011-v3-01.pdf,,,\n"
    )
    (raw_dir / "dol" / "cbj-2012-v3-01.pdf").write_bytes(PDF)
    source = FakeSource(monkeypatch, raw_dir)
    assert funding_sources.fetch_dol(NOW, tmp_path / "staging") == 0
    assert [url for url, *_ in source.requests] == _urls()[2:]


VINTAGE = date(2026, 11, 25)
SENTINEL = "sentinel-fred-key-0123456789"


def _quarters(first: date, last: date) -> list[date]:
    quarters = [first]
    while quarters[-1] < last:
        q = quarters[-1]
        quarters.append(date(q.year + (q.month == 10), (q.month + 2) % 12 + 1, 1))
    return quarters


def _fred_body(
    vintage: date = VINTAGE,
    last: date = date(2026, 7, 1),
    skip: date | None = None,
    value: str = "100.5",
) -> bytes:
    day = vintage.isoformat()
    observations = [
        {
            "realtime_start": day,
            "realtime_end": day,
            "date": q.isoformat(),
            "value": value,
        }
        for q in _quarters(date(1947, 1, 1), last)
        if q != skip
    ]
    return json.dumps(
        {
            "realtime_start": day,
            "realtime_end": day,
            "units": "lin",
            "count": len(observations),
            "observations": observations,
        }
    ).encode()


class FakeFred:
    """Answers the FRED API with `body`, recording each requested URL and contact."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, body: bytes | Exception):
        empty = Path(tempfile.mkdtemp(prefix="o11-raw-"))
        monkeypatch.setattr(raw, "RAW_DIR", empty)
        monkeypatch.setattr(funding_sources, "load_fred_key", lambda: SENTINEL)
        self.body = body
        self.requests: list[tuple[str, str]] = []
        monkeypatch.setattr(funding_sources, "retrying_download", self.download)

    def download(self, url: str, contact: str, **_) -> tuple[bytes, str]:
        self.requests.append((url, contact))
        if isinstance(self.body, Exception):
            raise self.body
        return self.body, ""


def _with(body: bytes, **fields) -> bytes:
    response = json.loads(body)
    observations = fields.pop("observation_vintage", None)
    if observations is not None:
        response["observations"][5]["realtime_start"] = observations
    return json.dumps(response | fields).encode()


def test_alfred_url_pins_one_vintage_and_names_no_key():
    assert funding_sources.alfred_url(VINTAGE) == (
        "https://api.stlouisfed.org/fred/series/observations?series_id=GDPDEF"
        "&realtime_start=2026-11-25&realtime_end=2026-11-25&file_type=json"
    )


def test_alfred_csv_returns_the_series_of_its_vintage():
    text = funding_sources.alfred_csv(_fred_body(), VINTAGE)
    lines = text.splitlines()
    assert lines[0] == "observation_date,GDPDEF_20261125"
    assert lines[1] == "1947-01-01,100.5"
    assert lines[-1] == "2026-07-01,100.5"
    assert len(lines) == 1 + len(_quarters(date(1947, 1, 1), date(2026, 7, 1)))


@pytest.mark.parametrize(
    "body",
    [
        _fred_body(vintage=date(2026, 10, 29)),
        _with(_fred_body(), realtime_start="2026-10-29", realtime_end="2026-10-29"),
        _with(_fred_body(), observation_vintage="2026-10-29"),
        _with(_fred_body(), units="pch"),
        _with(_fred_body(), count=1000),
        _fred_body(last=date(2026, 1, 1)),
        _fred_body(skip=date(1990, 4, 1)),
        _fred_body(value="."),
        b"<html>not json</html>",
    ],
    ids=[
        "another-vintage",
        "response-vintage",
        "observation-vintage",
        "percent-change",
        "incomplete",
        "short",
        "gap",
        "missing-value",
        "not-json",
    ],
)
def test_alfred_csv_refuses_a_payload_that_is_not_the_vintage(body: bytes):
    with pytest.raises(ValueError):
        funding_sources.alfred_csv(body, VINTAGE)


def test_fetch_alfred_stages_the_json_and_its_csv(monkeypatch, tmp_path: Path):
    fred = FakeFred(monkeypatch, _fred_body())
    assert funding_sources.fetch_alfred(VINTAGE, NOW, tmp_path) == 0
    url = funding_sources.alfred_url(VINTAGE)
    assert fred.requests == [(f"{url}&api_key={SENTINEL}", "")]
    staged = tmp_path / "raw" / "alfred"
    assert (staged / "gdpdef-2026-11-25.json").read_bytes() == _fred_body()
    assert (staged / "gdpdef-2026-11-25.csv").read_text() == (
        funding_sources.alfred_csv(_fred_body(), VINTAGE)
    )
    [row] = funding_sources.staged_rows(tmp_path)
    assert row["group"] == "alfred"
    assert row["source_id"] == "gdpdef-2026-11-25"
    assert row["role"] == "price_deflator"
    assert row["url"] == url
    assert row["file"] == "alfred/gdpdef-2026-11-25.json"
    assert row["source_locator"] == "GDPDEF, ALFRED vintage 2026-11-25"


def test_fetch_alfred_needs_a_key_before_any_request(
    monkeypatch, tmp_path: Path, capsys
):
    fred = FakeFred(monkeypatch, _fred_body())
    monkeypatch.setattr(funding_sources, "load_fred_key", lambda: None)
    assert funding_sources.fetch_alfred(VINTAGE, NOW, tmp_path) == 1
    assert fred.requests == []
    assert "FRED_API_KEY" in capsys.readouterr().err


@pytest.mark.parametrize(
    "answer",
    [
        RuntimeError(f"https://api.stlouisfed.org/?api_key={SENTINEL} failed"),
        _fred_body(last=date(2026, 1, 1)),
        f'{{"error_message": "Bad Request. api_key {SENTINEL}"}}'.encode(),
        _fred_body(),
    ],
    ids=["network-failure", "short-series", "key-echoed", "success"],
)
def test_the_fred_key_reaches_no_output_or_file(
    monkeypatch, tmp_path: Path, capsys, answer
):
    FakeFred(monkeypatch, answer)
    funding_sources.fetch_alfred(VINTAGE, NOW, tmp_path)
    captured = capsys.readouterr()
    assert SENTINEL not in captured.out + captured.err
    for path in tmp_path.rglob("*"):
        if path.is_file():
            assert SENTINEL.encode() not in path.read_bytes(), path


def test_a_committed_vintage_is_never_fetched_again(monkeypatch, tmp_path: Path):
    fred = FakeFred(monkeypatch, _fred_body())
    committed = raw.RAW_DIR / "alfred" / "gdpdef-2026-11-25.json"
    committed.parent.mkdir(parents=True)
    committed.write_bytes(_fred_body())
    assert funding_sources.fetch_alfred(VINTAGE, NOW, tmp_path) == 0
    assert fred.requests == []


def test_download_sends_the_contact_by_its_host_rule(monkeypatch):
    import annual_sources

    dol = "https://www.dol.gov/x.pdf"
    seen = serve_https(monkeypatch)
    annual_sources.download(dol, CONTACT, archive_inventory.is_dol_host)
    annual_sources.download(dol, CONTACT)
    assert seen == [
        (dol, f"ces-revisions/0.1.0 ({CONTACT})"),
        (dol, "ces-revisions/0.1.0"),
    ]


OPHNFB_VINTAGE = date(2026, 12, 14)


def _ophnfb_body(last: date = date(2025, 7, 1)) -> bytes:
    day = OPHNFB_VINTAGE.isoformat()
    observations = [
        {
            "realtime_start": day,
            "realtime_end": day,
            "date": q.isoformat(),
            "value": "55.5",
        }
        for q in _quarters(date(1947, 1, 1), last)
    ]
    return json.dumps(
        {
            "realtime_start": day,
            "realtime_end": day,
            "units": "lin",
            "count": len(observations),
            "observations": observations,
        }
    ).encode()


def test_alfred_url_names_the_series():
    url = funding_sources.alfred_url(OPHNFB_VINTAGE, "OPHNFB")
    assert "series_id=OPHNFB" in url
    assert "realtime_start=2026-12-14" in url
    assert "realtime_end=2026-12-14" in url
    assert funding_sources.alfred_url(date(2026, 11, 25)) == (
        "https://api.stlouisfed.org/fred/series/observations?series_id=GDPDEF"
        "&realtime_start=2026-11-25&realtime_end=2026-11-25&file_type=json"
    )


def test_alfred_csv_reads_ophnfb_through_2025_q3():
    text = funding_sources.alfred_csv(_ophnfb_body(), OPHNFB_VINTAGE, "OPHNFB")
    lines = text.splitlines()
    assert lines[0] == "observation_date,OPHNFB_20261214"
    assert lines[1] == "1947-01-01,55.5"
    assert lines[-1].startswith("2025-07-01,")


def test_alfred_csv_refuses_ophnfb_ending_in_2025_q2():
    body = _ophnfb_body(last=date(2025, 4, 1))
    with pytest.raises(ValueError, match="2025-07-01"):
        funding_sources.alfred_csv(body, OPHNFB_VINTAGE, "OPHNFB")


def test_fetch_alfred_stages_ophnfb_with_its_own_role(monkeypatch, tmp_path: Path):
    fred = FakeFred(monkeypatch, _ophnfb_body())
    assert (
        funding_sources.fetch_alfred(OPHNFB_VINTAGE, NOW, tmp_path, series="OPHNFB")
        == 0
    )
    [(url, contact)] = fred.requests
    assert "series_id=OPHNFB" in url
    assert contact == ""
    [row] = funding_sources.staged_rows(tmp_path)
    assert row["source_id"] == "ophnfb-2026-12-14"
    assert row["role"] == "productivity_index"
    assert row["file"] == "alfred/ophnfb-2026-12-14.json"
    assert row["source_locator"] == "OPHNFB, ALFRED vintage 2026-12-14"
    assert (tmp_path / "raw" / "alfred" / "ophnfb-2026-12-14.csv").exists()


def test_fetch_alfred_series_argument_reaches_the_command(monkeypatch):
    calls = []
    monkeypatch.setattr(
        funding_sources,
        "fetch_alfred",
        lambda vintage, now, **kwargs: calls.append(kwargs) or 0,
    )
    assert funding_sources.main(["fetch-alfred", "--vintage", "2026-12-14"]) == 0
    assert (
        funding_sources.main(
            ["fetch-alfred", "--vintage", "2026-12-14", "--series", "OPHNFB"]
        )
        == 0
    )
    assert calls == [{}, {"series": "OPHNFB"}]
