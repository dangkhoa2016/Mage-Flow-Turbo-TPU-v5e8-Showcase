# Dựng và triển khai gallery đã xác minh

> Language / Ngôn ngữ: [English](ARTIFACT-DEPLOYMENT.md) | **Tiếng Việt**

## Yêu cầu

Cần Python 3, Git và các archive Release được pin checksum để dựng gallery. Node.js là tùy chọn cho bước kiểm tra cú pháp JavaScript bổ sung. **Không cần GPU/TPU.**

Manifest xác định ba archive bắt buộc thuộc tag `v1.0.0`: catalog và thumbnail, hồ sơ bằng chứng công khai an toàn và ảnh đã watermark. Kích thước, checksum và archive root được ghi chính xác trong [manifest](../manifests/artifacts-v1.0.0.json).

## Dựng website tại máy

```bash
git clone https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase.git
cd Mage-Flow-Turbo-TPU-v5e8-Showcase
# Chỉ khi cần quyền truy cập Release private:
# export GITHUB_TOKEN="$(gh auth token)"
python3 tools/artifact_pipeline.py build --repo . \
  --manifest manifests/artifacts-v1.0.0.json \
  --output dist/showcase-site
SHOWCASE_PUBLIC_ROOT="$PWD/dist/showcase-site" \
  python3 -m unittest discover -s tests -p 'test_*.py' -q
python3 -m http.server 8787 --directory dist/showcase-site
```

Mở `http://localhost:8787/`. Khi dựng offline, thêm `--artifacts-dir /path/to/archives`. Nếu có Node.js, có thể chạy thêm `node --check dist/showcase-site/app.js`.

## Xác minh triển khai

Deploy **toàn bộ** thư mục được sinh ra, không upload riêng lẻ JSON. Giữ đồng bộ `thumbnails/`, `assets/images/sets/`, `data/`, `evidence/` và `i18n/`. So sánh SHA-256 của `data/showcase.json` và `evidence/index.json` trên domain với manifest; kiểm tra các liên kết ảnh và ngôn ngữ sau khi triển khai.

Công cụ build không tự deploy. Tùy chọn `--backup-existing` lưu thư mục output cũ trước khi thay thế. Người xem website public không cần token GitHub.
