"""Tests for the O11 fetch and promote commands of `scripts/funding_sources.py`."""

from __future__ import annotations

import csv
import tempfile
from datetime import UTC, datetime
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
    assert funding_sources.main(["fetch-dol"]) == 0
    assert funding_sources.main(["promote", "dol", "alfred"]) == 0
    assert calls == [("fetch-dol",), ("promote", ["dol", "alfred"])]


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
