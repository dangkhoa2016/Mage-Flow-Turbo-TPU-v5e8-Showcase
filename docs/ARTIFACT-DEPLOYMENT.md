# Build and deploy the verified gallery

> Language / Ngôn ngữ: **English** | [Tiếng Việt](ARTIFACT-DEPLOYMENT.vi.md)

## Requirements

Python 3, Git and the checksum-pinned Release archives are required to assemble the gallery. Node.js is optional for an additional JavaScript syntax check. **No GPU/TPU is needed.**

The manifest identifies three required archives under tag `v1.0.0`: catalog plus thumbnails, publication-safe evidence records, and watermarked public images. Exact sizes, checksums and archive roots are recorded in [the manifest](../manifests/artifacts-v1.0.0.json).

## Build locally

```bash
git clone https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase.git
cd Mage-Flow-Turbo-TPU-v5e8-Showcase
# For authorized access to a private Release only:
# export GITHUB_TOKEN="$(gh auth token)"
python3 tools/artifact_pipeline.py build --repo . \
  --manifest manifests/artifacts-v1.0.0.json \
  --output dist/showcase-site
SHOWCASE_PUBLIC_ROOT="$PWD/dist/showcase-site" \
  python3 -m unittest discover -s tests -p 'test_*.py' -q
python3 -m http.server 8787 --directory dist/showcase-site
```

Open `http://localhost:8787/`. For offline use, add `--artifacts-dir /path/to/archives`. If Node.js is installed, also run `node --check dist/showcase-site/app.js`.

## Deployment integrity

Deploy the **entire** generated folder, not individual JSON files. Keep thumbnails, `assets/images/sets/`, `data/`, `evidence/` and `i18n/` together. Compare deployed `data/showcase.json` and `evidence/index.json` with their manifest SHA-256 values, and verify image and language links after deployment.

The build tool does not deploy automatically. Its `--backup-existing` option preserves the previous local output directory before replacement. Public visitors do not require a GitHub token.
