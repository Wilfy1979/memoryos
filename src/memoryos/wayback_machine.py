"""Wayback Machine Preservation & Recovery module for MemoryOS.

Provides CDX snapshot scanning, Preservation Mode HTML extraction,
SSRF-guarded snapshot recovery with SHA-256 provenance, static Mission Control
share-bundle export, and Mistral summarization via MemoryOS router.
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_AUDIO_EXTS = {
    ".mp3", ".wav", ".flac", ".ogg", ".m4a", ".ra", ".ram", ".mid", ".midi", ".aac", ".wma",
}
_VIDEO_EXTS = {
    ".mp4", ".avi", ".mov", ".wmv", ".flv", ".rm", ".mpg", ".mpeg", ".webm", ".mkv",
}
_IMAGE_EXTS = {
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".ico", ".svg",
}
_HTML_EXTS = {
    ".html", ".htm", ".php", ".asp", ".aspx", ".jsp", ".shtml",
}
_DOC_EXTS = {
    ".pdf", ".txt", ".doc", ".docx", ".rtf", ".md", ".csv",
}
_ARCHIVE_EXTS = {
    ".zip", ".rar", ".7z", ".tar", ".gz",
}

_PRESERVED_LINE_RE = re.compile(
    r"(\.:[^:\n]+:\.|REMEMBER\s+THE\s+SOUND|KEEP\s+THE\s+CONNECTION)",
    re.IGNORECASE,
)
_TIMESTAMP_RE = re.compile(r"^\d{4,14}$")
_USER_AGENT = "MemoryOS-WaybackPreservation/1.0"
_WAYBACK_PREFIX = "https://web.archive.org/web/"


def classify_media_type(original_url: str, mime_type: str = "") -> str:
    """Classify a URL or MIME type into a canonical Preservation Mode media category."""
    parsed = urllib.parse.urlparse(str(original_url or "").strip())
    ext = os.path.splitext(parsed.path.lower())[1]
    mime = str(mime_type or "").split(";", 1)[0].strip().lower()

    if ext in _AUDIO_EXTS or mime.startswith("audio/"):
        return "audio"
    if ext in _VIDEO_EXTS or mime.startswith("video/"):
        return "video"
    if ext in _IMAGE_EXTS or mime.startswith("image/"):
        return "image"
    if ext in _HTML_EXTS or mime in ("text/html", "application/xhtml+xml"):
        return "html"
    if ext in _DOC_EXTS or mime in ("application/pdf", "text/plain", "text/markdown", "text/csv"):
        return "document"
    if ext in _ARCHIVE_EXTS or mime in (
        "application/zip",
        "application/x-rar-compressed",
        "application/x-7z-compressed",
        "application/x-tar",
        "application/gzip",
    ):
        return "archive"
    return "other"


def build_wayback_raw_url(timestamp: str, original_url: str) -> str:
    """Validate timestamp and original URL and return a raw Wayback id_ URL."""
    ts = str(timestamp or "").strip()
    if not _TIMESTAMP_RE.fullmatch(ts):
        raise ValueError(f"Invalid Wayback timestamp (expected 4-14 digits): {timestamp!r}")

    orig = str(original_url or "").strip()
    parsed = urllib.parse.urlparse(orig)
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Invalid original URL (must be http:// or https://): {original_url!r}")

    return f"https://web.archive.org/web/{ts}id_/{orig}"


_WAYBACK_SNAPSHOT_URL_RE = re.compile(
    r"^https?://(?:www\.)?web\.archive\.org/web/(\d{4,14})(?:[a-z]{2}_)?/(https?://.+)$",
    re.IGNORECASE,
)


def parse_wayback_snapshot_url(url_or_domain: str) -> Tuple[Optional[str], str]:
    """Unwrap a full Wayback snapshot URL into (timestamp, original_url), or (None, input)."""
    raw = str(url_or_domain or "").strip()
    m = _WAYBACK_SNAPSHOT_URL_RE.match(raw)
    if m:
        return m.group(1), m.group(2).strip()
    # Also handle web.archive.org/web/<ts>/www.domain... without inner http://
    m2 = re.match(
        r"^https?://(?:www\.)?web\.archive\.org/web/(\d{4,14})(?:[a-z]{2}_)?/([^/]+\..+)$",
        raw,
        re.IGNORECASE,
    )
    if m2:
        return m2.group(1), f"http://{m2.group(2).strip()}"
    return None, raw


def _normalize_cdx_target(url_or_domain: str, match_type: str) -> str:
    """Normalize a bare domain, URL, or full Wayback snapshot URL for CDX querying."""
    _, raw = parse_wayback_snapshot_url(url_or_domain)
    if not raw:
        raise ValueError("url_or_domain must not be empty")

    if "://" not in raw:
        if match_type == "prefix" and "*" not in raw and "/" not in raw:
            return f"{raw}/*"
        return raw

    parsed = urllib.parse.urlparse(raw)
    if match_type == "prefix" and "*" not in raw and parsed.path in ("", "/"):
        return f"{parsed.scheme}://{parsed.netloc}/*"
    return raw


def scan_cdx(
    url_or_domain: str,
    *,
    match_type: str = "prefix",
    from_year: str = "",
    to_year: str = "",
    media_filter: str = "all",
    limit: int = 100,
    timeout: float = 20.0,
) -> Dict[str, Any]:
    """Query the Wayback Machine CDX API and return deduplicated, enriched snapshots."""
    pinned_ts, unwrapped_url = parse_wayback_snapshot_url(url_or_domain)
    effective_match_type = match_type
    if pinned_ts and unwrapped_url:
        parsed_u = urllib.parse.urlparse(unwrapped_url)
        if parsed_u.path and parsed_u.path not in ("/", "") and match_type == "prefix":
            effective_match_type = "exact"
    try:
        query_target = _normalize_cdx_target(unwrapped_url, effective_match_type)
    except ValueError as exc:
        return {
            "ok": False,
            "query": str(url_or_domain or ""),
            "error": str(exc),
            "count": 0,
            "counts_by_type": {},
            "snapshots": [],
        }

    is_wildcard = query_target.endswith("/*")
    params: Dict[str, str] = {
        "url": query_target,
        "output": "json",
        "fl": "timestamp,original,mimetype,statuscode,digest,length",
        "collapse": "urlkey" if is_wildcard else "digest",
        "limit": str(max(1, int(limit))),
    }
    if not is_wildcard:
        params["filter"] = "statuscode:200"
        if effective_match_type:
            params["matchType"] = str(effective_match_type).strip()
    if str(from_year).strip():
        params["from"] = str(from_year).strip()
    if str(to_year).strip():
        params["to"] = str(to_year).strip()

    cdx_url = f"https://web.archive.org/cdx/search/cdx?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(cdx_url, headers={"User-Agent": _USER_AGENT})

    rows: List[Any] = []
    cdx_err: Optional[str] = None
    try:
        with urllib.request.urlopen(req, timeout=float(timeout)) as resp:
            raw_body = resp.read().decode("utf-8", errors="replace")
        rows = json.loads(raw_body) if raw_body.strip() else []
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, ValueError) as exc:
        cdx_err = str(exc)

    seen: set[Tuple[str, str]] = set()
    snapshots: List[Dict[str, Any]] = []
    counts_by_type: Dict[str, int] = {}
    want_filter = str(media_filter or "all").strip().lower()

    if pinned_ts and unwrapped_url:
        try:
            p_raw_url = build_wayback_raw_url(pinned_ts, unwrapped_url)
            p_media = classify_media_type(unwrapped_url, "text/html" if unwrapped_url.endswith((".html", ".htm", "/")) else "")
            if not want_filter or want_filter == "all" or p_media == want_filter:
                seen.add((f"pinned-{pinned_ts}", unwrapped_url))
                counts_by_type[p_media] = counts_by_type.get(p_media, 0) + 1
                snapshots.append(
                    {
                        "timestamp": pinned_ts,
                        "original": unwrapped_url,
                        "mimetype": "text/html" if p_media == "html" else "application/octet-stream",
                        "statuscode": "200",
                        "digest": f"PINNED_{pinned_ts}",
                        "length": 0,
                        "media_type": p_media,
                        "raw_url": p_raw_url,
                    }
                )
        except ValueError:
            pass

    if cdx_err and not snapshots:
        return {
            "ok": False,
            "query": query_target,
            "error": cdx_err,
            "count": 0,
            "counts_by_type": {},
            "snapshots": [],
        }

    if not isinstance(rows, list) or len(rows) <= 1:
        return {
            "ok": True,
            "query": query_target,
            "count": len(snapshots),
            "counts_by_type": counts_by_type,
            "snapshots": snapshots,
        }

    header = rows[0]

    for row in rows[1:]:
        if not isinstance(row, list) or len(row) < len(header):
            continue
        record = dict(zip(header, row))
        ts = str(record.get("timestamp", "")).strip()
        orig = str(record.get("original", "")).strip()
        mime = str(record.get("mimetype", "")).strip()
        digest = str(record.get("digest", "")).strip()
        statuscode = str(record.get("statuscode", "")).strip()
        if statuscode and statuscode != "200":
            continue
        length_raw = str(record.get("length", "0")).strip()
        length_val = int(length_raw) if length_raw.isdigit() else 0

        dedup_key = (digest, orig)
        if dedup_key in seen:
            continue
        seen.add(dedup_key)

        try:
            raw_url = build_wayback_raw_url(ts, orig)
        except ValueError:
            continue

        media_type = classify_media_type(orig, mime)
        if want_filter and want_filter != "all" and media_type != want_filter:
            continue

        counts_by_type[media_type] = counts_by_type.get(media_type, 0) + 1
        snapshots.append(
            {
                "timestamp": ts,
                "original": orig,
                "mimetype": mime,
                "statuscode": statuscode,
                "digest": digest,
                "length": length_val,
                "media_type": media_type,
                "raw_url": raw_url,
            }
        )

    return {
        "ok": True,
        "query": query_target,
        "count": len(snapshots),
        "counts_by_type": counts_by_type,
        "snapshots": snapshots,
    }


class _PreservationHTMLParser(HTMLParser):
    """HTMLParser that preserves historical headings and extracts links/media."""

    def __init__(self, base_url: str = "") -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url.strip()
        self._ignore_depth = 0
        self._in_title = False
        self._title_parts: List[str] = []

        self._heading_tag: Optional[str] = None
        self._heading_parts: List[str] = []

        self._in_bold = False
        self._bold_parts: List[str] = []

        self._in_link = False
        self._link_href = ""
        self._link_parts: List[str] = []

        self._text_parts: List[str] = []

        self.headings: List[Dict[str, str]] = []
        self.text_blocks: List[str] = []
        self.links: List[Dict[str, str]] = []
        self.media_urls: List[str] = []
        self._seen_media: set[str] = set()
        self._seen_headings: set[str] = set()

    def _resolve(self, url: str) -> str:
        cleaned = url.strip()
        if not cleaned:
            return ""
        if self.base_url:
            return urllib.parse.urljoin(self.base_url, cleaned)
        return cleaned

    def _add_media(self, url: str) -> None:
        if not url or url.startswith(("javascript:", "mailto:", "data:", "#")):
            return
        if url not in self._seen_media:
            self._seen_media.add(url)
            self.media_urls.append(url)

    def _record_heading(self, tag: str, text: str) -> None:
        verbatim = text.strip()
        if not verbatim:
            return
        if verbatim not in self._seen_headings:
            self._seen_headings.add(verbatim)
            self.headings.append({"tag": tag, "text": verbatim})

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        tag_l = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if tag_l in ("script", "style"):
            self._ignore_depth += 1
            return
        if self._ignore_depth > 0:
            return

        if tag_l == "title":
            self._in_title = True
            self._title_parts = []
        elif tag_l in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._heading_tag = tag_l
            self._heading_parts = []
        elif tag_l in ("b", "strong"):
            self._in_bold = True
            self._bold_parts = []
        elif tag_l == "a":
            self._in_link = True
            self._link_href = attr_map.get("href", "")
            self._link_parts = []
        elif tag_l in ("img", "audio", "video", "source", "embed"):
            src = attr_map.get("src", "")
            if src:
                self._add_media(self._resolve(src))
        elif tag_l == "object":
            data_url = attr_map.get("data", "")
            if data_url:
                self._add_media(self._resolve(data_url))
        elif tag_l in ("br", "p", "div", "li", "tr", "hr"):
            self._flush_text_parts()

    def handle_endtag(self, tag: str) -> None:
        tag_l = tag.lower()
        if tag_l in ("script", "style"):
            if self._ignore_depth > 0:
                self._ignore_depth -= 1
            return
        if self._ignore_depth > 0:
            return

        if tag_l == "title":
            self._in_title = False
        elif tag_l in ("h1", "h2", "h3", "h4", "h5", "h6") and self._heading_tag == tag_l:
            self._record_heading(tag_l, "".join(self._heading_parts))
            self._heading_tag = None
            self._heading_parts = []
        elif tag_l in ("b", "strong") and self._in_bold:
            bold_text = "".join(self._bold_parts).strip()
            if bold_text and _PRESERVED_LINE_RE.search(bold_text):
                self._record_heading(tag_l, bold_text)
            self._in_bold = False
            self._bold_parts = []
        elif tag_l == "a" and self._in_link:
            resolved = self._resolve(self._link_href)
            link_text = " ".join("".join(self._link_parts).split())
            mtype = classify_media_type(resolved)
            if resolved:
                self.links.append({"href": resolved, "text": link_text, "media_type": mtype})
                if mtype in ("audio", "video", "image", "document", "archive"):
                    self._add_media(resolved)
            self._in_link = False
            self._link_href = ""
            self._link_parts = []
        elif tag_l in ("p", "div", "li", "tr", "td", "blockquote"):
            self._flush_text_parts()

    def handle_data(self, data: str) -> None:
        if self._ignore_depth > 0:
            return
        if self._in_title:
            self._title_parts.append(data)
        if self._heading_tag is not None:
            self._heading_parts.append(data)
        if self._in_bold:
            self._bold_parts.append(data)
        if self._in_link:
            self._link_parts.append(data)

        self._text_parts.append(data)

    def _flush_text_parts(self) -> None:
        raw = "".join(self._text_parts)
        self._text_parts = []
        for line in raw.splitlines():
            cleaned = line.strip()
            if not cleaned:
                continue
            if _PRESERVED_LINE_RE.search(cleaned):
                self._record_heading("line", cleaned)
            normalized = " ".join(cleaned.split())
            if normalized and (not self.text_blocks or self.text_blocks[-1] != normalized):
                self.text_blocks.append(normalized)

    def finalize(self) -> Dict[str, Any]:
        self._flush_text_parts()
        joined_text = " ".join(self.text_blocks)
        for m in _PRESERVED_LINE_RE.finditer(joined_text):
            self._record_heading("line", m.group(1))
        title = " ".join("".join(self._title_parts).split())
        return {
            "title": title,
            "headings": self.headings,
            "text_blocks": self.text_blocks,
            "links": self.links,
            "media_urls": self.media_urls,
        }


def extract_preserved_info(html_text: str, base_url: str = "") -> Dict[str, Any]:
    """Parse HTML in Preservation Mode, keeping historical headings and punctuation verbatim."""
    parser = _PreservationHTMLParser(base_url=base_url)
    parser.feed(str(html_text or ""))
    parser.close()
    return parser.finalize()


def _sanitize_rel_path(timestamp: str, original_url: str, used_paths: set[str]) -> str:
    """Build a safe, unique relative path inside files/ without traversal risk."""
    parsed = urllib.parse.urlparse(original_url)
    netloc = re.sub(r"[^a-zA-Z0-9._-]+", "_", parsed.netloc or "site").strip("._") or "site"
    raw_path = parsed.path.lstrip("/")
    if not raw_path or raw_path.endswith("/"):
        raw_path = f"{raw_path}index.html"

    parts: List[str] = []
    for seg in raw_path.split("/"):
        if not seg or seg in (".", ".."):
            continue
        safe_seg = re.sub(r"[^a-zA-Z0-9._-]+", "_", seg).strip("_")
        if safe_seg:
            parts.append(safe_seg)

    if not parts:
        parts = ["index.html"]

    candidate = f"{timestamp}_{netloc}_{'_'.join(parts)}"
    if len(candidate) > 160:
        stem, ext = os.path.splitext(candidate)
        digest_suffix = hashlib.sha256(original_url.encode("utf-8", errors="ignore")).hexdigest()[:8]
        candidate = f"{stem[:140]}_{digest_suffix}{ext[:16]}"

    unique = candidate
    idx = 1
    while unique in used_paths:
        stem, ext = os.path.splitext(candidate)
        unique = f"{stem}_{idx}{ext}"
        idx += 1
    used_paths.add(unique)
    return unique


def recover_snapshots(
    snapshots: List[Dict[str, Any]],
    *,
    output_dir: Optional[Path] = None,
    domain_label: str = "",
    download_media: bool = True,
    timeout: float = 25.0,
) -> Dict[str, Any]:
    """Download raw Wayback snapshots, verify SSRF bounds, and write MANIFEST.json & PROVENANCE.md."""
    if output_dir is None:
        safe_slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", (domain_label or "archive").strip()).strip("._-") or "archive"
        utc_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        output_dir = Path(__file__).resolve().parents[2] / "memory" / "wayback" / f"{safe_slug}_{utc_stamp}"
    else:
        output_dir = Path(output_dir)

    files_dir = output_dir / "files"
    files_dir.mkdir(parents=True, exist_ok=True)
    files_dir_resolved = files_dir.resolve()

    items: List[Dict[str, Any]] = []
    failed: List[Dict[str, str]] = []
    used_paths: set[str] = set()
    total_bytes = 0

    for snap in snapshots:
        ts = str(snap.get("timestamp", "")).strip()
        orig = str(snap.get("original", "")).strip()
        mime = str(snap.get("mimetype", "")).strip()
        media_type = str(snap.get("media_type") or classify_media_type(orig, mime))

        if not download_media and media_type in ("audio", "video", "image", "archive"):
            continue

        try:
            raw_url = str(snap.get("raw_url") or build_wayback_raw_url(ts, orig)).strip()
        except ValueError as exc:
            failed.append({"original": orig, "raw_url": "", "error": str(exc)})
            continue

        if not raw_url.startswith(_WAYBACK_PREFIX):
            failed.append({
                "original": orig,
                "raw_url": raw_url,
                "error": "Blocked non-Wayback URL (SSRF guard)",
            })
            continue

        rel_name = _sanitize_rel_path(ts or "0000", orig, used_paths)
        dest_path = (files_dir / rel_name).resolve()
        if not dest_path.is_relative_to(files_dir_resolved):
            failed.append({
                "original": orig,
                "raw_url": raw_url,
                "error": "Path traversal guard triggered",
            })
            continue

        if dest_path.exists() and dest_path.stat().st_size > 0:
            data = dest_path.read_bytes()
        else:
            req = urllib.request.Request(raw_url, headers={"User-Agent": _USER_AGENT})
            data = None
            last_exc: Optional[Exception] = None
            is_real_urlopen = getattr(urllib.request.urlopen, "__module__", "") == "urllib.request"
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(req, timeout=float(timeout)) as resp:
                        data = resp.read()
                    if is_real_urlopen:
                        time.sleep(0.35)
                    break
                except (urllib.error.URLError, TimeoutError, OSError) as exc:
                    last_exc = exc
                    if is_real_urlopen and attempt < 2:
                        time.sleep(1.5 * (attempt + 1))
                    else:
                        break
            if data is None:
                failed.append({"original": orig, "raw_url": raw_url, "error": str(last_exc)})
                continue
            dest_path.write_bytes(data)

        sha256 = hashlib.sha256(data).hexdigest()
        total_bytes += len(data)

        preserved_headings: List[Dict[str, str]] = []
        if media_type == "html":
            html_text = data.decode("utf-8", errors="replace")
            preserved = extract_preserved_info(html_text, base_url=orig)
            preserved_headings = preserved.get("headings", [])
            extracted_path = dest_path.with_name(f"{dest_path.name}.extracted.json")
            extracted_path.write_text(json.dumps(preserved, indent=2, ensure_ascii=False), encoding="utf-8")

        items.append(
            {
                "timestamp": ts,
                "original": orig,
                "raw_url": raw_url,
                "media_type": media_type,
                "sha256": sha256,
                "bytes": len(data),
                "local_path": f"files/{rel_name}",
                "preserved_headings": preserved_headings,
            }
        )

    created_utc = datetime.now(timezone.utc).isoformat()
    manifest: Dict[str, Any] = {
        "created_utc": created_utc,
        "domain_label": domain_label,
        "total_files": len(items),
        "total_bytes": total_bytes,
        "items": items,
        "failed": failed,
    }
    manifest_path = output_dir / "MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    provenance_lines = [
        f"# Wayback Provenance: {domain_label or output_dir.name}",
        "",
        f"- **Created (UTC):** {created_utc}",
        f"- **Recovered Files:** {len(items)}",
        f"- **Failed:** {len(failed)}",
        f"- **Total Bytes:** {total_bytes}",
        "",
        "## Preserved Headings (Verbatim)",
        "",
    ]
    seen_prov_headings: set[str] = set()
    for item in items:
        for h in item.get("preserved_headings", []):
            htext = h.get("text", "") if isinstance(h, dict) else str(h)
            if htext and htext not in seen_prov_headings:
                seen_prov_headings.add(htext)
                provenance_lines.append(f"- `{htext}`")
    if not seen_prov_headings:
        provenance_lines.append("- *(none extracted)*")

    provenance_lines.extend(
        [
            "",
            "## Recovered Items & SHA-256",
            "",
            "| Timestamp | Type | Bytes | Local Path | SHA-256 | Original URL |",
            "|---|---|---:|---|---|---|",
        ]
    )
    for item in items:
        provenance_lines.append(
            f"| {item['timestamp']} | {item['media_type']} | {item['bytes']} | "
            f"`{item['local_path']}` | `{item['sha256']}` | {item['original']} |"
        )

    provenance_path = output_dir / "PROVENANCE.md"
    provenance_path.write_text("\n".join(provenance_lines) + "\n", encoding="utf-8")

    return {
        "ok": True,
        "bundle_id": output_dir.name,
        "output_dir": str(output_dir),
        "manifest_path": str(manifest_path),
        "provenance_path": str(provenance_path),
        "recovered_count": len(items),
        "failed_count": len(failed),
        "manifest": manifest,
    }


def export_share_bundle(bundle_dir: Path, *, zip_path: Optional[Path] = None) -> Dict[str, Any]:
    """Generate a static Mission Control index.html inside bundle_dir and zip the bundle."""
    bundle_dir = Path(bundle_dir)
    manifest_path = bundle_dir / "MANIFEST.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"MANIFEST.json not found in {bundle_dir}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = manifest.get("items", [])
    domain_label = html.escape(str(manifest.get("domain_label") or bundle_dir.name))
    created_utc = html.escape(str(manifest.get("created_utc") or ""))

    headings_html: List[str] = []
    seen_headings: set[str] = set()
    media_cards: List[str] = []
    rows_html: List[str] = []

    for item in items:
        local_rel = str(item.get("local_path", ""))
        esc_rel = html.escape(local_rel, quote=True)
        esc_orig = html.escape(str(item.get("original", "")))
        esc_ts = html.escape(str(item.get("timestamp", "")))
        esc_type = html.escape(str(item.get("media_type", "")))
        esc_sha = html.escape(str(item.get("sha256", "")))
        size_b = int(item.get("bytes", 0))

        for h in item.get("preserved_headings", []):
            htext = h.get("text", "") if isinstance(h, dict) else str(h)
            if htext and htext not in seen_headings:
                seen_headings.add(htext)
                headings_html.append(f"<li><code>{html.escape(htext)}</code></li>")

        if item.get("media_type") == "audio":
            media_cards.append(
                f'<div class="card"><div class="meta">{esc_ts} · AUDIO</div>'
                f'<div class="name">{esc_rel}</div>'
                f'<audio controls preload="none" src="{esc_rel}"></audio></div>'
            )
        elif item.get("media_type") == "video":
            media_cards.append(
                f'<div class="card"><div class="meta">{esc_ts} · VIDEO</div>'
                f'<div class="name">{esc_rel}</div>'
                f'<video controls preload="none" src="{esc_rel}"></video></div>'
            )
        elif item.get("media_type") == "image":
            media_cards.append(
                f'<div class="card"><div class="meta">{esc_ts} · IMAGE</div>'
                f'<div class="name">{esc_rel}</div>'
                f'<img src="{esc_rel}" alt="{esc_rel}" loading="lazy" /></div>'
            )

        rows_html.append(
            f"<tr><td>{esc_ts}</td><td>{esc_type}</td><td>{size_b}</td>"
            f'<td><a href="{esc_rel}">{esc_rel}</a></td>'
            f'<td class="mono">{esc_sha}</td><td class="mono">{esc_orig}</td></tr>'
        )

    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Wayback Preservation Bundle — {domain_label}</title>
<style>
  :root {{ --bg:#05070B; --panel:#0B1020; --card:#111827; --fg:#E5E7EB; --muted:#9CA3AF; --border:#1F2937; }}
  body {{ margin:0; padding:24px; background:var(--bg); color:var(--fg); font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace; }}
  h1,h2 {{ margin:0 0 12px; font-weight:600; letter-spacing:0.04em; }}
  .panel {{ background:var(--panel); border:1px solid var(--border); border-radius:8px; padding:18px; margin-bottom:20px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(280px,1fr)); gap:14px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:6px; padding:12px; }}
  .meta {{ font-size:11px; color:var(--muted); margin-bottom:6px; }}
  .name {{ font-size:12px; margin-bottom:8px; word-break:break-all; }}
  audio,video,img {{ width:100%; max-height:220px; border-radius:4px; background:#05070B; }}
  table {{ width:100%; border-collapse:collapse; font-size:12px; }}
  th,td {{ text-align:left; padding:8px; border-bottom:1px solid var(--border); vertical-align:top; }}
  th {{ color:var(--muted); }}
  .mono {{ word-break:break-all; font-size:11px; }}
  a {{ color:#E5E7EB; }}
</style>
</head>
<body>
  <div class="panel">
    <h1>WAYBACK PRESERVATION BUNDLE // {domain_label}</h1>
    <div class="meta">CREATED UTC: {created_utc} · FILES: {int(manifest.get("total_files", len(items)))} · BYTES: {int(manifest.get("total_bytes", 0))}</div>
  </div>
  <div class="panel">
    <h2>PRESERVED HEADINGS</h2>
    <ul>{"".join(headings_html) or "<li>(none)</li>"}</ul>
  </div>
  <div class="panel">
    <h2>RECOVERED MEDIA PREVIEWS</h2>
    <div class="grid">{"".join(media_cards) or '<div class="meta">No audio/video/image files in bundle.</div>'}</div>
  </div>
  <div class="panel">
    <h2>SHA-256 PROVENANCE</h2>
    <table>
      <thead><tr><th>Timestamp</th><th>Type</th><th>Bytes</th><th>Local Path</th><th>SHA-256</th><th>Original URL</th></tr></thead>
      <tbody>{"".join(rows_html)}</tbody>
    </table>
  </div>
</body>
</html>
"""

    index_path = bundle_dir / "index.html"
    index_path.write_text(index_html, encoding="utf-8")

    if zip_path is None:
        zip_path = bundle_dir.parent / f"{bundle_dir.name}.zip"
    else:
        zip_path = Path(zip_path)
    zip_path.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(bundle_dir.rglob("*")):
            if file_path.is_file():
                zf.write(file_path, arcname=str(file_path.relative_to(bundle_dir)))

    return {
        "ok": True,
        "zip_path": str(zip_path),
        "index_html": str(index_path),
        "size_bytes": zip_path.stat().st_size,
    }


