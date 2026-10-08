#!/usr/bin/env python3
import argparse
import hashlib
import json
import tarfile
from pathlib import Path, PurePosixPath


def digest_stream(fh) -> tuple[str, int]:
    h = hashlib.sha256()
    size = 0
    for chunk in iter(lambda: fh.read(1024 * 1024), b""):
        h.update(chunk)
        size += len(chunk)
    return h.hexdigest(), size


def validate(archive: Path, manifest_path: Path, root: str) -> None:
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    with tarfile.open(archive, "r:gz") as tf:
        members = tf.getmembers()
        if not members:
            raise ValueError("archive is empty")
        names = [m.name for m in members]
        if names[0] != root:
            raise ValueError(f"first member must be named root {root!r}, got {names[0]!r}")
        for m in members:
            name = m.name
            p = PurePosixPath(name)
            if name.startswith("./") or p.is_absolute() or ".." in p.parts:
                raise ValueError(f"unsafe or dot-root member: {name}")
            if not (name == root or name.startswith(root + "/")):
                raise ValueError(f"member outside named root: {name}")
            if m.issym() or m.islnk() or m.isdev():
                raise ValueError(f"links/devices forbidden: {name}")

        internal_manifest_name = f"{root}/MANIFEST.json"
        internal = tf.extractfile(internal_manifest_name)
        if internal is None or internal.read() != manifest_bytes:
            raise ValueError("internal MANIFEST.json differs from external manifest")

        expected = manifest["entries"]
        expected_paths = {e["path"] for e in expected}
        png_members = {
            m.name[len(root) + 1:]
            for m in members
            if m.isfile() and m.name.lower().endswith(".png")
        }
        if png_members != expected_paths:
            missing = sorted(expected_paths - png_members)[:5]
            extra = sorted(png_members - expected_paths)[:5]
            raise ValueError(f"PNG set mismatch; missing={missing} extra={extra}")
        if len(expected) != manifest["image_positions"]:
            raise ValueError("manifest image_positions does not match entry count")

        schema_version = manifest.get("schema_version", 1)
        observed_public = set()
        observed_original = set()
        for entry in expected:
            member_name = f"{root}/{entry['path']}"
            fh = tf.extractfile(member_name)
            if fh is None:
                raise ValueError(f"missing file: {entry['path']}")
            digest, size = digest_stream(fh)
            if schema_version >= 2:
                expected_digest = entry["public_sha256"]
                expected_size = entry["public_bytes"]
                original_digest = entry["original_sha256"]
                if len(original_digest) != 64:
                    raise ValueError(f"invalid original SHA256: {entry['path']}")
                observed_original.add(original_digest)
            else:
                expected_digest = entry["sha256"]
                expected_size = entry["bytes"]
            if digest != expected_digest:
                raise ValueError(f"SHA256 mismatch: {entry['path']}")
            if size != expected_size:
                raise ValueError(f"size mismatch: {entry['path']}")
            observed_public.add(digest)

        if schema_version >= 2:
            if len(observed_public) != manifest["unique_public_sha256"]:
                raise ValueError("unique_public_sha256 count mismatch")
            if len(observed_original) != manifest["unique_original_sha256"]:
                raise ValueError("unique_original_sha256 count mismatch")
        elif len(observed_public) != manifest["unique_sha256"]:
            raise ValueError("unique_sha256 count mismatch")

    result = {
        "archive": str(archive),
        "root": root,
        "image_positions": len(expected),
        "status": "PASS",
    }
    if schema_version >= 2:
        result["unique_original_sha256"] = len(observed_original)
        result["unique_public_sha256"] = len(observed_public)
    else:
        result["unique_sha256"] = len(observed_public)
    print(json.dumps(result, sort_keys=True))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", type=Path, required=True)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--root", required=True)
    args = ap.parse_args()
    validate(args.archive, args.manifest, args.root)


if __name__ == "__main__":
    main()
