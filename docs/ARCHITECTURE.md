# Architecture

> Language / Ngôn ngữ: **English** | [Tiếng Việt](ARCHITECTURE.vi.md)

The project is a **static publication**, not an inference API. Its browser-facing layers comprise HTML, CSS, JavaScript, seven localization files, the curated catalog, thumbnails and downloadable watermarked PNGs.

The source repository contains the UI, documentation, verification tests, release manifest and assembly tools. The full website is reconstructed from three checksum-pinned Release archives. Generation does not occur during a site build.

## Evidence model

The public gallery uses 51 normalized descriptors and 57 publication-safe execution/timing records. Each file is independently checksummed. Original source-record checksums remain identifiable as commitments, but original machine-specific source files are not included. A published evidence copy is **not** represented as byte-identical to the source.

An exact selected-output mapping requires a verified source-output SHA-256 and corresponding seed. Timing alone does not prove TPU execution, and TPU execution alone does not establish complete prompt adherence.

## Inference boundary

The documented topology, where verified, is eight TPU v5e-8 devices with a 4 × 2 mesh generating a four-image batch. The gallery does not host a model.

See [evidence](EVIDENCE.md), [asset policy](ASSET-POLICY.md) and [validation](VALIDATION.md).
