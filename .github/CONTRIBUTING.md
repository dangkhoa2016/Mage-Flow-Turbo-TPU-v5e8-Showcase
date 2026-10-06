# Contributing

> 🌐 Language / Ngôn ngữ: **English** | [Tiếng Việt](CONTRIBUTING.vi.md)

Thank you for helping improve the Mage-Flow-Turbo TPU v5e-8 Showcase. Changes should remain reviewable, evidence-aware, and safe to validate without access to TPU hardware unless a change explicitly concerns runtime evidence.

## Development principles

- Keep commits focused and independently reviewable.
- Preserve raw historical evidence byte-for-byte.
- Never strengthen a TPU/output identity claim without matching evidence.
- Do not commit model weights, secrets, runtime caches, full-resolution deployment PNG copies, or environment-specific files.
- Update English and Vietnamese documentation together.

## Validation

Before opening a pull request, run the repository validation commands documented in [../docs/VALIDATION.md](../docs/VALIDATION.md). At minimum, verify the showcase test suite, JSON parsing, JavaScript syntax, whitespace integrity, bilingual document pairing, and repository hygiene.

## Bilingual documentation policy

Every maintained Markdown document must have an English/Vietnamese pair in the same directory. Each pair must include a language switch near the top. A change to one side should update the other side in the same commit.

## Evidence changes

For evidence-related changes, explain:

- which set/run is affected;
- whether the source is raw historical evidence or normalized reviewer-facing metadata;
- whether any SHA-256 mapping changes;
- whether the claim is exact, partial, or not established;
- which validation proves that raw evidence remains unchanged where required.

## Pull requests

A pull request should state what changed, why it changed, which checks were run, and whether public evidence semantics changed. Avoid mixing unrelated UI, provenance, documentation, and publication changes in one commit.
