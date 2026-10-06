# Evidence and Provenance

> Language / Ngôn ngữ: **English** | [Tiếng Việt](EVIDENCE.vi.md)

## What the showcase proves

The gallery presents 51 sets, 204 watermarked images and 51 TPU execution evidence records, with SHA-256 mappings for every published output.

Recorded TPU execution, timing measurements, image identity, and prompt adherence are separate properties. A successful TPU run does not prove that every image follows the prompt perfectly.

## Public evidence contract

The gallery publishes normalized set descriptors and checksum-verified TPU execution and timing evidence.

- `raw_sha256` is a commitment to the corresponding source evidence record.
- `public_sha256` verifies the publication-safe evidence file.
- Image `sha256` identifies the original model output.
- Image `public_sha256` identifies the watermarked PNG offered to visitors.

An output is declared an exact match only when the original output SHA-256, seed and recorded run establish that relationship. A path or a similar-looking image never establishes identity by itself.

## Architecture claim

Where supported, the recorded configuration is an eight-device TPU v5e-8 mesh of shape 4 × 2, processing four-image batches. This is **not** evidence of four independent model instances.

## Quality and limitations

One curated set visibly contains outputs that do not fully satisfy the requested subject count. The images are presented without retouching to hide this limitation. This is a prompt-adherence observation, not a failure of execution evidence.

For file-level verification, see [published evidence](../showcase-public/evidence/README.md) and [validation](VALIDATION.md).

### Published prompt provenance

Each normalized descriptor contains only links to files that are actually distributed under its `raw_evidence` list. Its `prompt_provenance.public_source` field identifies the available public reference and its scope. `published-execution-record` means the public record contains the prompt and SHA-256-mapped outputs; `redacted-source-summary-published` means a sanitized source summary is available; `catalog-prompt-only` means the original prompt-source file is not included and the selected prompt is visible in the catalog. This last status does **not** invalidate the separately verified image/output mapping.
