# Published evidence and provenance

> Language / Ngôn ngữ: **English** | [Tiếng Việt](README.vi.md)

The gallery publishes a curated, verifiable evidence view for each selected image. It distinguishes an image's identity, recorded TPU execution, timing observations, and the degree to which a published image can be linked to a verified run.

## Evidence layout

- `index.json`: verified runs, selected-output mapping status, and evidence file checksums.
- `normalized/sets/*.json`: one consistent descriptor for every curated set.
- `timing/*.json`: publication-safe copies of available execution or timing records.

## Integrity and scope

`raw_sha256` identifies an original source evidence record retained by its owner; that source file is not distributed with this gallery. `public_sha256` verifies the corresponding published, privacy-filtered evidence file. The two hashes serve **different purposes** and are not expected to match.

For image files, `sha256` identifies the original model output, while `public_sha256` identifies the watermarked image distributed here. An exact mapping is only asserted where the preserved seed, output identity, and recorded execution support it. No identity is inferred merely from a filename or visual similarity.

The public evidence intentionally excludes machine identifiers, local workspace paths, credentials and other environment-specific references. These exclusions do not change the published image pixels or claim that a redacted evidence file is byte-identical to the source record.

For methodology and limitations, see [Evidence and provenance](https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase/blob/main/docs/EVIDENCE.md) and [Validation](https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase/blob/main/docs/VALIDATION.md).
