# Mage-Flow-Turbo on TPU v5e-8 — Production Showcase

[![CI](https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase/actions/workflows/ci.yml)
![Showcase](https://img.shields.io/badge/51%20sets-204%20images-5b5bd6)
![Runtime](https://img.shields.io/badge/JAX-TPU%20v5e--8-ff6f00)
![Languages](https://img.shields.io/badge/UI-7%20languages-16a34a)
[![MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 🌐 Language / Ngôn ngữ: **English** | [Tiếng Việt](README.vi.md)

An evidence-backed, seven-language static gallery of **Mage-Flow-Turbo** images generated using **JAX and TPU v5e-8**. It combines curated images, inspectable provenance, a checksum-pinned publication pipeline and a responsive interface. This repository publishes a **showcase**, not an inference server.

**Explore:** [Live gallery](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) · [Release v1.0.0](https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase/releases/tag/v1.0.0) · [TPU source/model](https://github.com/dangkhoa2016/Mage-Flow-Turbo-On-TPU-v5e8) · [Executed Kaggle acceptance](https://www.kaggle.com/code/dangkhoa2016/mage-flow-turbo-tpu-v5e8-public-acceptance)

The [pinned manifest](manifests/artifacts-v1.0.0.json) defines the verifiable GitHub release-backed build. Check a hosted deployment against its pinned data checksums before relying on its provenance.

## Selected image previews

| 01 | 02 | 03 | 04 |
|:---:|:---:|:---:|:---:|
| [![Selected image 1](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/thumbnails/69b06e5a7d3d55e2884c798f38d3ff3dac740b6bb52918c35f9b481cc55cb544.webp)](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) | [![Selected image 2](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/thumbnails/782f9663f510716d2fd7caca8bc9aa7b01c4a41bb3f82ef68c7934fc04c70a40.webp)](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) | [![Selected image 3](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/thumbnails/ef0f9ab36054fb2d19c38648c910f4f941bfb49976e80f14a555798b986a8795.webp)](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) | [![Selected image 4](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/thumbnails/3747e4b480fe8214ef5549a0db59fd7781b5fe4e84f03b938c8c2db2ae1dae09.webp)](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) |

## Collection and evidence

| Measure | Current artifact-backed revision |
|---|---:|
| Curated sets / selected images | **51 / 204** (four per set) |
| Unique original / public derivative SHA-256 identities | **204 / 204** |
| Curated image resolution | **1024 × 1024** |
| Verified TPU run mappings | **51** |
| UI languages | **EN, VI, ZH, JA, KO, DE, TH** |
| Verified topology | **8 TPU devices, 4 × 2 mesh, batch size 4** |

All 204 published images have SHA-256 mappings to documented TPU execution evidence. The runs demonstrate four seeded image outputs per batch on an eight-device mesh; a 4 x 2 mesh alone does not prove four independent serving processes.


### Image fidelity and traceable evidence

The gallery preserves approved image outputs without cosmetic changes to conceal artifacts. Image-quality observations are separate from seed, prompt and original-output SHA-256 verification; inspect the normalized evidence record for each set.

Public full-resolution images are **watermarked derivatives**. Original unwatermarked PNG outputs remain private. Catalog `sha256` identifies original outputs; `public_sha256` identifies the distributed PNG. The UI pairs every filename with its hash.

## Quick start: build and preview the website

Requires Python 3, Git, access to the v1.0.0 Release archives, and optionally Node.js. **No TPU/GPU is needed** to build or validate the static gallery.

```bash
git clone https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase.git
cd Mage-Flow-Turbo-TPU-v5e8-Showcase

# Required only while the repository/Release is private:
# export GITHUB_TOKEN="$(gh auth token)"

python3 tools/artifact_pipeline.py build \
  --repo . \
  --manifest manifests/artifacts-v1.0.0.json \
  --output dist/showcase-site

SHOWCASE_PUBLIC_ROOT="$PWD/dist/showcase-site" \
  python3 -m unittest discover -s tests -p 'test_*.py' -q
if command -v node >/dev/null 2>&1; then
  node --check dist/showcase-site/app.js
fi
python3 -m http.server 8787 --directory dist/showcase-site
```

Open `http://localhost:8787/`. The builder **downloads → validates size/SHA-256 → safely extracts → verifies** three pinned archives. It rejects mismatched files without silently changing an existing deployment. Offline builds can instead pass `--artifacts-dir /path/to/archives`. Public releases support anonymous downloads; **private** releases require `GITHUB_TOKEN`. See the [deployment and rollback guide](docs/ARTIFACT-DEPLOYMENT.md).

Git intentionally holds source, tests, build tools, translations, documentation and the pinned manifest—not the catalog, historical JSON, thumbnails or full-resolution PNG deployment assets. The latter are restored into `dist/showcase-site/`. **Building does not deploy the site or change repository visibility.**

## Executed Kaggle acceptance evidence

- [Previously executed Kaggle acceptance notebook](https://www.kaggle.com/code/dangkhoa2016/mage-flow-turbo-tpu-v5e8-public-acceptance): an evidence record for **four 512 × 512 outputs** with seeds **42–45**, not the **1024 × 1024 curated gallery** or any individual curated set.

The Kaggle acceptance notebook is not needed to browse, build or deploy the gallery.

## Architecture and release contract

The browser loads HTML/CSS/JS, seven `i18n/*.json` files, a catalog, thumbnails and published evidence. Timing evidence, TPU execution and exact output identity are distinct; all published images have exact output SHA-256 mappings, while the availability of original prompt-source records is documented separately.

| Tracked in Git | Reconstructed from pinned v1.0.0 assets |
|---|---|
| `showcase-public/` HTML/CSS/JS, i18n, license | `data/showcase.json`, `evidence/index.json` |
| `tools/`, `tests/`, CI, manifest | `evidence/normalized/sets/*.json`, `evidence/timing/**/*.json`, `evidence/execution/*.json` |
| EN/VI documentation | `thumbnails/*.webp`, `assets/images/sets/**/*.png` |

Every build verifies exact SHA-256 values from the checked-out manifest, rather than trusting only an archive filename.

## Documentation

[Architecture](docs/ARCHITECTURE.md) · [Evidence](docs/EVIDENCE.md) · [Artifact deployment](docs/ARTIFACT-DEPLOYMENT.md) · [Asset policy](docs/ASSET-POLICY.md) · [Validation](docs/VALIDATION.md) · [Changelog](CHANGELOG.md) · [Release notes](RELEASE-NOTES.md)

[Contributing](.github/CONTRIBUTING.md) · [Security](.github/SECURITY.md) · [Support](.github/SUPPORT.md)

Documentation is paired in **English and Vietnamese**, while the interface supports **seven languages**.

## Related work

[TPU source/model](https://github.com/dangkhoa2016/Mage-Flow-Turbo-On-TPU-v5e8) · [GPU T4×2 experiments](https://github.com/dangkhoa2016/Mage-Flow-Turbo-And-Mage-Flow-Edit-Turbo-On-T4x2-GPU) · [Native inference](https://github.com/dangkhoa2016/Mage-Flow-Turbo-Native-Inference)

## License

[MIT License](LICENSE). © 2026 **Đăng Khoa** — `i.am@dangkhoa.dev`.
