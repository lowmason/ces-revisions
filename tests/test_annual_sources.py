"""The Stage 4 fetch/build script and committed source manifest."""

import csv
import os
import re
from datetime import UTC, date, datetime
from pathlib import Path

import annual_sources
import polars as pl
import pytest
from bls_contact import require_bls_contact
from fake_https import serve_https

from ces_revisions.annual import raw
from ces_revisions.annual.funding_tables import (
    KEYED_EARLIER_SOURCES,
    SOURCE_ROLES,
    read_funding_table,
)


def manifest_rows() -> list[dict[str, str]]:
    with (raw.RAW_DIR / raw.MANIFEST).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def normalized_source_text(file: str) -> str:
    text = (raw.RAW_DIR / file).read_text(encoding="utf-8", errors="replace")
    return " ".join(text.split())


def test_dotenv_supplies_the_contact_without_exposing_it(monkeypatch, tmp_path: Path):
    monkeypatch.delenv("BLS_CONTACT_EMAIL", raising=False)
    env_file = tmp_path / ".project.env"
    env_file.write_text("BLS_CONTACT_EMAIL=someone@example.org\n", encoding="utf-8")
    contact = annual_sources.load_contact_email(env_file)
    assert contact == "someone@example.org"


def test_annual_downloads_send_the_contact_to_bls_hosts_only(monkeypatch):
    # The argument, not the environment, supplies the address.
    monkeypatch.setenv("BLS_CONTACT_EMAIL", "environment@example.org")
    seen = serve_https(monkeypatch)
    for url in (
        annual_sources.QCEW_REVISIONS_URL,
        "https://fraser.stlouisfed.org/files/docs/publications/employment/1980s/empl_061980.pdf",
        "https://www.dol.gov/sites/dolgov/files/general/budget/2024/CBJ-2024-V3-01.pdf",
        "https://web.archive.org/web/20030620192417id_/http://www.bls.gov:80/web/cestntab.htm",
    ):
        annual_sources.download(url, "someone@example.org")
    with_contact = "ces-revisions/0.1.0 (someone@example.org)"
    bare = "ces-revisions/0.1.0"
    assert [agent for _, agent in seen] == [with_contact, bare, bare, bare]


def test_loading_the_contact_leaves_the_environment_unchanged(
    monkeypatch, tmp_path: Path
):
    # monkeypatch cannot undo a write to a variable that was absent, so a loader that
    # exported the file's value would hand it to every later test, live ones included.
    monkeypatch.delenv("BLS_CONTACT_EMAIL", raising=False)
    env_file = tmp_path / ".project.env"
    env_file.write_text("BLS_CONTACT_EMAIL=someone@example.org\n", encoding="utf-8")
    assert annual_sources.load_contact_email(env_file) == "someone@example.org"
    assert "BLS_CONTACT_EMAIL" not in os.environ


