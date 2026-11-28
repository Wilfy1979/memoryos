"""Unit tests for src/memoryos/wayback_machine.py (100% offline-safe)."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
import urllib.error
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.memoryos.wayback_machine import (
    build_wayback_raw_url,
    classify_media_type,
    export_share_bundle,
    extract_preserved_info,
    list_recovered_bundles,
    recover_snapshots,
    scan_cdx,
    summarize_with_mistral,
)


def _mock_urlopen_response(payload: bytes) -> MagicMock:
    """Create a context-manager mock compatible with urllib.request.urlopen."""
    resp = MagicMock()
    resp.read.return_value = payload
    cm = MagicMock()
    cm.__enter__.return_value = resp
    cm.__exit__.return_value = False
    return cm


class TestClassifyMediaType(unittest.TestCase):
    def test_extensions(self) -> None:
        self.assertEqual(classify_media_type("https://example.com/tracks/demo.mp3"), "audio")
        self.assertEqual(classify_media_type("https://example.com/video/clip.mp4"), "video")
        self.assertEqual(classify_media_type("https://example.com/img/cover.jpg"), "image")
        self.assertEqual(classify_media_type("https://example.com/index.html"), "html")
        self.assertEqual(classify_media_type("https://example.com/notes/liner.pdf"), "document")
        self.assertEqual(classify_media_type("https://example.com/files/pack.zip"), "archive")

    def test_mime_fallbacks_and_other(self) -> None:
        self.assertEqual(classify_media_type("https://example.com/stream?id=1", "audio/mpeg; charset=utf-8"), "audio")
        self.assertEqual(classify_media_type("https://example.com/stream?id=2", "video/mp4"), "video")
        self.assertEqual(classify_media_type("https://example.com/asset?id=3", "image/png"), "image")
        self.assertEqual(classify_media_type("https://example.com/page", "text/html"), "html")
        self.assertEqual(classify_media_type("https://example.com/doc", "application/pdf"), "document")
        self.assertEqual(classify_media_type("https://example.com/bundle", "application/zip"), "archive")
        self.assertEqual(classify_media_type("https://example.com/blob.bin", "application/octet-stream"), "other")


class TestBuildWaybackRawUrl(unittest.TestCase):
    def test_valid_id_raw_url(self) -> None:
        url = build_wayback_raw_url("20040512103000", "http://www.pauldraper.org/index.html")
        self.assertEqual(url, "https://web.archive.org/web/20040512103000id_/http://www.pauldraper.org/index.html")

        short_ts_url = build_wayback_raw_url("2004", "https://example.com/audio/song.mp3")
        self.assertEqual(short_ts_url, "https://web.archive.org/web/2004id_/https://example.com/audio/song.mp3")

    def test_invalid_timestamp_raises(self) -> None:
        for bad_ts in ("", "abc", "200", "2004051210300099", "2004-05-12"):
            with self.assertRaises(ValueError):
                build_wayback_raw_url(bad_ts, "https://example.com/")

    def test_non_http_url_raises(self) -> None:
        for bad_url in ("", "ftp://example.com/file.mp3", "file:///etc/passwd", "javascript:alert(1)", "example.com"):
            with self.assertRaises(ValueError):
                build_wayback_raw_url("20040512", bad_url)


class TestScanCdx(unittest.TestCase):
    def test_deduplication_counts_and_filter(self) -> None:
        cdx_rows = [
            ["timestamp", "original", "mimetype", "statuscode", "digest", "length"],
            ["20040512000001", "http://example.com/index.html", "text/html", "200", "DIGEST_HTML", "1200"],
            ["20040601000001", "http://example.com/index.html", "text/html", "200", "DIGEST_HTML", "1200"],
            ["20040512000002", "http://example.com/audio/track1.mp3", "audio/mpeg", "200", "DIGEST_MP3", "450000"],
            ["20040512000003", "http://example.com/img/band.jpg", "image/jpeg", "200", "DIGEST_JPG", "32000"],
        ]
        payload = json.dumps(cdx_rows).encode("utf-8")

        with patch("src.memoryos.wayback_machine.urllib.request.urlopen", return_value=_mock_urlopen_response(payload)):
            res_all = scan_cdx("example.com", media_filter="all")

        self.assertTrue(res_all["ok"])
        self.assertEqual(res_all["query"], "example.com/*")
        self.assertEqual(res_all["count"], 3)
        self.assertEqual(res_all["counts_by_type"], {"html": 1, "audio": 1, "image": 1})
        self.assertEqual(
            res_all["snapshots"][1]["raw_url"],
            "https://web.archive.org/web/20040512000002id_/http://example.com/audio/track1.mp3",
        )

        with patch("src.memoryos.wayback_machine.urllib.request.urlopen", return_value=_mock_urlopen_response(payload)):
            res_audio = scan_cdx("example.com", media_filter="audio")

        self.assertTrue(res_audio["ok"])
        self.assertEqual(res_audio["count"], 1)
        self.assertEqual(res_audio["counts_by_type"], {"audio": 1})
        self.assertEqual(res_audio["snapshots"][0]["media_type"], "audio")

    def test_url_error_handled_gracefully(self) -> None:
        with patch(
            "src.memoryos.wayback_machine.urllib.request.urlopen",
            side_effect=urllib.error.URLError("offline"),
        ):
            res = scan_cdx("example.com")

        self.assertFalse(res["ok"])
        self.assertEqual(res["count"], 0)
        self.assertEqual(res["snapshots"], [])
        self.assertIn("offline", res["error"])

    def test_full_wayback_snapshot_url_unwrapped_and_pinned(self) -> None:
        full_wb = "https://web.archive.org/web/20070806165752/http://www.pauldraper-music.co.uk/mansunnews.html"
        with patch(
            "src.memoryos.wayback_machine.urllib.request.urlopen",
            side_effect=urllib.error.URLError("cdx timeout"),
        ):
            res = scan_cdx(full_wb)
        self.assertTrue(res["ok"])
        self.assertEqual(res["query"], "http://www.pauldraper-music.co.uk/mansunnews.html")
        self.assertEqual(res["count"], 1)
        self.assertEqual(res["snapshots"][0]["timestamp"], "20070806165752")
        self.assertEqual(
            res["snapshots"][0]["raw_url"],
            "https://web.archive.org/web/20070806165752id_/http://www.pauldraper-music.co.uk/mansunnews.html",
        )


class TestExtractPreservedInfo(unittest.TestCase):
    def test_preservation_mode_headings_scripts_and_media(self) -> None:
        sample_html = """<!DOCTYPE html>
