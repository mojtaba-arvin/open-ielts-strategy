#!/usr/bin/env python3
"""Build version-pinned, self-contained HTML sources for NotebookLM Website import."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
import stat
import tempfile
import zipfile
from io import BytesIO
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

PACK_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


class ImportPageError(ValueError):
    pass


def _safe_zip_name(name: str) -> str:
    if not isinstance(name, str) or not name or "\\" in name or "\x00" in name:
        raise ImportPageError("archive contains an invalid path")
    # Validate raw segments before PurePosixPath can normalize unsafe paths.
    raw_parts = name.split("/")
    if any(part in {"", ".", ".."} for part in raw_parts):
        raise ImportPageError(f"archive contains an unsafe path: {name}")
    path = PurePosixPath(name)
    if path.is_absolute() or path.as_posix() != name:
        raise ImportPageError(f"archive contains a non-canonical path: {name}")
    return name


def render_import_page(pack: dict, version: dict, archive_bytes: bytes, canonical_url: str) -> str:
    """Render a page whose visible text contains every approved Markdown source byte-for-text."""
    pack_id = pack.get("id")
    version_number = version.get("version")
    if not isinstance(pack_id, str) or not PACK_ID.fullmatch(pack_id):
        raise ImportPageError("invalid Pack ID")
    if not isinstance(version_number, str) or not SEMVER.fullmatch(version_number):
        raise ImportPageError("invalid Pack version")
    if not isinstance(canonical_url, str) or not canonical_url.startswith("https://"):
        raise ImportPageError("canonical URL must use HTTPS")
    release_url = version.get("release_url")
    parsed_release_url = urlparse(release_url) if isinstance(release_url, str) else None
    if (
        parsed_release_url is None
        or parsed_release_url.scheme != "https"
        or parsed_release_url.netloc != "github.com"
        or not parsed_release_url.path.startswith("/mojtaba-arvin/open-ielts-strategy/releases/tag/")
    ):
        raise ImportPageError("release URL must point to a GitHub Release for this repository")

    try:
        with zipfile.ZipFile(BytesIO(archive_bytes)) as archive:
            infos = archive.infolist()
            if len(infos) > 102 or sum(info.file_size for info in infos) > 50 * 1024 * 1024:
                raise ImportPageError("Pack archive exceeds the expected source-count or uncompressed-size budget")
            for info in infos:
                mode = (info.external_attr >> 16) & 0xFFFF
                file_type = stat.S_IFMT(mode)
                if stat.S_ISLNK(mode):
                    raise ImportPageError("Pack archive must not contain symbolic links")
                if info.is_dir() or file_type not in {0, stat.S_IFREG}:
                    raise ImportPageError("Pack archive may contain only regular files")
            names = [info.filename for info in infos]
            safe_names = [_safe_zip_name(name) for name in names]
            if len(safe_names) != len(set(safe_names)):
                raise ImportPageError("archive contains duplicate paths")
            if "manifest.json" not in safe_names:
                raise ImportPageError("Pack archive is missing manifest.json")
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
            manifest_pack = manifest.get("pack", {})
            if manifest.get("format") != "notebooklm-learning-pack":
                raise ImportPageError("unsupported Pack archive format")
            if manifest_pack.get("id") != pack_id or manifest_pack.get("version") != version_number:
                raise ImportPageError("Pack archive identity does not match the catalog")
            records = manifest.get("sources")
            if not isinstance(records, list) or not records:
                raise ImportPageError("Pack manifest must contain source records")
            if len(records) != pack.get("source_count"):
                raise ImportPageError("source count does not match the release catalog")
            expected_paths = set()
            source_ids = set()
            sources = []
            for record in records:
                if not isinstance(record, dict):
                    raise ImportPageError("Pack manifest source records must be objects")
                source_id = record.get("source_id")
                if not isinstance(source_id, str) or not source_id.strip():
                    raise ImportPageError("manifest source record is missing a source ID")
                if source_id in source_ids:
                    raise ImportPageError(f"duplicate source ID in manifest: {source_id}")
                source_ids.add(source_id)
                path = _safe_zip_name(record.get("path"))
                if not path.startswith("sources/") or not path.endswith(".md"):
                    raise ImportPageError(f"manifest source path is not Markdown under sources/: {path}")
                if path in expected_paths:
                    raise ImportPageError(f"duplicate source path in manifest: {path}")
                expected_paths.add(path)
                if path not in safe_names:
                    raise ImportPageError(f"manifest source is missing from archive: {path}")
                raw = archive.read(path)
                digest = hashlib.sha256(raw).hexdigest()
                if digest != record.get("sha256"):
                    raise ImportPageError(f"source digest mismatch: {path}")
                try:
                    content = raw.decode("utf-8")
                except UnicodeDecodeError as exc:
                    raise ImportPageError(f"source is not UTF-8: {path}") from exc
                if not content.strip():
                    raise ImportPageError(f"source is empty: {path}")
                sources.append((record, content))
            actual_sources = {name for name in safe_names if name.startswith("sources/") and name.endswith(".md")}
            if actual_sources != expected_paths:
                raise ImportPageError("archive contains unmanifested or unexpected source files")
            allowed_names = expected_paths | {"manifest.json", "checksums.sha256"}
            if set(safe_names) != allowed_names:
                raise ImportPageError("archive contains unmanifested or unexpected files")
    except (OSError, zipfile.BadZipFile, KeyError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        if isinstance(exc, ImportPageError):
            raise
        raise ImportPageError(f"invalid Pack ZIP: {exc}") from exc

    title = html.escape(str(pack.get("title", manifest_pack.get("title", pack_id))))
    # Both values are inserted into quoted HTML attributes below.
    description = html.escape(str(pack.get("description", "")), quote=True)
    lang = html.escape(str(pack.get("language", "en")), quote=True)
    canonical = html.escape(canonical_url, quote=True)
    sections = []
    for index, (record, content) in enumerate(sources, start=1):
        source_id = html.escape(record["source_id"], quote=True)
        source_title = html.escape(str(record.get("title", source_id)))
        source_text = html.escape(content)
        sections.append(
            f'<section class="source" id="{source_id}"><h2>{index}. {source_title}</h2>'
            f'<p class="source-id">Source ID: {source_id}</p><pre>{source_text}</pre></section>'
        )
    source_html = "\n".join(sections)
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="index,follow">
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
<title>{title} — NotebookLM Learning Pack v{version_number}</title>
</head>
<body>
<main>
<header>
<p>Open IELTS Strategy · NotebookLM Learning Edition</p>
<h1>{title}</h1>
<p>{description}</p>
<dl><dt>Pack version</dt><dd>{version_number}</dd><dt>Pack ID</dt><dd>{html.escape(pack_id)}</dd>
<dt>Sources</dt><dd>{len(sources)}</dd><dt>Language</dt><dd>{lang}</dd></dl>
<p>This page is a complete, version-pinned learning source for Google NotebookLM. All learning content is included below; no linked pages are required.</p>
<p>Source snapshot: <a href="{html.escape(release_url, quote=True)}">GitHub Release</a>.</p>
</header>
{source_html}
<footer><p>End of {title} v{version_number}. Source boundaries and source IDs are preserved for reference.</p></footer>
</main>
</body></html>
"""


