# Mage-Flow-Turbo TPU v5e-8 Showcase — 1.0.0

> Language / Ngôn ngữ: **English** | [Tiếng Việt](RELEASE-NOTES.vi.md)

## Overview

Version **1.0.0** presents a responsive, seven-language static gallery of image-generation results produced using Mage-Flow-Turbo with JAX on TPU v5e-8. It is a showcase and an inspectable distribution of selected results, **not** an inference API.

## Highlights

- **51 curated sets** containing **204 selected 1024 × 1024 images** with public watermarks.
- Search, tags, category filtering, responsive gallery, full-image viewing, and seven localized interfaces.
- Provenance-oriented catalog and individually checksummed published evidence.
- **51 TPU execution evidence records**, with SHA-256 mappings for all **204 published images**.
- Reproducible static-site assembly from three checksum-pinned Release archives.
- CPU-only validation and a separately preserved Kaggle acceptance record.

## Evidence and limitations

Evidence is deliberately bounded: recorded execution, timing observations, output identity and visual prompt adherence are separate claims. The public evidence collection is a privacy-filtered copy; source evidence is not redistributed. Source-record `raw_sha256` commitments remain distinct from the published evidence file's `public_sha256`.

Images are published as **watermarked derivatives**. Unwatermarked originals, workspace paths, machine identifiers and credentials are not distributed. Some outputs visibly differ from specific prompt constraints; such limitations are documented rather than concealed.

The supported recorded topology is an eight-device TPU v5e-8 mesh of shape 4 × 2 with four-image batches, **not** four independent model instances.

## Build and verify

Use the [Quick Start](README.md) to clone the repository, reconstruct the site, verify checksums and serve it locally. All required archives and their exact SHA-256 values are listed in the [manifest](manifests/artifacts-v1.0.0.json).

[Live gallery](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) · [Evidence](docs/EVIDENCE.md) · [Deployment](docs/ARTIFACT-DEPLOYMENT.md) · [Kaggle acceptance](https://www.kaggle.com/code/dangkhoa2016/mage-flow-turbo-tpu-v5e8-public-acceptance)

## License

MIT — © 2026 Đăng Khoa <i.am@dangkhoa.dev>.