<html>
<head>
  <title>Mansun Archive</title>
  <style>.hidden { display: none; } /* .:Ignore Style:. */</style>
  <script>var x = "REMEMBER THE SOUND"; console.log("ignored");</script>
</head>
<body>
  <h1>.:Grind Videos and MP3s:.</h1>
  <p><b>.:Six Early Version And Notes By Paul:.</b></p>
  <div>REMEMBER THE SOUND</div>
  <p>KEEP THE CONNECTION</p>
  <a href="media/track01.mp3">Track 01</a>
  <a href="/videos/live.mp4">Live Clip</a>
  <img src="images/flyer.jpg" alt="Flyer" />
</body>
</html>"""

        info = extract_preserved_info(sample_html, base_url="http://www.mansun.co.uk/archive/index.html")
        self.assertEqual(info["title"], "Mansun Archive")

        heading_texts = [h["text"] for h in info["headings"]]
        self.assertIn(".:Grind Videos and MP3s:.", heading_texts)
        self.assertIn(".:Six Early Version And Notes By Paul:.", heading_texts)
        self.assertIn("REMEMBER THE SOUND", heading_texts)
        self.assertIn("KEEP THE CONNECTION", heading_texts)

        # Ensure script/style contents are ignored
        joined_blocks = "\n".join(info["text_blocks"])
        self.assertNotIn("console.log", joined_blocks)
        self.assertNotIn("display: none", joined_blocks)
        self.assertNotIn(".:Ignore Style:.", heading_texts)

        # Media links extracted and resolved against base_url
        self.assertIn("http://www.mansun.co.uk/archive/media/track01.mp3", info["media_urls"])
        self.assertIn("http://www.mansun.co.uk/videos/live.mp4", info["media_urls"])
        self.assertIn("http://www.mansun.co.uk/archive/images/flyer.jpg", info["media_urls"])


class TestRecoverAndExportBundle(unittest.TestCase):
    def test_recover_export_and_list_bundles(self) -> None:
        sample_html_bytes = (
            b"<html><head><title>Archive</title></head>"
            b"<body><h2>.:Grind Videos and MP3s:.</h2>"
            b"<a href='track.mp3'>MP3</a></body></html>"
        )
        sample_mp3_bytes = b"ID3\x03\x00\x00\x00\x00\x00\x10FAKE_MP3_PAYLOAD"

        snapshots = [
            {
                "timestamp": "20040512000001",
                "original": "http://example.com/index.html",
                "mimetype": "text/html",
                "media_type": "html",
            },
            {
                "timestamp": "20040512000002",
                "original": "http://example.com/track.mp3",
                "mimetype": "audio/mpeg",
                "media_type": "audio",
            },
            {
                "timestamp": "20040512000003",
                "original": "http://169.254.169.254/latest/meta-data/",
                "raw_url": "http://169.254.169.254/latest/meta-data/",
                "mimetype": "text/plain",
                "media_type": "document",
            },
        ]

        def fake_urlopen(req, timeout=25.0):
            url = req.full_url if hasattr(req, "full_url") else str(req)
            if url.endswith("index.html"):
                return _mock_urlopen_response(sample_html_bytes)
            if url.endswith("track.mp3"):
                return _mock_urlopen_response(sample_mp3_bytes)
            raise AssertionError(f"Unexpected URL requested: {url}")

        with tempfile.TemporaryDirectory() as tmpdir:
            base_dir = Path(tmpdir)
            bundle_dir = base_dir / "example_bundle"

            with patch("src.memoryos.wayback_machine.urllib.request.urlopen", side_effect=fake_urlopen):
                rec = recover_snapshots(
                    snapshots,
                    output_dir=bundle_dir,
                    domain_label="example.com",
                    download_media=True,
                )

            self.assertTrue(rec["ok"])
            self.assertEqual(rec["recovered_count"], 2)
            self.assertEqual(rec["failed_count"], 1)

            manifest_path = bundle_dir / "MANIFEST.json"
            provenance_path = bundle_dir / "PROVENANCE.md"
            self.assertTrue(manifest_path.is_file())
            self.assertTrue(provenance_path.is_file())

            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["total_files"], 2)
            self.assertEqual(len(manifest["failed"]), 1)
            self.assertIn("SSRF guard", manifest["failed"][0]["error"])

            expected_html_sha = hashlib.sha256(sample_html_bytes).hexdigest()
            expected_mp3_sha = hashlib.sha256(sample_mp3_bytes).hexdigest()
            shas = {item["media_type"]: item["sha256"] for item in manifest["items"]}
            self.assertEqual(shas["html"], expected_html_sha)
            self.assertEqual(shas["audio"], expected_mp3_sha)

            provenance_md = provenance_path.read_text(encoding="utf-8")
            self.assertIn(".:Grind Videos and MP3s:.", provenance_md)
            self.assertIn(expected_mp3_sha, provenance_md)

            exp = export_share_bundle(bundle_dir)
            self.assertTrue(exp["ok"])
            index_path = Path(exp["index_html"])
            zip_path = Path(exp["zip_path"])
            self.assertTrue(index_path.is_file())
            self.assertTrue(zip_path.is_file())

            index_html = index_path.read_text(encoding="utf-8")
            self.assertIn(".:Grind Videos and MP3s:.", index_html)
            self.assertIn("<audio controls", index_html)
            self.assertIn(expected_mp3_sha, index_html)

            with zipfile.ZipFile(zip_path, "r") as zf:
                names = set(zf.namelist())
                self.assertIn("MANIFEST.json", names)
                self.assertIn("PROVENANCE.md", names)
                self.assertIn("index.html", names)

            bundles = list_recovered_bundles(base_dir=base_dir)
            self.assertEqual(len(bundles), 1)
            self.assertEqual(bundles[0]["bundle_id"], "example_bundle")
            self.assertTrue(bundles[0]["has_index_html"])
            self.assertTrue(bundles[0]["has_zip"])
            self.assertEqual(bundles[0]["total_files"], 2)


class TestSummarizeWithMistral(unittest.TestCase):
    def test_mistral_success(self) -> None:
        preserved = {
            "title": "Mansun Archive",
            "headings": [{"tag": "h1", "text": ".:Grind Videos and MP3s:."}],
            "media_urls": ["http://example.com/track.mp3"],
            "text_blocks": ["REMEMBER THE SOUND"],
        }
        mock_response = {
            "content": "Summary preserving .:Grind Videos and MP3s:. with 1 MP3.",
            "model": "nv:mistralai/mistral-large-2-instruct",
            "error_flag": False,
            "usage": {"offline": False},
        }
        with patch("src.memoryos.router.route_task", return_value=mock_response) as mock_route:
            res = summarize_with_mistral(preserved, domain="example.com", prefer_nim=True)

        mock_route.assert_called_once()
        _, kwargs = mock_route.call_args
        self.assertEqual(kwargs["forced_model"], "nv:mistralai/mistral-large-2-instruct")
        self.assertTrue(res["ok"])
        self.assertEqual(res["provider"], "nvidia-nim")
        self.assertEqual(res["model"], "nv:mistralai/mistral-large-2-instruct")
        self.assertIn(".:Grind Videos and MP3s:.", res["summary"])

    def test_offline_and_exception_fallback(self) -> None:
        preserved = {
            "title": "Mansun Archive",
            "headings": [{"tag": "h1", "text": ".:Six Early Version And Notes By Paul:."}],
            "media_urls": ["http://example.com/track.mp3"],
            "text_blocks": ["KEEP THE CONNECTION"],
        }

        with patch("src.memoryos.router.route_task", side_effect=RuntimeError("router unavailable")):
            res_exc = summarize_with_mistral(preserved, domain="example.com")

        self.assertTrue(res_exc["ok"])
        self.assertEqual(res_exc["provider"], "local-fallback")
        self.assertEqual(res_exc["model"], "deterministic")
        self.assertIn(".:Six Early Version And Notes By Paul:.", res_exc["summary"])

        offline_resp = {"content": "[OFFLINE] no provider", "error_flag": True, "usage": {"offline": True}}
        with patch("src.memoryos.router.route_task", return_value=offline_resp):
            res_off = summarize_with_mistral(preserved, domain="example.com")

        self.assertTrue(res_off["ok"])
        self.assertEqual(res_off["provider"], "local-fallback")
        self.assertIn("KEEP THE CONNECTION", res_off["summary"])


if __name__ == "__main__":
    unittest.main()