def download_release_asset(tag: str, asset_name: str, destination: Path) -> bytes:
    destination.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["gh", "release", "download", tag, "--pattern", asset_name, "--dir", str(destination)],
        check=False, capture_output=True, text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ImportPageError(f"{tag}: unable to download {asset_name}: {detail}")
    path = destination / asset_name
    try:
        return path.read_bytes()
    except OSError as exc:
        raise ImportPageError(f"{tag}: downloaded asset is missing: {asset_name}") from exc


def build_import_pages(catalog_path: Path, output_root: Path, base_url: str) -> int:
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    packs = catalog.get("packs")
    if not isinstance(packs, list):
        raise ImportPageError("catalog packs must be an array")
    built = 0
    with tempfile.TemporaryDirectory(prefix="notebooklm-import-") as temporary:
        temporary_root = Path(temporary)
        for pack in packs:
            if pack.get("status") != "released":
                continue
            versions = pack.get("versions") or [{
                "version": pack.get("version"), "release_url": pack.get("release_url"),
                "asset_url": pack.get("asset_url"), "release_tag": pack.get("release_tag"),
                "source_count": pack.get("source_count"),
            }]
            for version in versions:
                tag = version.get("release_tag")
                asset_url = version.get("asset_url")
                if not isinstance(tag, str) or not isinstance(asset_url, str):
                    raise ImportPageError(f"{pack.get('id')}: release tag and ZIP URL are required")
                asset_name = Path(urlparse(asset_url).path).name
                if not asset_name.endswith(".zip"):
                    raise ImportPageError(f"{tag}: archive asset must be a ZIP")
                archive_bytes = download_release_asset(tag, asset_name, temporary_root / tag)
                relative = Path("import") / pack["id"] / version["version"] / "index.html"
                canonical_url = base_url.rstrip("/") + "/" + relative.as_posix()
                page = render_import_page(pack, version, archive_bytes, canonical_url)
                destination = output_root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(page, encoding="utf-8")
                if version["version"] == pack.get("version"):
                    pack["import_url"] = "./" + relative.parent.as_posix() + "/"
                built += 1
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return built


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--base-url", default="https://mojtaba-arvin.github.io/open-ielts-strategy")
    args = parser.parse_args(argv)
    try:
        count = build_import_pages(args.catalog, args.output, args.base_url)
    except (ImportPageError, OSError, json.JSONDecodeError) as exc:
        print(f"NOTEBOOKLM IMPORT PAGE BUILD BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(f"NOTEBOOKLM IMPORT PAGES BUILT: {count} versioned Pack page(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
