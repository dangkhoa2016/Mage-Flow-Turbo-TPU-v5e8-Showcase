#!/usr/bin/env python3
"""Fail-closed verification of the exact checksum-pinned showcase release.

GitHub CI uses the actual v1.0.0 Release assets. Before publication,
a maintainer may set SHOWCASE_CI_ARTIFACTS_DIR to a locally prepared,
checksum-matched candidate folder. No fallback to older release contents.
"""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]
MANIFEST = REPO / "manifests/artifacts-v1.0.0.json"


def main() -> int:
    output_text = os.environ.get("SHOWCASE_CI_OUTPUT", "")
    if not output_text:
        raise SystemExit("SHOWCASE_CI_OUTPUT must be set")
    output = Path(output_text).resolve()
    if output.exists():
        raise SystemExit("Refusing existing CI output: " + str(output))
    cmd = [
        sys.executable,
        str(REPO / "tools/artifact_pipeline.py"),
        "build", "--repo", str(REPO),
        "--manifest", str(MANIFEST),
        "--output", str(output),
    ]
    local_assets = os.environ.get("SHOWCASE_CI_ARTIFACTS_DIR", "").strip()
    if local_assets:
        folder = Path(local_assets).resolve()
        if not folder.is_dir():
            raise SystemExit("Candidate release directory does not exist: " + str(folder))
        cmd.extend(["--artifacts-dir", str(folder)])
    subprocess.run(cmd, check=True)
    print("PINNED_PUBLICATION_CONTRACT=PASS", "offline" if local_assets else "release")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
