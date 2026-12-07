"""Offline unit tests for tools.gaia_kit (zero network calls)."""

from __future__ import annotations

import contextlib
import io
import json
import tarfile
import tempfile
import unittest
import urllib.error
import urllib.parse
import zipfile
from pathlib import Path
from typing import Any

from tools.gaia_kit import cli
from tools.gaia_kit.cache import SQLiteCache, cached_http_request, make_cache_key
from tools.gaia_kit.tap import GAIA_TAP_URL, SIMBAD_TAP_URL, VIZIER_TAP_URL, format_rows_markdown, run_tap_query
from tools.gaia_kit.vet import format_vet_markdown, vet_sources
from tools.gaia_kit.zenodo_prior_art import (
    ZENODO_RECORDS_URL,
    angular_sep_arcsec,
    format_prior_art_markdown,
    scan_zenodo_prior_art,
)


class _FakeResponse:
    def __init__(self, body: bytes, content_type: str = "application/json") -> None:
        self._body = body
        self.headers = {"Content-Type": content_type}

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        return None


def _make_zip_bytes(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in files.items():
            zf.writestr(name, data)
    return buf.getvalue()


def _make_targz_bytes(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for name, data in files.items():
            info = tarfile.TarInfo(name=name)
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
    return buf.getvalue()


class TestSQLiteCache(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "cache.sqlite"
        self.cache = SQLiteCache(self.db_path, default_ttl=60.0)

    def tearDown(self) -> None:
        self.cache.close()
        self._tmp.cleanup()

    def test_set_get_and_stats(self) -> None:
        key = make_cache_key("tap", "SELECT 1")
        self.assertIsNone(self.cache.get(key))
        self.cache.set_json(key, {"ok": True}, namespace="tap", label="SELECT 1")
        self.assertEqual(self.cache.get_json(key), {"ok": True})
        # Bypass does not return cached payload
        self.assertIsNone(self.cache.get(key, no_cache=True))

        st = self.cache.stats()
        self.assertEqual(st["hits"], 1)
        self.assertEqual(st["misses"], 1)
        self.assertEqual(st["bypasses"], 1)
        self.assertEqual(st["writes"], 1)
        self.assertEqual(st["total_entries"], 1)
        self.assertAlmostEqual(st["hit_rate"], 0.5)
        self.assertIn("tap", st["by_namespace"])

    def test_ttl_expiry_and_purge(self) -> None:
        key = make_cache_key("http", "https://example.org/a")
        self.cache.set(key, b"hello", namespace="http", ttl=10.0, now=1000.0)
        self.assertEqual(self.cache.get(key, now=1005.0), b"hello")
        self.assertIsNone(self.cache.get(key, now=1015.0))

        k2 = make_cache_key("http", "https://example.org/b")
        self.cache.set(k2, b"world", namespace="http", ttl=5.0, now=1000.0)
        removed = self.cache.purge_expired(now=1006.0)
        self.assertEqual(removed, 1)

    def test_clear_by_namespace(self) -> None:
        self.cache.set("k1", b"a", namespace="tap")
        self.cache.set("k2", b"b", namespace="zenodo")
        removed = self.cache.clear("tap")
        self.assertEqual(removed, 1)
        self.assertEqual(self.cache.stats()["total_entries"], 1)
        self.assertEqual(self.cache.clear(), 1)
        self.assertEqual(self.cache.stats()["total_entries"], 0)

    def test_cached_http_request_retries_5xx_and_caches(self) -> None:
        calls: list[str] = []
        sleeps: list[float] = []

        def fake_opener(req: Any, timeout: float = 10.0) -> _FakeResponse:
            calls.append(req.full_url)
            if len(calls) == 1:
                raise urllib.error.HTTPError(
                    req.full_url, 503, "Service Unavailable", hdrs={}, fp=None
                )
            return _FakeResponse(b'{"status":"ok"}')

        body1, cached1 = cached_http_request(
            "https://example.org/api",
            cache=self.cache,
            opener=fake_opener,
            sleep_fn=sleeps.append,
            retries=2,
        )
        self.assertEqual(body1, b'{"status":"ok"}')
        self.assertFalse(cached1)
        self.assertEqual(len(calls), 2)
        self.assertEqual(len(sleeps), 1)

        # Second call hits SQLite cache without invoking opener
        body2, cached2 = cached_http_request(
            "https://example.org/api",
            cache=self.cache,
            opener=fake_opener,
            sleep_fn=sleeps.append,
            retries=2,
        )
        self.assertEqual(body2, b'{"status":"ok"}')
        self.assertTrue(cached2)
        self.assertEqual(len(calls), 2)


class TestTapRunner(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.cache = SQLiteCache(Path(self._tmp.name) / "cache.sqlite")

    def tearDown(self) -> None:
        self.cache.close()
        self._tmp.cleanup()

    def test_tap_json_and_whitespace_cache_hit(self) -> None:
        call_count = 0

        def fake_opener(req: Any, timeout: float = 10.0) -> _FakeResponse:
            nonlocal call_count
            call_count += 1
            payload = {
                "metadata": [{"name": "source_id"}, {"name": "phot_g_mean_mag"}],
                "data": [[1234567890123456789, 12.34]],
            }
            return _FakeResponse(json.dumps(payload).encode("utf-8"))

        res1 = run_tap_query(
            "SELECT TOP 1 source_id, phot_g_mean_mag\nFROM   gaiadr4.gaia_source",
            cache=self.cache,
            opener=fake_opener,
        )
        self.assertFalse(res1["cached"])
        self.assertEqual(res1["row_count"], 1)
        self.assertEqual(res1["rows"][0]["source_id"], 1234567890123456789)

        # Equivalent query with collapsed whitespace hits the same cache key
        res2 = run_tap_query(
            "SELECT TOP 1 source_id, phot_g_mean_mag FROM gaiadr4.gaia_source",
            cache=self.cache,
            opener=fake_opener,
        )
        self.assertTrue(res2["cached"])
        self.assertEqual(call_count, 1)

        md = format_rows_markdown(res2["columns"], res2["rows"])
        self.assertIn("| source_id | phot_g_mean_mag |", md)
        self.assertIn("1234567890123456789", md)

    def test_tap_csv_format(self) -> None:
        def fake_opener(req: Any, timeout: float = 10.0) -> _FakeResponse:
            return _FakeResponse(b"source_id,ruwe\n999,1.05\n", content_type="text/csv")

        res = run_tap_query(
            "SELECT TOP 1 source_id, ruwe FROM gaiadr4.gaia_source",
            fmt="csv",
            cache=self.cache,
            opener=fake_opener,
        )
        self.assertEqual(res["format"], "csv")
        self.assertEqual(res["rows"], [{"source_id": "999", "ruwe": "1.05"}])
        self.assertIn("source_id,ruwe", res["raw_csv"])


class TestZenodoPriorArt(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.cache = SQLiteCache(Path(self._tmp.name) / "cache.sqlite")

    def tearDown(self) -> None:
        self.cache.close()
        self._tmp.cleanup()

    def test_angular_sep_arcsec(self) -> None:
        self.assertAlmostEqual(angular_sep_arcsec(10.0, 0.0, 10.0, 0.0), 0.0, places=6)
        self.assertAlmostEqual(angular_sep_arcsec(10.0, 0.0, 10.0, 1.0 / 3600.0), 1.0, places=3)

    def test_deep_scan_zip_targz_csv_json_and_cache_reuse(self) -> None:
        target_sid = "4098765432109876543"
        target_ra, target_dec = 210.50000, -35.25000

        zip_bytes = _make_zip_bytes(
            {
                "catalog/wave4_candidates.csv": (
                    "source_id,ra,dec,note\n"
                    f"{target_sid},210.50050,-35.25000,hidden_in_zip\n"
                    "1111111111111111111,10.0,20.0,unrelated\n"
                ).encode("utf-8"),
                "README.txt": b"Contains compact Gaia DR4 systems.\n",
            }
        )
        targz_bytes = _make_targz_bytes(
            {
                "tables/summary.tsv": (
                    "gaia_id\talias\n"
                    f"{target_sid}\tTIC 106734003\n"
                ).encode("utf-8"),
            }
        )
        json_bytes = json.dumps(
            {
                "candidates": [
                    {"name": "ObjA", "ra_deg": 210.50020, "dec_deg": -35.25010},
                    {"name": "FarObj", "ra_deg": 100.0, "dec_deg": 10.0},
                ]
            }
        ).encode("utf-8")

        records_payload = {
            "hits": {
                "hits": [
                    {
                        "id": 99001,
                        "doi": "10.5281/zenodo.99001",
                        "links": {"self_html": "https://zenodo.org/records/99001"},
                        "metadata": {
                            "title": "Gaia DR4 Compact Systems Catalog",
                            "description": "Supplemental archive with candidate tables.",
                            "publication_date": "2026-12-03",
                        },
                        "files": [
                            {
                                "key": "supplement.zip",
                                "size": len(zip_bytes),
                                "checksum": "md5:aaa",
                                "links": {"self": "https://zenodo.org/api/records/99001/files/supplement.zip/content"},
                            },
                            {
                                "key": "extra.tar.gz",
                                "size": len(targz_bytes),
                                "checksum": "md5:bbb",
                                "links": {"self": "https://zenodo.org/api/records/99001/files/extra.tar.gz/content"},
                            },
                            {
                                "key": "coords.json",
                                "size": len(json_bytes),
                                "checksum": "md5:ccc",
                                "links": {"self": "https://zenodo.org/api/records/99001/files/coords.json/content"},
                            },
                            {
                                "key": "huge.csv",
                                "size": 999_999_999,
                                "checksum": "md5:ddd",
                                "links": {"self": "https://zenodo.org/api/records/99001/files/huge.csv/content"},
                            },
                        ],
                    }
                ]
            }
        }

        download_counts: dict[str, int] = {}

        def fake_opener(req: Any, timeout: float = 10.0) -> _FakeResponse:
            url = req.full_url
            download_counts[url] = download_counts.get(url, 0) + 1
            if url.startswith(ZENODO_RECORDS_URL) and "/files/" not in url:
                return _FakeResponse(json.dumps(records_payload).encode("utf-8"))
            if url.endswith("supplement.zip/content"):
                return _FakeResponse(zip_bytes, content_type="application/zip")
            if url.endswith("extra.tar.gz/content"):
                return _FakeResponse(targz_bytes, content_type="application/gzip")
            if url.endswith("coords.json/content"):
                return _FakeResponse(json_bytes, content_type="application/json")
            raise AssertionError(f"Unexpected URL: {url}")

        res1 = scan_zenodo_prior_art(
            source_ids=[target_sid],
            coords=[(target_ra, target_dec)],
            names=["TIC 106734003"],
            topic_query="Gaia DR4 compact",
            coord_radius_arcsec=10.0,
            max_file_bytes=10 * 1024 * 1024,
            cache=self.cache,
            opener=fake_opener,
        )

        self.assertEqual(res1["status"], "PRIOR_ART_FOUND")
        self.assertEqual(res1["records_inspected"], 1)
        self.assertEqual(res1["attachments_scanned"], 3)
        self.assertGreaterEqual(res1["archive_members_scanned"], 3)
        self.assertEqual(len(res1["skipped_files"]), 1)
        self.assertEqual(res1["skipped_files"][0]["reason"], "too_large")

        wheres = {(h["match_where"], h["match_type"]) for h in res1["hits"]}
        self.assertIn(("attachment:supplement.zip!catalog/wave4_candidates.csv", "source_id"), wheres)
        self.assertIn(("attachment:supplement.zip!catalog/wave4_candidates.csv", "coordinate"), wheres)
        self.assertIn(("attachment:extra.tar.gz!tables/summary.tsv", "source_id"), wheres)
        self.assertIn(("attachment:extra.tar.gz!tables/summary.tsv", "name"), wheres)
        self.assertIn(("attachment:coords.json", "coordinate"), wheres)

        md = format_prior_art_markdown(res1)
        self.assertIn("PRIOR_ART_FOUND", md)
        self.assertIn("supplement.zip!catalog/wave4_candidates.csv", md)

        # Second identical scan should hit SQLite cache for ALL Zenodo API & attachment calls
        downloads_before = sum(download_counts.values())
        res2 = scan_zenodo_prior_art(
            source_ids=[target_sid],
            coords=[(target_ra, target_dec)],
            names=["TIC 106734003"],
            topic_query="Gaia DR4 compact",
            coord_radius_arcsec=10.0,
            max_file_bytes=10 * 1024 * 1024,
            cache=self.cache,
            opener=fake_opener,
        )
        self.assertEqual(sum(download_counts.values()), downloads_before)
        self.assertEqual(len(res2["hits"]), len(res1["hits"]))


class TestMultiCatalogVet(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.cache = SQLiteCache(Path(self._tmp.name) / "cache.sqlite")

    def tearDown(self) -> None:
        self.cache.close()
        self._tmp.cleanup()

    def _mock_vet_opener(self, fail_spurious: bool = False):
        def fake_opener(req: Any, timeout: float = 10.0) -> _FakeResponse:
            body = req.data.decode("utf-8") if req.data else ""
            params = urllib.parse.parse_qs(body)
            adql = params.get("QUERY", [""])[0]
            url = req.full_url

            if url == GAIA_TAP_URL:
                if "FROM gaiadr4.gaia_source WHERE source_id IN" in adql:
                    return _FakeResponse(
                        json.dumps(
                            {
                                "metadata": [
                                    {"name": "source_id"},
                                    {"name": "ra"},
                                    {"name": "dec"},
                                    {"name": "parallax"},
                                    {"name": "phot_g_mean_mag"},
                                    {"name": "bp_rp"},
                                    {"name": "ruwe"},
                                    {"name": "duplicated_source"},
                                    {"name": "in_qso_candidates"},
                                    {"name": "in_galaxy_candidates"},
                                ],
                                "data": [
                                    [555000111222333444, 150.0, -20.0, 8.5, 11.2, 1.35, 2.4, False, False, False]
                                ],
                            }
                        ).encode("utf-8")
                    )
                if "FROM gaiadr4.nss_two_body_orbit" in adql:
                    return _FakeResponse(
                        json.dumps(
                            {
                                "metadata": [
                                    {"name": "source_id"},
                                    {"name": "nss_solution_type"},
                                    {"name": "period"},
                                ],
                                "data": [[555000111222333444, "Orbital", 42.5]],
                            }
                        ).encode("utf-8")
                    )
                if "FROM gaiadr4.spurious_signal" in adql:
                    if fail_spurious:
                        raise urllib.error.HTTPError(url, 400, "Bad Request", hdrs={}, fp=None)
                    return _FakeResponse(
                        json.dumps(
                            {
                                "metadata": [{"name": "source_id"}, {"name": "flag"}],
                                "data": [[555000111222333444, 1]],
                            }
                        ).encode("utf-8")
                    )
                if "source_id !=" in adql:
                    return _FakeResponse(
                        json.dumps(
                            {
                                "metadata": [
                                    {"name": "source_id"},
                                    {"name": "ra"},
                                    {"name": "dec"},
                                    {"name": "phot_g_mean_mag"},
                                    {"name": "parallax"},
                                    {"name": "ruwe"},
                                ],
                                "data": [
                                    [1, 150.0, -20.0 + 2.0 / 3600.0, 14.0, 1.0, 1.0],
                                    [2, 150.0, -20.0 + 6.0 / 3600.0, 15.0, 1.1, 1.0],
                                    [3, 150.0, -20.0 + 10.0 / 3600.0, 16.0, 1.2, 1.0],
                                ],
                            }
                        ).encode("utf-8")
                    )

            if url == SIMBAD_TAP_URL:
                return _FakeResponse(
                    json.dumps(
                        {
                            "metadata": [
                                {"name": "main_id"},
                                {"name": "otype"},
                                {"name": "ra"},
                                {"name": "dec"},
                            ],
                            "data": [["HD 12345", "SB*", 150.0, -20.0]],
                        }
                    ).encode("utf-8")
                )

            if url == VIZIER_TAP_URL:
                if "J/ApJ/935/L9" in adql:
                    return _FakeResponse(
                        json.dumps(
                            {
                                "metadata": [{"name": "RAJ2000"}, {"name": "DEJ2000"}, {"name": "tph"}],
                                "data": [[150.0, -20.0, 125.0]],
                            }
                        ).encode("utf-8")
                    )
                if "II/246/out" in adql:
                    return _FakeResponse(
                        json.dumps(
                            {
                                "metadata": [{"name": "RAJ2000"}, {"name": "DEJ2000"}, {"name": "Kmag"}],
                                "data": [[150.0, -20.0, 9.12]],
                            }
                        ).encode("utf-8")
                    )
                if "II/328/allwise" in adql:
                    return _FakeResponse(
                        json.dumps(
                            {
                                "metadata": [
                                    {"name": "RAJ2000"},
                                    {"name": "DEJ2000"},
                                    {"name": "W1mag"},
                                    {"name": "W2mag"},
                                ],
                                "data": [[150.0, -20.0, 9.05, 9.00]],
                            }
                        ).encode("utf-8")
                    )
                if "II/335/galex_ais" in adql:
                    return _FakeResponse(
                        json.dumps(
                            {
                                "metadata": [{"name": "RAJ2000"}, {"name": "DEJ2000"}, {"name": "NUVmag"}],
                                "data": [[150.0, -20.0, 17.8]],
                            }
                        ).encode("utf-8")
                    )

            raise AssertionError(f"Unexpected request to {url}: {adql}")

        return fake_opener

    def test_vet_sources_full_and_markdown(self) -> None:
        report = vet_sources(
            ["555000111222333444"],
            cache=self.cache,
            opener=self._mock_vet_opener(fail_spurious=False),
        )
        self.assertEqual(report["source_count"], 1)
        src = report["sources"][0]
        self.assertEqual(src["neighbors"]["count"], 3)
        self.assertAlmostEqual(src["neighbors"]["closest_arcsec"], 2.0, places=2)
        self.assertEqual(
            set(src["flags"]),
            {"HIGH_RUWE", "NSS_ORBIT", "SPURIOUS", "CROWDED", "CLOSE_NEIGHBOR", "BJ22_MATCH"},
        )
        md = format_vet_markdown(report)
        self.assertIn("555000111222333444", md)
        self.assertIn("HD 12345", md)
        self.assertIn("MATCH (1)", md)
        self.assertIn("9.12", md)

    def test_vet_graceful_degradation_on_table_error(self) -> None:
        report = vet_sources(
            ["555000111222333444"],
            cache=self.cache,
            opener=self._mock_vet_opener(fail_spurious=True),
        )
        self.assertIsNotNone(report["table_errors"]["spurious_signal"])
        self.assertNotIn("SPURIOUS", report["sources"][0]["flags"])
        self.assertIn("HIGH_RUWE", report["sources"][0]["flags"])


class TestCLISmoke(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "cli_cache.sqlite")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _run_cli(self, argv: list[str], opener: Any = None) -> tuple[int, str]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(argv, opener=opener)
        return rc, buf.getvalue()

    def test_cli_stats_and_tap_smoke(self) -> None:
        def fake_opener(req: Any, timeout: float = 10.0) -> _FakeResponse:
            return _FakeResponse(
                json.dumps(
                    {
                        "metadata": [{"name": "source_id"}],
                        "data": [[424242]],
                    }
                ).encode("utf-8")
            )

        rc1, out1 = self._run_cli(
            ["tap", "--cache", self.db_path, "-q", "SELECT TOP 1 source_id FROM gaiadr4.gaia_source"],
            opener=fake_opener,
        )
        self.assertEqual(rc1, 0)
        parsed = json.loads(out1)
        self.assertEqual(parsed["rows"][0]["source_id"], 424242)

        rc2, out2 = self._run_cli(["stats", "--cache", self.db_path, "--format", "json"])
        self.assertEqual(rc2, 0)
        st = json.loads(out2)
        self.assertEqual(st["total_entries"], 1)
        self.assertEqual(st["writes"], 1)

    def test_cli_prior_art_smoke(self) -> None:
        def fake_opener(req: Any, timeout: float = 10.0) -> _FakeResponse:
            return _FakeResponse(json.dumps({"hits": {"hits": []}}).encode("utf-8"))

        rc, out = self._run_cli(
            [
                "prior-art",
                "--cache",
                self.db_path,
                "--source-id",
                "123456789",
                "--no-topic",
                "--format",
                "json",
            ],
            opener=fake_opener,
        )
        self.assertEqual(rc, 0)
        parsed = json.loads(out)
        self.assertEqual(parsed["status"], "NO_PRIOR_ART_FOUND")


if __name__ == "__main__":
    unittest.main()
