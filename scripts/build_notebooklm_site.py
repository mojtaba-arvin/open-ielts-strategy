#!/usr/bin/env python3
"""Build and validate the static NotebookLM Pages catalog without network access."""

import argparse
import json
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SITE_ROOT = ROOT / "site" / "notebooklm"
RELEASE_PREFIX = "https://github.com/mojtaba-arvin/open-ielts-strategy/releases/"
PACK_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class SiteBuildError(ValueError):
    pass


def validate_catalog(catalog):
    errors = []
    if not isinstance(catalog, dict) or catalog.get("schema_version") != 1:
        return ["catalog must be an object with schema_version 1"]
    if catalog.get("edition_id") != "notebooklm":
        errors.append("catalog edition_id must be notebooklm")
    if catalog.get("status") not in {"planned", "released"}:
        errors.append("catalog status must be planned or released")
    packs = catalog.get("packs")
    if not isinstance(packs, list):
        return errors + ["catalog packs must be an array"]
    seen = set()
    for index, pack in enumerate(packs):
        prefix = f"packs[{index}]"
        if not isinstance(pack, dict):
            errors.append(f"{prefix} must be an object")
            continue
        pack_id = pack.get("id")
        if not isinstance(pack_id, str) or not PACK_ID.fullmatch(pack_id):
            errors.append(f"{prefix}.id must be lowercase kebab-case")
        elif pack_id in seen:
            errors.append(f"duplicate Pack ID: {pack_id}")
        else:
            seen.add(pack_id)
        for field in ("title", "description", "language"):
            if not isinstance(pack.get(field), str) or not pack[field].strip():
                errors.append(f"{prefix}.{field} must be non-empty text")
        status = pack.get("status")
        if status not in {"planned", "released"}:
            errors.append(f"{prefix}.status must be planned or released")
        if status == "released":
            version = pack.get("version")
            if not isinstance(version, str) or not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version):
                errors.append(f"{prefix}.version must be canonical SemVer")
            if type(pack.get("source_count")) is not int or pack["source_count"] < 1:
                errors.append(f"{prefix}.source_count must be a positive integer")
            for field in ("release_url", "asset_url", "checksum_url"):
                value = pack.get(field)
                if not isinstance(value, str) or not value.startswith(RELEASE_PREFIX):
                    errors.append(f"{prefix}.{field} must point to a repository GitHub Release")
            if isinstance(pack.get("asset_url"), str) and "/releases/download/" not in pack["asset_url"]:
                errors.append(f"{prefix}.asset_url must point to a release asset")
            if isinstance(pack.get("checksum_url"), str) and "/releases/download/" not in pack["checksum_url"]:
                errors.append(f"{prefix}.checksum_url must point to a release checksum asset")
    if catalog.get("status") == "released" and not any(
        isinstance(pack, dict) and pack.get("status") == "released" for pack in packs
    ):
        errors.append("catalog cannot be released when no Pack is released")
    return errors


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        for field in ("href", "src"):
            if values.get(field):
                self.links.append(values[field])


def validate_site(source, catalog_override=None):
    errors = []
    for name in ("index.html", "styles.css", "app.js", "catalog.json"):
        path = source / name
        if not path.is_file() or path.is_symlink():
            errors.append(f"required regular site file is missing: {name}")
    if errors:
        return errors
    try:
        catalog_path = Path(catalog_override).resolve() if catalog_override else source / "catalog.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"invalid catalog.json: {exc}"]
    errors.extend(validate_catalog(catalog))
    parser = LinkParser()
    parser.feed((source / "index.html").read_text(encoding="utf-8"))
    for link in parser.links:
        parsed = urlparse(link)
        if parsed.scheme or link.startswith("#") or link.startswith("//"):
            continue
        relative_path = parsed.path
        if not relative_path or relative_path.endswith("/"):
            relative_path += "index.html"
        local = (source / relative_path).resolve()
        try:
            local.relative_to(source.resolve())
        except ValueError:
            errors.append(f"local site link escapes site root: {link}")
            continue
        if not local.is_file():
            errors.append(f"local site link target does not exist: {link}")
    for path in source.rglob("*"):
        if path.is_symlink():
            errors.append(f"site must not contain symlinks: {path.relative_to(source)}")
    return errors


def build_site(source=SITE_ROOT, output=ROOT / "_site", catalog_override=None):
    source = Path(source).resolve()
    output = Path(output).resolve()
    errors = validate_site(source, catalog_override)
    if errors:
        raise SiteBuildError("\n".join(errors))
    if output == source or source in output.parents:
        raise SiteBuildError("output directory must be outside the source site")
    if output.exists():
        if output.is_symlink():
            raise SiteBuildError("output directory must not be a symlink")
        shutil.rmtree(output)
    shutil.copytree(source, output, symlinks=False)
    if catalog_override:
        shutil.copyfile(Path(catalog_override).resolve(), output / "catalog.json")
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SITE_ROOT)
    parser.add_argument("--output", type=Path, default=ROOT / "_site")
    parser.add_argument("--catalog", type=Path, help="Release-derived catalog JSON to publish instead of the checked-in fallback")
    args = parser.parse_args(argv)
    try:
        output = build_site(args.source, args.output, args.catalog)
    except SiteBuildError as exc:
        print(f"NOTEBOOKLM PAGES BUILD FAILED:\n{exc}", file=sys.stderr)
        return 1
    print(f"NOTEBOOKLM PAGES BUILD PASSED: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
