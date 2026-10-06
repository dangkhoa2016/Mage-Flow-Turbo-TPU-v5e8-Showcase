# Validation

> Language / Ngôn ngữ: **English** | [Tiếng Việt](VALIDATION.vi.md)

## What is checked

CPU-only tests verify the 51-set / 204-image catalog, SHA-256 identity, 51 TPU evidence mappings, normalized descriptors, localization, gallery behavior and safe archive reconstruction. No TPU/GPU inference is triggered.

A source checkout needs the three Release archives to build the full website. Private GitHub Releases require an authorized `GITHUB_TOKEN`; publicly accessible Releases can be downloaded anonymously.

```bash
python3 tools/artifact_pipeline.py build --repo . \
  --manifest manifests/artifacts-v1.0.0.json --output dist/showcase-site
SHOWCASE_PUBLIC_ROOT="$PWD/dist/showcase-site" \
  python3 -m unittest discover -s tests -p 'test_*.py' -q
node --check dist/showcase-site/app.js
git diff --check
```

For an offline build, pass `--artifacts-dir /path/to/archives`. The build fails if any pinned checksum, required file, image identity or published evidence integrity check differs.

Before replacing the GitHub Release assets, maintainers can validate the proposed three-archive bundle with `SHOWCASE_CI_ARTIFACTS_DIR=/path/to/archives SHOWCASE_CI_OUTPUT=/tmp/mage-flow-verified-site python3 tools/ci_publication.py`. The real GitHub CI verifies the **published** assets against the manifest and deliberately fails until all three release files match their new pinned checksums; it does not silently accept the previous release assets.

`raw_sha256` is a source-record commitment, while `public_sha256` is the checksum independently verifiable against the published evidence file. Tests do not claim to possess unpublished source files. See [evidence](EVIDENCE.md).
