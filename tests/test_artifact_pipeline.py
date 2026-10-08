import io
import json
import os
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import artifact_pipeline as pipeline  # noqa: E402


class ArtifactPipelineContract(unittest.TestCase):
    def test_manifest_pins_three_release_assets_and_no_immutable_lock(self):
        manifest_file = ROOT / "manifests/artifacts-v1.0.0.json"
        manifest_source = manifest_file.read_text(encoding="utf-8")
        manifest = json.loads(manifest_source)
        self.assertEqual(manifest_source, pipeline.format_manifest(manifest))
        self.assertLess(len(manifest_source.splitlines()), 450)
        self.assertEqual(manifest["release_tag"], "v1.0.0")
        self.assertEqual(manifest["version"], "1.0.0")
        self.assertEqual(manifest["repository"], pipeline.REPO)
        self.assertTrue(manifest["mutable_release"])
        assets = {x["name"]: x for x in manifest["artifacts"]}
        self.assertEqual(set(assets), set(pipeline.ROOTS))
        self.assertEqual(assets[pipeline.DATA_NAME]["file_count"], 288)
        self.assertEqual(assets[pipeline.EVIDENCE_NAME]["file_count"], 57)
        self.assertEqual(assets[pipeline.IMAGE_NAME]["file_count"], 205)
        self.assertEqual(assets[pipeline.IMAGE_NAME]["sha256"], pipeline.IMAGE_SHA256)
        seen = set()
        for entry in manifest["artifacts"]:
            self.assertEqual(len(entry["sha256"]), 64)
            self.assertGreater(entry["bytes"], 0)
            self.assertEqual(entry["root"], pipeline.ROOTS[entry["name"]])
            self.assertEqual(len(entry["files"]), 0 if entry["name"] == pipeline.IMAGE_NAME
                             else entry["file_count"])
            for file in entry["files"]:
                self.assertNotIn(file["path"], seen)
                self.assertNotIn("assets/images/", file["path"])
                self.assertTrue(file["sha256"] and len(file["sha256"]) == 64)
                seen.add(file["path"])

    def test_safe_paths_reject_traversal_dot_components_and_backslashes(self):
        for name in ("/etc/passwd", "../escape", "a/../b", "a//b", "a/./b",
                     "./site", "a\\b", "", "data/\x00evil"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                pipeline.verify_safe(name)
        self.assertEqual(str(pipeline.verify_safe("data/showcase.json")),
                         "data/showcase.json")

    def test_extractor_rejects_symlink_and_path_traversal(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for unsafe_name, symlink in [
                (pipeline.ROOTS[pipeline.DATA_NAME] + "/../../escape", False),
                (pipeline.ROOTS[pipeline.DATA_NAME] + "/data/showcase.json", True),
            ]:
                archive = root / "bad.tar.gz"
                with tarfile.open(archive, "w:gz") as tar:
                    info = tarfile.TarInfo(unsafe_name)
                    if symlink:
                        info.type = tarfile.SYMTYPE
                        info.linkname = "/etc/passwd"
                    else:
                        info.size = 1
                    tar.addfile(info, io.BytesIO(b"x") if not symlink else None)
                dest = root / "output"
                dest.mkdir(exist_ok=True)
                asset = {
                    "name": pipeline.DATA_NAME,
                    "root": pipeline.ROOTS[pipeline.DATA_NAME],
                    "file_count": 1,
                    "files": [{"path": "data/showcase.json",
                               "sha256": "0" * 64, "bytes": 1}],
                }
                with self.assertRaises(ValueError):
                    pipeline.extract_verified(asset, archive, dest, set())
                self.assertFalse((root / "escape").exists())

    def test_download_verification_rejects_mismatched_checksum(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            assets = []
            for name in pipeline.ROOTS:
                (root / name).write_bytes(b"invalid")
                assets.append({"name": name, "sha256": "0" * 64, "bytes": 7,
                               "root": pipeline.ROOTS[name]})
            with self.assertRaisesRegex(ValueError, "SHA-256/size mismatch"):
                pipeline.verify_downloads({"artifacts": assets}, root)

    def test_github_release_redirect_protects_api_token(self):
        from urllib.request import Request

        handler = pipeline.GitHubAssetRedirect()
        original = Request(
            "https://api.github.com/repos/" + pipeline.REPO + "/releases/assets/123",
            headers={"Authorization": "Bearer example-token"},
        )
        forwarded = handler.redirect_request(
            original, None, 302, "Found", {},
            "https://release-assets.githubusercontent.com/approved"
        )
        self.assertIsNotNone(forwarded)
        self.assertFalse(forwarded.has_header("Authorization"))
        with self.assertRaises(ValueError):
            handler.redirect_request(
                original, None, 302, "Found", {}, "https://example.net/untrusted"
            )

    def test_manual_workflow_is_explicit_and_does_not_auto_publish(self):
        workflow = (ROOT / ".github/workflows/build-site.yml").read_text()
        self.assertIn("workflow_dispatch:", workflow)
        self.assertNotIn("deploy-pages", workflow)
        self.assertNotIn("release: published", workflow)
        self.assertIn("tools/artifact_pipeline.py build", workflow)
        self.assertIn("SHOWCASE_PUBLIC_ROOT:", workflow)
        self.assertIn("upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a", workflow)


    def test_public_release_access_does_not_require_a_token(self):
        from unittest.mock import patch

        class RequestCaptured(Exception):
            pass

        class Probe:
            request = None

            def open(self, request, timeout=None):
                self.request = request
                raise RequestCaptured()

        probe = Probe()
        with tempfile.TemporaryDirectory() as td:
            with patch.dict(os.environ, {"GITHUB_TOKEN": ""}):
                with patch.object(pipeline, "build_opener", return_value=probe):
                    with self.assertRaises(RequestCaptured):
                        pipeline.fetch_from_release([], Path(td))
        self.assertIsNotNone(probe.request)
        self.assertFalse(probe.request.has_header("Authorization"))

    def test_private_release_access_includes_user_supplied_token(self):
        from unittest.mock import patch

        class RequestCaptured(Exception):
            pass

        class Probe:
            request = None

            def open(self, request, timeout=None):
                self.request = request
                raise RequestCaptured()

        probe = Probe()
        with tempfile.TemporaryDirectory() as td:
            with patch.dict(os.environ, {"GITHUB_TOKEN": "test-token"}):
                with patch.object(pipeline, "build_opener", return_value=probe):
                    with self.assertRaises(RequestCaptured):
                        pipeline.fetch_from_release([], Path(td))
        self.assertEqual(probe.request.get_header("Authorization"), "Bearer test-token")


if __name__ == "__main__":
    unittest.main()
