# Kiểm thử và xác minh

> Language / Ngôn ngữ: [English](VALIDATION.md) | **Tiếng Việt**

## Phạm vi kiểm thử

Bộ kiểm thử CPU xác minh catalog 51 bộ / 204 ảnh, SHA-256, 51 ánh xạ bằng chứng TPU, descriptor chuẩn hóa, bản dịch, giao diện gallery và giải nén an toàn. Không chạy inference TPU/GPU.

Bản clone mã nguồn cần ba archive của Release để dựng website hoàn chỉnh. Release private cần `GITHUB_TOKEN` được cấp quyền; Release public có thể tải không cần token.

```bash
python3 tools/artifact_pipeline.py build --repo . \
  --manifest manifests/artifacts-v1.0.0.json --output dist/showcase-site
SHOWCASE_PUBLIC_ROOT="$PWD/dist/showcase-site" \
  python3 -m unittest discover -s tests -p 'test_*.py' -q
node --check dist/showcase-site/app.js
git diff --check
```

Nếu dựng offline, dùng `--artifacts-dir /path/to/archives`. Quy trình dừng khi checksum cố định, file bắt buộc, định danh ảnh hoặc tính toàn vẹn của bằng chứng công khai không khớp.

Trước khi thay thế các archive trên GitHub Release, có thể nghiệm thu bộ ba archive mới bằng `SHOWCASE_CI_ARTIFACTS_DIR=/path/to/archives SHOWCASE_CI_OUTPUT=/tmp/mage-flow-verified-site python3 tools/ci_publication.py`. CI thực trên GitHub chỉ nghiệm thu **archive đã phát hành** nếu SHA-256 khớp manifest mới và chủ động FAIL cho đến khi cả ba file Release được đồng bộ; không âm thầm sử dụng dữ liệu Release cũ.

`raw_sha256` là checksum tham chiếu của hồ sơ nguồn; `public_sha256` là checksum có thể tự kiểm tra từ tệp bằng chứng đã công bố. Tests không khẳng định đang nắm giữ các tệp nguồn không phát hành. Xem [bằng chứng](EVIDENCE.vi.md).