def test_exported_contact_takes_precedence_over_dotenv(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("BLS_CONTACT_EMAIL", "exported@example.org")
    env_file = tmp_path / ".project.env"
    env_file.write_text("BLS_CONTACT_EMAIL=file@example.org\n", encoding="utf-8")
    assert annual_sources.load_contact_email(env_file) == "exported@example.org"


def test_contact_setting_must_look_like_an_email(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("BLS_CONTACT_EMAIL", "anonymous-client")
    assert annual_sources.load_contact_email(tmp_path / "missing.env") is None


def test_fetch_stops_without_the_bls_contact_setting(
    monkeypatch, capsys, tmp_path: Path
):
    monkeypatch.delenv("BLS_CONTACT_EMAIL", raising=False)
    monkeypatch.setattr(
        annual_sources,
        "download",
        lambda url, contact: (_ for _ in ()).throw(
            AssertionError(f"downloaded {url} as {contact}")
        ),
    )
    result = annual_sources.fetch_sources(
        datetime(2026, 9, 15, tzinfo=UTC),
        env_file=tmp_path / "missing.env",
    )
    captured = capsys.readouterr()
    assert result == 1
    assert "BLS_CONTACT_EMAIL" in captured.err
    assert "@" not in captured.err


def test_payload_validation_rejects_an_html_error_saved_as_a_pdf():
    with pytest.raises(ValueError, match="PDF signature"):
        annual_sources.validate_payload(
            "https://www.bls.gov/ces/publications/benchmark/example.pdf",
            b"<html>temporarily unavailable</html>",
        )


def test_retrying_download_backs_off_after_a_transient_network_error(monkeypatch):
    attempts = iter([OSError("connection refused"), (b"payload", "last modified")])
    pauses = []

    def flaky_download(url, contact, hosts):
        result = next(attempts)
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(annual_sources, "download", flaky_download)
    monkeypatch.setattr(annual_sources, "sleep", pauses.append)

    assert annual_sources.retrying_download(
        "https://web.archive.org/example", "someone@example.org"
    ) == (b"payload", "last modified")
    assert pauses == [annual_sources.PAUSE_SECONDS]


def test_archive_downloads_are_throttled_before_the_request(monkeypatch):
    pauses = []
    monkeypatch.setattr(
        annual_sources, "retrying_download", lambda url, contact: (b"payload", "")
    )
    monkeypatch.setattr(annual_sources, "sleep", pauses.append)

    assert annual_sources.fetch_catalog_source(
        "https://web.archive.org/example", "someone@example.org"
    ) == (b"payload", "")
    assert pauses == [annual_sources.PAUSE_SECONDS]


def test_fetch_validates_every_payload_before_replacing_sources(
    monkeypatch, tmp_path: Path
):
    raw_dir = tmp_path / "raw"
    existing = raw_dir / "bls" / "one.htm"
    existing.parent.mkdir(parents=True)
    existing.write_bytes(b"old source")
    catalog = pl.DataFrame(
        {
            "role": ["technical_notes", "technical_notes"],
            "status": ["available", "available"],
            "url": ["https://www.bls.gov/one.htm", "https://www.bls.gov/two.pdf"],
            "file": ["bls/one.htm", "bls/two.pdf"],
        }
    )
    monkeypatch.setattr(raw, "RAW_DIR", raw_dir)
    monkeypatch.setattr(raw, "read_source_catalog", lambda: catalog)
    monkeypatch.setattr(annual_sources.shutil, "which", lambda command: "/pdftotext")
    monkeypatch.setattr(
        annual_sources,
        "download",
        lambda url, contact, hosts: (
            (b"<html>new source</html>" if url.endswith(".htm") else b"error"),
            "",
        ),
    )
    monkeypatch.setenv("BLS_CONTACT_EMAIL", "someone@example.org")
    with pytest.raises(ValueError, match="PDF signature"):
        annual_sources.fetch_sources(
            datetime(2026, 9, 15, tzinfo=UTC),
            env_file=tmp_path / "missing.env",
        )
    assert existing.read_bytes() == b"old source"


def test_refresh_manifest_keeps_existing_rows(tmp_path: Path):
    (tmp_path / "one.htm").write_bytes(b"one")
    (tmp_path / "two.pdf").write_bytes(b"%PDF-two")
    annual_sources.refresh_manifest(
        datetime(2026, 9, 16, 14, 54, 7, tzinfo=UTC), tmp_path
    )
    before = (tmp_path / raw.MANIFEST).read_text().splitlines()
    (tmp_path / "three.csv").write_bytes(b"a,b\n")
    annual_sources.refresh_manifest(datetime(2026, 11, 18, 12, tzinfo=UTC), tmp_path)
    after = (tmp_path / raw.MANIFEST).read_text().splitlines()
    assert [line for line in after if not line.startswith("three.csv,")] == before
    (added,) = [line for line in after if line.startswith("three.csv,")]
    assert added.endswith(",4,2026-11-18T12:00:00Z")


def test_fetch_skips_the_o11_sources(monkeypatch, tmp_path: Path):
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    catalog = pl.DataFrame(
        {
            "role": ["budget_justification", "sample_metadata", "technical_notes"],
            "status": ["available", "available", "available"],
            "url": [
                "https://www.dol.gov/cbj.pdf",
                "https://www.dol.gov/CBJ-2024-V3-01.pdf",
                "https://www.bls.gov/one.htm",
            ],
            "file": ["dol/cbj.pdf", "dol/cbj-2024-v3-01.pdf", "bls/one.htm"],
        }
    )
    requested = []

    def download(url, contact, hosts):
        requested.append(url)
        return b"<html>new source</html>", ""

    monkeypatch.setattr(raw, "RAW_DIR", raw_dir)
    monkeypatch.setattr(raw, "read_source_catalog", lambda: catalog)
    monkeypatch.setattr(annual_sources.shutil, "which", lambda command: "/pdftotext")
    monkeypatch.setattr(annual_sources, "download", download)
    # The default raw directory of refresh_manifest is the committed one.
    monkeypatch.setattr(annual_sources, "refresh_manifest", lambda now: 0)
    monkeypatch.setenv("BLS_CONTACT_EMAIL", "someone@example.org")
    annual_sources.fetch_sources(
        datetime(2026, 11, 18, tzinfo=UTC), env_file=tmp_path / "missing.env"
    )
    assert requested == ["https://www.bls.gov/one.htm"]


def test_fetch_skips_the_o12_sources(monkeypatch, tmp_path: Path):
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    catalog = pl.DataFrame(
        {
            "role": ["statute", "technical_notes"],
            "status": ["available", "available"],
            "url": ["https://www.govinfo.gov/one.pdf", "https://www.bls.gov/two.htm"],
            "file": ["govinfo/one.pdf", "bls/two.htm"],
        }
    )
    requested = []

    def download(url, contact, hosts):
        requested.append(url)
        return b"<html>new source</html>", ""

    monkeypatch.setattr(raw, "RAW_DIR", raw_dir)
    monkeypatch.setattr(raw, "read_source_catalog", lambda: catalog)
    monkeypatch.setattr(annual_sources.shutil, "which", lambda command: "/pdftotext")
    monkeypatch.setattr(annual_sources, "download", download)
    monkeypatch.setattr(annual_sources, "refresh_manifest", lambda now: 0)
    monkeypatch.setenv("BLS_CONTACT_EMAIL", "someone@example.org")
    annual_sources.fetch_sources(
        datetime(2026, 12, 14, tzinfo=UTC), env_file=tmp_path / "missing.env"
    )
    assert requested == ["https://www.bls.gov/two.htm"]


def test_every_keyed_source_is_kept_from_the_refresh():
    catalog = raw.read_source_catalog()
    o11 = set(catalog.filter(pl.col("role").is_in(sorted(SOURCE_ROLES)))["file"])
    cited = set(read_funding_table()["source_file"])
    assert cited <= o11 | KEYED_EARLIER_SOURCES
    assert KEYED_EARLIER_SOURCES <= cited


def test_source_catalog_has_one_local_path_per_available_source():
    catalog = raw.read_source_catalog()
    available = catalog.filter(pl.col("status") == "available")
    assert available["source_id"].n_unique() == available.height
    assert available["file"].str.len_chars().gt(0).all()
    assert available["url"].str.starts_with("https://").all()


def test_2019_preliminary_evidence_uses_the_dated_bls_blog():
    row = raw.read_source_catalog().filter(pl.col("source_id") == "preliminary-2019")
    assert row.item(0, "url") == (
        "https://www.bls.gov/blog/2019/what-is-benchmarking-of-bureau-of-"
        "labor-statistics-employment-data.htm"
    )


def test_review_timing_evidence_is_preserved_in_the_source_archive():
    preliminary_2012 = normalized_source_text("bls/preliminary/empsit-2012.txt")
    assert "On September 27, 2012, at 8:30 a.m." in preliminary_2012

    qcew_rule = normalized_source_text("bls/qcew-product-timing.htm")
    assert "partial data update" in qcew_rule
    assert (
        "prior quarter revisions and the usual current quarter information" in qcew_rule
    )

    carrier_1979 = normalized_source_text(
        "fraser/employment-and-earnings-june-1980.txt"
    )
    assert "March 1979 benchmark will be in-" in carrier_1979
    assert "troduced in the July 1980 issue" in carrier_1979

    carrier_1980 = normalized_source_text("fraser/employment-situation-june-1981.txt")
    assert "JULY 2, 1981" in carrier_1980
    assert "revisions based on March 1980 benchmarks" in carrier_1980

    carrier_1989 = normalized_source_text("bls/ces-100-years.htm")
    assert "CES delayed the national benchmark release until September" in carrier_1989


def test_manifest_matches_every_committed_annual_source():
    rows = manifest_rows()
    files = sorted(
        str(path.relative_to(raw.RAW_DIR))
        for path in raw.RAW_DIR.rglob("*")
        if path.is_file() and path.name not in {raw.MANIFEST, ".DS_Store"}
    )
    assert [row["file"] for row in rows] == files
    for row in rows:
        path = raw.RAW_DIR / row["file"]
        assert row["sha256"] == raw.file_sha256(path)
        assert row["bytes"] == str(path.stat().st_size)


def test_every_available_catalog_source_is_archived():
    available = raw.read_source_catalog().filter(pl.col("status") == "available")
    missing = [file for file in available["file"] if not (raw.RAW_DIR / file).is_file()]
    assert missing == []


def test_build_command_reports_each_written_artifact(monkeypatch, capsys):
    expected = {"benchmarks": {"rows": 70}}
    monkeypatch.setattr("ces_revisions.annual.build.build", lambda: object())
    monkeypatch.setattr(
        "ces_revisions.annual.build.write", lambda result: {"artifacts": expected}
    )
    assert annual_sources.build_tables() == 0
    assert capsys.readouterr().out == "benchmarks: 70 rows\n"


@pytest.mark.network
def test_live_qcew_header_has_not_changed(monkeypatch):
    contact = require_bls_contact(monkeypatch)
    payload, _ = annual_sources.download(annual_sources.QCEW_REVISIONS_URL, contact)
    assert payload.splitlines()[0].decode() == (
        "Year,Quarter,Area,Field,Initial Value,First Revised Value,"
        "Second Revised Value,Third Revised Value,Fourth Revised Value,Final Value"
    )


def test_o11_sources_are_catalogued_and_archived():
    import funding_sources
    import funding_sources_long as long_sources

    from ces_revisions.annual.funding_tables import FUNDING_TABLE
    from ces_revisions.annual.funding_tables_long import (
        HISTORY_SOURCE_ROLES,
        LONG_TABLE,
    )

    catalog = pl.read_csv(raw.RAW_DIR / raw.SOURCE_CATALOG, infer_schema_length=0)
    by_role = {
        role: catalog.filter(pl.col("role") == role).rows(named=True)
        for role in ("budget_justification", "transition_brief", "price_deflator")
    }
    years = [*range(2011, 2024), 2025, 2026]
    assert [row["source_id"] for row in by_role["budget_justification"]] == [
        f"cbj-{year}" for year in years
    ]
    assert [row["source_id"] for row in by_role["transition_brief"]] == [
        "bls-transition-brief"
    ]
    [deflator] = by_role["price_deflator"]
    vintage = deflator["file"].removeprefix("alfred/gdpdef-").removesuffix(".json")
    assert deflator["source_id"] == f"gdpdef-{vintage}"
    assert vintage in deflator["source_locator"]
    assert "api_key" not in deflator["url"]
    for row in [*by_role["budget_justification"], *by_role["transition_brief"]]:
        text = raw.RAW_DIR / funding_sources.derived(row["file"])
        assert (raw.RAW_DIR / row["file"]).is_file()
        if row["role"] == "budget_justification":
            funding_sources.validate_cbj_text(text.read_text(encoding="utf-8"))
        else:
            funding_sources.validate_brief_text(text.read_text(encoding="utf-8"))
    assert (raw.RAW_DIR / funding_sources.derived(deflator["file"])).is_file()
    manifest = annual_sources.read_manifest(raw.RAW_DIR / raw.MANIFEST)
    new = {
        path
        for row in [*by_role.values()]
        for item in row
        for path in (item["file"], funding_sources.derived(item["file"]))
    }
    o12 = catalog.filter(pl.col("role").is_in(sorted(HISTORY_SOURCE_ROLES)))["file"]
    o12_files = {
        path
        for file in o12
        for path in (file, long_sources.derived(file), "extracts.csv")
        if path is not None
    } | {"alfred/ophnfb-2026-12-14.csv"}
    kept = manifest.filter(
        ~pl.col("file").is_in(
            [*new, *o12_files, raw.SOURCE_CATALOG, FUNDING_TABLE, LONG_TABLE]
        )
    )["fetched_at"]
    assert kept.len() > 0
    assert set(kept) == {"2026-09-16T14:54:07Z"}


def test_o12_sources_are_catalogued_and_archived():
    import funding_sources_long as long_sources

    from ces_revisions.annual.funding_tables_long import (
        HISTORY_SOURCE_ROLES,
        LONG_TABLE,
        read_ophnfb,
    )

    catalog = pl.read_csv(raw.RAW_DIR / raw.SOURCE_CATALOG, infer_schema_length=0)
    rows = catalog.filter(pl.col("role").is_in(sorted(HISTORY_SOURCE_ROLES)))
    counts = dict(rows.group_by("role").len().iter_rows())
    assert counts == {
        "budget_database": 1,
        "statute": 13,
        "budget_appendix": 39,
        "bureau_history": 1,
        "budget_justification_history": 2,
        "productivity_index": 1,
    }
    documents = {
        document.file: document
        for group in long_sources.GROUPS
        for document in long_sources.documents(group)
    }
    new_files = set()
    for row in rows.rows(named=True):
        file = row["file"]
        new_files.add(file)
        assert row["status"] == "available"
        assert (raw.RAW_DIR / file).is_file()
        if row["role"] == "productivity_index":
            assert file not in documents
            assert long_sources.derived(file) is None
            continue
        document = documents[file]
        assert document.source_id == row["source_id"]
        assert document.role == row["role"]
        text_file = long_sources.derived(file)
        if text_file is None:
            continue
        new_files.add(text_file)
        text = (raw.RAW_DIR / text_file).read_text(encoding="utf-8")
        long_sources.check_text(document, text)
    assert {file for file in documents} == {
        row["file"] for row in rows.rows(named=True) if row["file"] in documents
    }
    with (raw.RAW_DIR / long_sources.EXTRACTS).open(
        newline="", encoding="utf-8"
    ) as handle:
        register = list(csv.DictReader(handle))
    assert register
    assert len({row["file"] for row in register}) == len(register)
    for entry in register:
        assert entry["file"] in set(rows["file"])
        assert re.fullmatch(r"[0-9a-f]{64}", entry["source_sha256"])
        assert int(entry["source_bytes"]) > long_sources.WHOLE_LIMIT_BYTES
        assert entry["taken"] != "whole"
    vintage, ophnfb = read_ophnfb()
    assert f"alfred/ophnfb-{vintage.isoformat()}.json" in set(rows["file"])
    assert ophnfb["quarter_start"].is_unique().all()
    quarters = ophnfb.filter(
        pl.col("quarter_start").is_between(date(1978, 10, 1), date(2025, 7, 1))
    )["quarter_start"]
    expected = pl.date_range(date(1978, 10, 1), date(2025, 7, 1), "3mo", eager=True)
    assert quarters.to_list() == expected.to_list()
    manifest = annual_sources.read_manifest(raw.RAW_DIR / raw.MANIFEST)
    new_files.add(long_sources.EXTRACTS)
    new_files.add(str(Path("alfred") / f"ophnfb-{vintage.isoformat()}.csv"))
    new_stamps = manifest.filter(pl.col("file").is_in(sorted(new_files)))["fetched_at"]
    kept = manifest.filter(
        ~pl.col("file").is_in([*new_files, raw.SOURCE_CATALOG, LONG_TABLE])
    )["fetched_at"]
    assert new_stamps.len() == len(new_files)
    assert kept.len() > 0
    assert kept.max() < new_stamps.min()