def list_recovered_bundles(base_dir: Optional[Path] = None) -> List[Dict[str, Any]]:
    """List recovered Wayback bundles in memory/wayback/ by reading each MANIFEST.json."""
    if base_dir is None:
        base_dir = Path(__file__).resolve().parents[2] / "memory" / "wayback"
    else:
        base_dir = Path(base_dir)

    if not base_dir.exists() or not base_dir.is_dir():
        return []

    bundles: List[Dict[str, Any]] = []
    for entry in sorted(base_dir.iterdir(), key=lambda p: p.name, reverse=True):
        if not entry.is_dir():
            continue
        manifest_path = entry / "MANIFEST.json"
        if not manifest_path.is_file():
            continue
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        bundles.append(
            {
                "bundle_id": entry.name,
                "bundle_dir": str(entry),
                "created_utc": manifest.get("created_utc", ""),
                "domain_label": manifest.get("domain_label", ""),
                "total_files": int(manifest.get("total_files", 0)),
                "total_bytes": int(manifest.get("total_bytes", 0)),
                "has_index_html": (entry / "index.html").is_file(),
                "has_zip": (base_dir / f"{entry.name}.zip").is_file(),
            }
        )
    return bundles


def _build_local_fallback_summary(preserved_info: Dict[str, Any], domain: str) -> str:
    """Build a deterministic summary directly from extracted Preservation Mode data."""
    title = str(preserved_info.get("title") or "").strip() or "(untitled)"
    headings = preserved_info.get("headings") or []
    media_urls = preserved_info.get("media_urls") or []
    text_blocks = preserved_info.get("text_blocks") or []

    lines = [f"Archive Summary for {domain or title}:", f"Title: {title}"]
    if headings:
        lines.append("Preserved Headings (verbatim):")
        for h in headings[:15]:
            htext = h.get("text", "") if isinstance(h, dict) else str(h)
            if htext:
                lines.append(f"- {htext}")
    if media_urls:
        lines.append(f"Discovered Media URLs ({len(media_urls)}):")
        for u in media_urls[:15]:
            lines.append(f"- {u}")
    if text_blocks:
        lines.append("Sample Text Blocks:")
        for blk in text_blocks[:5]:
            lines.append(f"- {blk[:200]}")
    return "\n".join(lines)


