# Public Asset Policy

> Language / Ngôn ngữ: **English** | [Tiếng Việt](ASSET-POLICY.vi.md)

The source repository tracks interface code, seven translations, tests, documentation and a checksum-pinned manifest. The website's data, evidence records, thumbnails and PNGs are distributed in GitHub Release `v1.0.0` rather than duplicated into source Git.

The deployable website uses three required archives:
- `showcase-data-v1.0.0.tar.gz`: catalog, 51 descriptors, 204 thumbnails and evidence index.
- `historical-evidence-v1.0.0.tar.gz`: 57 publication-safe evidence records.
- `public-watermarked-images-v1.0.0.tar.gz`: 204 selected watermarked PNGs.

Only approved public image derivatives are distributed. Original unwatermarked PNGs, model weights, private source evidence, machine identifiers and credentials are excluded. Image `sha256` identifies the original output; `public_sha256` verifies the distributed derivative. Evidence source and published-record checksums are likewise distinct.

Every build verifies exact archive bytes and SHA-256 values against [the manifest](../manifests/artifacts-v1.0.0.json), checks listed files after extraction, and rejects unsafe members. The Release is checksum-pinned by this repository, not by a floating asset name.

See [deployment](ARTIFACT-DEPLOYMENT.md) and [evidence](EVIDENCE.md).
