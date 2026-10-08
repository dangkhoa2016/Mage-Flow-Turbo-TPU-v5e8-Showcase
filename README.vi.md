# Mage-Flow-Turbo trên TPU v5e-8 — Production Showcase

[![CI](https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase/actions/workflows/ci.yml)
![Showcase](https://img.shields.io/badge/51%20sets-204%20images-5b5bd6)
![Runtime](https://img.shields.io/badge/JAX-TPU%20v5e--8-ff6f00)
![Languages](https://img.shields.io/badge/UI-7%20languages-16a34a)
[![MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 🌐 Language / Ngôn ngữ: [English](README.md) | **Tiếng Việt**

Bộ sưu tập ảnh **Mage-Flow-Turbo có bằng chứng kiểm chứng được**, sử dụng **JAX trên TPU v5e-8**, với giao diện bảy ngôn ngữ. Dự án kết hợp ảnh tuyển chọn, hồ sơ nguồn gốc, quy trình phát hành pin checksum và website tĩnh tương thích thiết bị di động. Đây là repository **trưng bày kết quả**, không phải dịch vụ inference.

**Truy cập:** [Website](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) · [Release v1.0.0](https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase/releases/tag/v1.0.0) · [Model và mã nguồn TPU](https://github.com/dangkhoa2016/Mage-Flow-Turbo-On-TPU-v5e8) · [Notebook nghiệm thu đã chạy](https://www.kaggle.com/code/dangkhoa2016/mage-flow-turbo-tpu-v5e8-public-acceptance)

[Manifest](manifests/artifacts-v1.0.0.json) xác định chính xác bộ dữ liệu có thể dựng lại từ GitHub Release. Khi đánh giá website đang hoạt động, cần đối chiếu checksum dữ liệu với manifest.

## Ảnh xem trước

| 01 | 02 | 03 | 04 |
|:---:|:---:|:---:|:---:|
| [![Ảnh tuyển chọn 1](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/thumbnails/69b06e5a7d3d55e2884c798f38d3ff3dac740b6bb52918c35f9b481cc55cb544.webp)](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) | [![Ảnh tuyển chọn 2](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/thumbnails/782f9663f510716d2fd7caca8bc9aa7b01c4a41bb3f82ef68c7934fc04c70a40.webp)](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) | [![Ảnh tuyển chọn 3](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/thumbnails/ef0f9ab36054fb2d19c38648c910f4f941bfb49976e80f14a555798b986a8795.webp)](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) | [![Ảnh tuyển chọn 4](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/thumbnails/3747e4b480fe8214ef5549a0db59fd7781b5fe4e84f03b938c8c2db2ae1dae09.webp)](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) |

## Tổng quan dữ liệu và bằng chứng

| Hạng mục | Revision hiện tại từ artifacts |
|---|---:|
| Bộ ảnh tuyển chọn / số ảnh | **51 / 204** (mỗi bộ bốn ảnh) |
| SHA-256 ảnh gốc / derivative public duy nhất | **204 / 204** |
| Độ phân giải ảnh tuyển chọn | **1024 × 1024** |
| Hồ sơ chạy TPU đã xác minh | **51** |
| Lượt chạy ánh xạ chính xác / số ảnh ánh xạ | **51 / 204** |
| Ngôn ngữ giao diện | **EN, VI, ZH, JA, KO, DE, TH** |
| Cấu trúc TPU đã chứng minh | **8 thiết bị, mesh 4 × 2, batch bốn ảnh** |

Toàn bộ 204 ảnh công bố có ánh xạ SHA-256 tới hồ sơ thực thi TPU. Bằng chứng xác nhận bốn ảnh có seed riêng trong một batch trên mesh tám thiết bị; mesh 4 x 2 không tự chứng minh bốn tiến trình phục vụ model độc lập.


### Tính nguyên vẹn của ảnh và bằng chứng truy xuất

Gallery giữ nguyên nội dung ảnh đầu ra đã tuyển chọn, không chỉnh sửa để che khuyết điểm. Nhận xét chất lượng hình ảnh được phân biệt với bằng chứng seed, prompt và SHA-256 của output gốc; có thể đối chiếu trong hồ sơ chuẩn hóa của từng bộ.

PNG full-resolution công khai là **bản phái sinh có watermark**. Không phân phối output gốc chưa watermark. Trong catalog, `sha256` định danh ảnh gốc còn `public_sha256` định danh ảnh đang công bố. Giao diện gắn từng filename với hash tương ứng.

## Bắt đầu nhanh — dựng và xem website

Cần Python 3, Git và quyền truy cập archives v1.0.0; Node.js dùng để kiểm tra cú pháp nếu cần. **Không cần TPU/GPU** để dựng hoặc kiểm thử gallery.

```bash
git clone https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase.git
cd Mage-Flow-Turbo-TPU-v5e8-Showcase

# Chỉ khi GitHub repository/Release còn private:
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

Mở `http://localhost:8787/`. Pipeline **tải về → kiểm tra kích thước/SHA-256 → giải nén an toàn → xác minh dữ liệu** của ba archives đúng manifest. Nếu sai checksum, build **dừng an toàn**, không âm thầm thay đổi website cũ. Dựng offline bằng `--artifacts-dir /path/to/archives`. Khi Release công khai có thể tải không cần token; Release **private** vẫn yêu cầu `GITHUB_TOKEN`. Xem [hướng dẫn triển khai và khôi phục](docs/ARTIFACT-DEPLOYMENT.vi.md).

Git chủ động lưu mã nguồn, tests, build tools, bản dịch, tài liệu và manifest; **không** chứa catalog, historical JSON, thumbnails hoặc PNG full-resolution phục vụ deploy. Những file này được phục hồi vào `dist/showcase-site/` từ archives. Lệnh build không tự deploy hoặc đổi quyền truy cập repository.

## Bằng chứng nghiệm thu Kaggle đã thực thi

- [Notebook nghiệm thu đã chạy trên Kaggle](https://www.kaggle.com/code/dangkhoa2016/mage-flow-turbo-tpu-v5e8-public-acceptance): bằng chứng đã được ghi nhận với bốn ảnh **512 × 512**, seeds **42–45**. Không được nhầm với gallery **1024 × 1024** hoặc bất kỳ bộ ảnh tuyển chọn cụ thể nào.

Không cần chạy notebook để xem, dựng hoặc deploy website tĩnh.

## Kiến trúc và dữ liệu

Trình duyệt tải HTML/CSS/JS, bảy file `i18n/*.json`, catalog, thumbnails và bằng chứng công khai. Dự án tách biệt bằng chứng thời gian chạy, thực thi TPU đã xác minh và định danh output ánh xạ chính xác; **không tự suy diễn** nếu thiếu dữ liệu.

| Có sẵn trong Git | Phục hồi từ assets v1.0.0 đã pin checksum |
|---|---|
| `showcase-public/` HTML/CSS/JS, i18n, license | `data/showcase.json`, `evidence/index.json` |
| `tools/`, `tests/`, CI, manifest | `evidence/normalized/sets/*.json`, `evidence/timing/**/*.json`, `evidence/execution/*.json` |
| Tài liệu song ngữ | `thumbnails/*.webp`, `assets/images/sets/**/*.png` |

Mỗi lần build xác minh SHA-256 chính xác của ba archive trong manifest; tên file đơn thuần không đủ chứng minh tính toàn vẹn.

## Tài liệu

[Kiến trúc](docs/ARCHITECTURE.vi.md) · [Bằng chứng](docs/EVIDENCE.vi.md) · [Triển khai artifacts](docs/ARTIFACT-DEPLOYMENT.vi.md) · [Chính sách assets](docs/ASSET-POLICY.vi.md) · [Kiểm thử](docs/VALIDATION.vi.md) · [Changelog](CHANGELOG.vi.md) · [Release notes](RELEASE-NOTES.vi.md)

[Đóng góp](.github/CONTRIBUTING.vi.md) · [Bảo mật](.github/SECURITY.vi.md) · [Hỗ trợ](.github/SUPPORT.vi.md)

Tài liệu được duy trì song ngữ **Anh/Việt**; website hỗ trợ **bảy ngôn ngữ**.

## Các dự án liên quan

[Model và mã nguồn TPU](https://github.com/dangkhoa2016/Mage-Flow-Turbo-On-TPU-v5e8) · [Các thử nghiệm T4×2](https://github.com/dangkhoa2016/Mage-Flow-Turbo-And-Mage-Flow-Edit-Turbo-On-T4x2-GPU) · [Native inference](https://github.com/dangkhoa2016/Mage-Flow-Turbo-Native-Inference)

## Giấy phép

[MIT](LICENSE). © 2026 **Đăng Khoa** — `i.am@dangkhoa.dev`.