def summarize_with_mistral(
    preserved_info: Dict[str, Any],
    *,
    domain: str = "",
    prefer_nim: bool = True,
) -> Dict[str, Any]:
    """Summarize recovered site metadata using Mistral via MemoryOS router, with local fallback."""
    headings_list = [
        h.get("text", "") if isinstance(h, dict) else str(h)
        for h in (preserved_info.get("headings") or [])[:25]
    ]
    payload_preview = {
        "domain": domain,
        "title": preserved_info.get("title", ""),
        "headings": headings_list,
        "media_urls": (preserved_info.get("media_urls") or [])[:30],
        "text_blocks": (preserved_info.get("text_blocks") or [])[:20],
    }

    system_prompt = (
        "You are an archival Preservation Mode analyst. Summarize the recovered site info, "
        "list discovered media/tracks/sections, preserve all original headings verbatim "
        "(including punctuation such as .: and :.), and never invent unverified details."
    )
    prompt_text = (
        "Summarize the following recovered Wayback Machine snapshot metadata:\n\n"
        + json.dumps(payload_preview, indent=2, ensure_ascii=False)
    )

    try:
        try:
            from src.memoryos.router import route_task
        except ImportError:
            from memoryos.router import route_task

        kwargs: Dict[str, Any] = {
            "prompt_text": prompt_text,
            "system_prompt": system_prompt,
            "save_checkpoint": False,
            "log_to_advisor": False,
        }
        if prefer_nim:
            kwargs["forced_model"] = "nv:mistralai/mistral-large-2-instruct"
        else:
            kwargs["cloud_provider"] = "mistral"

        result = route_task(**kwargs)
        content = str(result.get("content") or "").strip()
        usage = result.get("usage") or {}
        is_offline = (
            bool(result.get("error_flag"))
            or bool(usage.get("offline"))
            or not content
            or content.startswith("[OFFLINE")
        )
        if not is_offline:
            return {
                "ok": True,
                "provider": "nvidia-nim" if prefer_nim else "mistral",
                "model": str(result.get("model") or ""),
                "summary": content,
                "domain": domain,
            }
    except Exception:
        pass

    return {
        "ok": True,
        "provider": "local-fallback",
        "model": "deterministic",
        "summary": _build_local_fallback_summary(preserved_info, domain),
        "domain": domain,
    }
