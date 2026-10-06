# Security Policy

> 🌐 Language / Ngôn ngữ: **English** | [Tiếng Việt](SECURITY.vi.md)

## Reporting a vulnerability

Please report security issues privately to **Đăng Khoa <i.am@dangkhoa.dev>** before public disclosure. Include affected paths, reproduction steps, impact, and any proposed mitigation.

## Sensitive material

Never commit or attach:

- access tokens, API keys, cookies or credentials;
- `.env` files containing secrets;
- private tunnel credentials or runtime authentication material;
- model/provider credentials;
- personal or machine-specific secret files.

Published evidence excludes machine-specific runtime paths. Public evidence checksums verify the distributed records; source-record checksums are retained as separate provenance commitments.

## Scope

Security reports may cover the static showcase, build/validation tools, workflows, publication packaging, evidence handling, or accidental secret exposure. Evidence-quality disagreements that do not involve a security impact should use a normal issue instead.
