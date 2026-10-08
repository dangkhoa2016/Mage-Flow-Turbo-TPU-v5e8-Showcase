#!/usr/bin/env python3
"""Reproducible release artifacts and fail-closed static showcase hydration (v1.0.0).

Source control holds code, translations, tests and this manifest. Release assets
hold the public catalog, public historical evidence and watermarked images.
Original, unwatermarked generation outputs are NEVER packaged by this tool.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import shutil
import tarfile
import tempfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

REPO = "dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase"
SEMVER = "1.0.0"
TAG = "v1.0.0"
IMAGE_SHA256 = "0210002777d0958b5648f3515d9b775b8dbb6908a35732a9283d56f47eb47659"
IMAGE_NAME = "public-watermarked-images-v1.0.0.tar.gz"
DATA_NAME = "showcase-data-v1.0.0.tar.gz"
EVIDENCE_NAME = "historical-evidence-v1.0.0.tar.gz"
ROOTS = {DATA_NAME: "showcase-data-v1.0.0", EVIDENCE_NAME: "historical-evidence-v1.0.0",
         IMAGE_NAME: "Mage-Flow-Turbo-TPU-v5e8-Showcase-v1.0.0-full-resolution"}
SITE_FILES = ("index.html", "app.js", "style.css", "LICENSE.txt", "evidence/README.md", "evidence/README.vi.md")


def fail(message):
    raise ValueError(message)


def digest(path: Path):
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
            size += len(block)
    return h.hexdigest(), size


def verify_safe(name: str):
    p = PurePosixPath(name)
    if not name or "\\" in name or name.startswith("/") or "\0" in name:
        fail("Unsafe archive path: " + repr(name))
    if any(x in ("", ".", "..") for x in name.split("/")) or str(p) != name:
        fail("Unsafe relative archive path: " + repr(name))
    return p


def source_files(site: Path):
    catalog = site / "data/showcase.json"
    index = site / "evidence/index.json"
    descriptors = sorted((site / "evidence/normalized/sets").glob("*.json"))
    thumbnails = sorted((site / "thumbnails").glob("*.webp"))
    timings = sorted((site / "evidence/timing").rglob("*.json"))
    execution = sorted((site / "evidence/execution").glob("set-*.json"))
    if len(descriptors) != 51 or len(thumbnails) != 204 or len(timings) != 57 or not execution:
        fail("Expected 51 descriptors, 204 thumbnails, published timing and execution evidence records")
    if not catalog.is_file() or not index.is_file():
        fail("Catalog and evidence index are required")
    data = [catalog, index, *descriptors, *execution, *thumbnails]
    evidence = timings
    for path in data + evidence:
        if path.is_symlink() or not path.is_file():
            fail("Non-file or symlink in source: " + str(path))
    item = json.loads(catalog.read_text(encoding="utf-8"))
    images = [im for s in item["sets"] for im in s["images"]]
    if len(item["sets"]) != 51 or len(images) != 204:
        fail("Expected exactly 51 sets and 204 images")
    expected_thumbs = {im["thumbnail_src"] for im in images}
    observed_thumbs = {str(p.relative_to(site)) for p in thumbnails}
    if observed_thumbs != expected_thumbs:
        fail("Thumbnail paths differ from the catalog")
    return data, evidence


def tar_package(site: Path, files: list[Path], dst: Path, root: str):
    if dst.exists():
        fail("Refusing to overwrite existing artifact: " + str(dst))
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", filename="", compresslevel=9, mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w|", format=tarfile.GNU_FORMAT) as tf:
                for path in sorted(files, key=lambda p: p.relative_to(site).as_posix()):
                    rel = path.relative_to(site).as_posix()
                    verify_safe(rel)
                    info = tarfile.TarInfo(root + "/" + rel)
                    info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    info.mode = 0o644
                    info.mtime = 0
                    info.size = path.stat().st_size
                    with path.open("rb") as f:
                        tf.addfile(info, f)


def file_record(site: Path, path: Path):
    sha, size = digest(path)
    return {"path": path.relative_to(site).as_posix(), "sha256": sha, "bytes": size}


def format_manifest(manifest: dict) -> str:
    """Keep individual file digests reviewable without a multi-thousand-line manifest."""
    import re

    pretty = json.dumps(manifest, indent=2, ensure_ascii=False)
    pattern = re.compile(
        r'(?m)^ {8}\{\n'
        r' {10}"path": (.+),\n'
        r' {10}"sha256": (.+),\n'
        r' {10}"bytes": (.+)\n'
        r' {8}\}(,?)$'
    )
    condensed, count = pattern.subn(
        lambda m: '        {"path": ' + m.group(1)
                  + ', "sha256": ' + m.group(2)
                  + ', "bytes": ' + m.group(3)
                  + '}' + m.group(4),
        pretty,
    )
    expected = sum(len(a["files"]) for a in manifest["artifacts"])
    if count != expected:
        fail(f"Manifest compact serialization mismatch: {count} != {expected}")
    if json.loads(condensed) != manifest:
        fail("Manifest serialization failed round-trip validation")
    return condensed + "\n"


def prepare(args):
    repo = args.repo.resolve()
    site = args.site_source.resolve() if args.site_source else repo / "showcase-public"
    images = args.images.resolve()
    if not images.is_file():
        fail("Missing approved watermarked public image archive")
    image_sha, image_bytes = digest(images)
    if image_sha != IMAGE_SHA256:
        fail("Refusing unapproved/possibly private PNG archive (image SHA-256 mismatch)")
    with tarfile.open(images, "r:gz") as tf:
        members = tf.getmembers()
        raw_manifest = tf.extractfile(ROOTS[IMAGE_NAME] + "/MANIFEST.json")
        if raw_manifest is None:
            fail("Public PNG archive missing MANIFEST.json")
        embedded = json.load(raw_manifest)
        pngs = [m for m in members if m.isfile() and m.name.endswith(".png")]
        if len(pngs) != 204 or len(embedded.get("entries", [])) != 204:
            fail("Watermarked image archive count mismatch")
        catalog = json.loads((site / "data/showcase.json").read_text())
        public = {x["image_src"]: x["public_sha256"]
                  for s in catalog["sets"] for x in s["images"]}
        assert len(public) == 204
        archive_public = {x["path"]: x["public_sha256"] for x in embedded["entries"]}
        if public != archive_public:
            fail("Public archive hashes do not match selected catalog")
    data, evidence = source_files(site)
    out = args.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    for name, files in ((DATA_NAME, data), (EVIDENCE_NAME, evidence)):
        tar_package(site, files, out / name, ROOTS[name])
    # Link, not rebuild: the previously accepted 204-watermarked-image archive is byte-identical.
    public_target = out / IMAGE_NAME
    if public_target.exists():
        fail("Refusing to overwrite public artifact")
    try:
        os.link(images, public_target)
    except OSError:
        shutil.copy2(images, public_target)
    assets = []
    for name, paths in ((DATA_NAME, data), (EVIDENCE_NAME, evidence),
                        (IMAGE_NAME, None)):
        sha, size = digest(out / name)
        files = [] if paths is None else [file_record(site, f) for f in sorted(paths)]
        assets.append({"name": name, "root": ROOTS[name], "sha256": sha, "bytes": size,
                       "file_count": 205 if paths is None else len(files), "files": files})
    manifest = {"schema_version": 1, "repository": REPO, "version": SEMVER, "release_tag": TAG,
                "mutable_release": True, "artifacts": assets}
    target = args.manifest.resolve()
    if target.exists():
        fail("Refusing to overwrite existing pinned manifest: " + str(target))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(format_manifest(manifest))
    print(json.dumps({"status": "PREPARED", "manifest": str(target), "assets": [
        {"name": x["name"], "bytes": x["bytes"], "sha256": x["sha256"],
         "file_count": x["file_count"]} for x in assets]}, indent=2))


class GitHubAssetRedirect(HTTPRedirectHandler):
    """Follow only HTTPS GitHub asset redirects; never forward the API token to a CDN."""

    ALLOWED = {"api.github.com", "github.com",
               "release-assets.githubusercontent.com", "objects.githubusercontent.com"}

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlsplit(newurl)
        if parsed.scheme != "https" or parsed.hostname not in self.ALLOWED:
            fail("Unexpected GitHub asset redirect target")
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None and parsed.hostname != urlsplit(req.full_url).hostname:
            redirected.remove_header("Authorization")
        return redirected


def fetch_from_release(assets, out: Path):
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    # Anonymous requests work for public Releases. Private Releases require
    # an explicitly supplied token; failed private downloads remain fail-closed.
    headers = {"X-GitHub-Api-Version": "2022-11-28",
               "User-Agent": "Mage-Flow-Artifact-Pipeline"}
    if token:
        headers["Authorization"] = "Bearer " + token
    api = "https://api.github.com/repos/" + REPO + "/releases/tags/" + TAG
    opener = build_opener(GitHubAssetRedirect())
    with opener.open(Request(api, headers={
            **headers, "Accept": "application/vnd.github+json"}), timeout=60) as response:
        release = json.load(response)
    if release.get("immutable") is True:
        fail("The project policy explicitly forbids immutable releases")
    available = {a["name"]: a for a in release.get("assets", [])}
    for asset in assets:
        name = asset["name"]
        record = available.get(name)
        if record is None:
            fail("Required release asset missing: " + name)
        endpoint = record.get("url", "")
        p = urlsplit(endpoint)
        if (p.scheme != "https" or p.hostname != "api.github.com" or
                not p.path.startswith("/repos/" + REPO + "/releases/assets/")):
            fail("GitHub returned an unexpected asset API URL")
        req = Request(endpoint, headers={
            **headers, "Accept": "application/octet-stream"})
        maximum = asset["bytes"]
        written = 0
        with opener.open(req, timeout=90) as response, (out / name).open("xb") as f:
            while True:
                block = response.read(min(1024 * 1024, maximum - written + 1))
                if not block:
                    break
                written += len(block)
                if written > maximum:
                    fail("Downloaded release asset exceeds pinned byte size: " + name)
                f.write(block)
        if written != maximum:
            fail("Downloaded release asset byte size mismatch: " + name)


def verify_downloads(manifest: dict, directory: Path):
    assets = manifest["artifacts"]
    if {a["name"] for a in assets} != set(ROOTS):
        fail("Manifest must pin exactly the three approved v1.0.0 artifacts")
    for a in assets:
        name = a["name"]
        if a["root"] != ROOTS[name]:
            fail("Unexpected archive root " + name)
        actual_sha, actual_size = digest(directory / name)
        if (actual_sha, actual_size) != (a["sha256"], a["bytes"]):
            fail("Release artifact SHA-256/size mismatch: " + name)


def extract_verified(asset: dict, archive: Path, destination: Path, occupied: set):
    name = asset["name"]
    expected = {f["path"]: f for f in asset["files"]}
    if len(expected) != len(asset["files"]):
        fail("Duplicate file records")
    files_seen = set()
    archive_names = set()
    pngs = {}
    internal_manifest = None
    with tarfile.open(archive, "r:gz") as tf:
        for member in tf:
            full = member.name
            verify_safe(full)
            if full in archive_names:
                fail("Duplicate tar member: " + full)
            archive_names.add(full)
            prefix = asset["root"] + "/"
            if full != asset["root"] and not full.startswith(prefix):
                fail("Unexpected archive root: " + full)
            if member.issym() or member.islnk() or member.isdev() or not (member.isfile() or member.isdir()):
                fail("Forbidden tar member type: " + full)
            if member.isdir():
                continue
            rel = full[len(prefix):]
            verify_safe(rel)
            if rel in files_seen or rel in occupied:
                fail("Duplicate output destination: " + rel)
            if name != IMAGE_NAME and rel not in expected:
                fail("Unlisted artifact file: " + rel)
            if name == IMAGE_NAME and not (rel == "MANIFEST.json" or
               (rel.startswith("assets/images/sets/") and rel.endswith(".png"))):
                fail("Unapproved full-resolution path: " + rel)
            dest = destination / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            src = tf.extractfile(member)
            if src is None:
                fail("Missing file stream: " + rel)
            digest_state = hashlib.sha256()
            size = 0
            with dest.open("xb") as handle:
                for block in iter(lambda: src.read(1024 * 1024), b""):
                    digest_state.update(block)
                    size += len(block)
                    handle.write(block)
            digest_value = digest_state.hexdigest()
            if name != IMAGE_NAME:
                e = expected[rel]
                if digest_value != e["sha256"] or size != e["bytes"]:
                    fail("Per-file identity mismatch: " + rel)
            elif rel == "MANIFEST.json":
                internal_manifest = json.loads(dest.read_text(encoding="utf-8"))
            else:
                pngs[rel] = (digest_value, size)
            files_seen.add(rel)
    if len(files_seen) != asset["file_count"]:
        fail("Extracted file count mismatch for " + name)
    if name != IMAGE_NAME:
        if files_seen != set(expected):
            fail("Missing expected payload files")
    else:
        if not internal_manifest or internal_manifest.get("schema_version") != 2:
            fail("Unsupported public image MANIFEST.json")
        entries = internal_manifest["entries"]
        if len(entries) != 204:
            fail("Expected exactly 204 public image entries")
        expected_pngs = {e["path"]: (e["public_sha256"], e["public_bytes"]) for e in entries}
        if pngs != expected_pngs:
            fail("Public watermark image SHA-256/size mismatch")
    occupied.update(files_seen)


def validate_site(site: Path):
    catalog = json.loads((site / "data/showcase.json").read_text())
    index = json.loads((site / "evidence/index.json").read_text())
    if len(catalog["sets"]) != 51 or index["verified_tpu_runs"] != 51 or len(index["runs"]) != 51:
        fail("Catalog or execution evidence counts changed")
    image_count = 0
    for selected in catalog["sets"]:
        descriptor = site / ("evidence/normalized/sets/%02d.json" % selected["selection_index"])
        if not descriptor.is_file():
            fail("Missing normalized evidence descriptor")
        for im in selected["images"]:
            image_count += 1
            if not (site / im["thumbnail_src"]).is_file():
                fail("Missing thumbnail referenced by catalog")
            path = site / im["image_src"]
            if not path.is_file() or digest(path)[0] != im["public_sha256"]:
                fail("Public image checksum mismatch: " + im["image_src"])
    if image_count != 204:
        fail("Expected 204 images")
    for item in index["runs"]:
        evidence = site / item["evidence_path"]
        if not evidence.is_file() or digest(evidence)[0] != item["public_sha256"]:
            fail("Missing or changed immutable run evidence")
    print("Validated deployable site: 51 sets, 204 watermarked images, 51 mapped TPU runs")


def build(args):
    repo = args.repo.resolve()
    site = repo / "showcase-public"
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    if (manifest.get("repository") != REPO or manifest.get("version") != SEMVER
            or manifest.get("release_tag") != TAG):
        fail("Wrong repository/release version")
    if manifest.get("mutable_release") is not True:
        fail("Unexpected immutable release policy")
    dest = args.output.resolve()
    if dest == site or str(dest).startswith(str(site) + os.sep):
        fail("Output cannot overwrite source site")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".mage-artifact-download-") as download_tmp:
        artifact_dir = Path(download_tmp)
        if args.artifacts_dir:
            for name in ROOTS:
                src = args.artifacts_dir.resolve() / name
                if not src.is_file():
                    fail("Missing local release artifact: " + name)
                # Prefer hard links for large immutable data; never modify them.
                try:
                    os.link(src, artifact_dir / name)
                except OSError:
                    shutil.copy2(src, artifact_dir / name)
        else:
            fetch_from_release(manifest["artifacts"], artifact_dir)
        verify_downloads(manifest, artifact_dir)
        staging = Path(tempfile.mkdtemp(prefix="." + dest.name + ".staging-", dir=dest.parent))
        committed = False
        try:
            for rel in SITE_FILES:
                src = site / rel
                if not src.is_file():
                    fail("Missing tracked static asset: " + rel)
                target = staging / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, target)
            for path in sorted((site / "i18n").glob("*.json")):
                target = staging / "i18n" / path.name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
            occupied = set(SITE_FILES) | {"i18n/" + x.name for x in (site / "i18n").glob("*.json")}
            for asset in manifest["artifacts"]:
                extract_verified(asset, artifact_dir / asset["name"], staging, occupied)
            validate_site(staging)
            if dest.exists():
                if not args.backup_existing:
                    fail("Output exists; use --backup-existing to preserve a rollback copy")
                backup = dest.with_name(dest.name + ".backup-" + hashlib.sha256(
                    dest.as_posix().encode() + os.urandom(16)).hexdigest()[:10])
                os.replace(dest, backup)
                try:
                    os.replace(staging, dest)
                except BaseException:
                    os.replace(backup, dest)
                    raise
                print("Previous deployable site preserved at", backup)
            else:
                os.replace(staging, dest)
            committed = True
        finally:
            if not committed and staging.exists():
                shutil.rmtree(staging)
    print(json.dumps({"status": "READY", "directory": str(dest),
                      "release_tag": TAG, "artifact_revision":
                      hashlib.sha256(args.manifest.read_bytes()).hexdigest()}, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare", help="Create immutable-by-checksum source payloads locally; no upload")
    prep.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    prep.add_argument("--site-source", type=Path, help="Approved hydrated site after source-only migration")
    prep.add_argument("--images", type=Path, required=True, help="Approved public watermarked 204-PNG archive")
    prep.add_argument("--output-dir", type=Path, required=True)
    prep.add_argument("--manifest", type=Path, required=True)
    hydrate = sub.add_parser("build", help="Download pinned assets and build a verified standalone website")
    hydrate.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    hydrate.add_argument("--manifest", type=Path, required=True)
    hydrate.add_argument("--output", type=Path, required=True)
    hydrate.add_argument("--artifacts-dir", type=Path, help="Offline test; otherwise fetch GitHub Release 1.0.0")
    hydrate.add_argument("--backup-existing", action="store_true")
    args = ap.parse_args()
    if args.command == "prepare":
        prepare(args)
    else:
        build(args)


if __name__ == "__main__":
    main()
