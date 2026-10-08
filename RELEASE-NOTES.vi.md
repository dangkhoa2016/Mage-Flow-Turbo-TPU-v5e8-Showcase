# Mage-Flow-Turbo TPU v5e-8 Showcase — 1.0.0

> Language / Ngôn ngữ: [English](RELEASE-NOTES.md) | **Tiếng Việt**

## Tổng quan

Phiên bản **1.0.0** giới thiệu gallery tĩnh responsive với bảy ngôn ngữ, trưng bày kết quả tạo ảnh bằng Mage-Flow-Turbo, JAX và TPU v5e-8. Đây là dự án showcase và phân phối kết quả tuyển chọn có thể kiểm tra, **không phải** API inference.

## Điểm nổi bật

- **51 bộ ảnh tuyển chọn**, gồm **204 ảnh 1024 × 1024** được công bố có watermark.
- Tìm kiếm, tags, lọc danh mục, giao diện responsive, xem ảnh lớn và bảy ngôn ngữ.
- Catalog có provenance và các tệp bằng chứng công khai được kiểm tra checksum riêng.
- **51 hồ sơ bằng chứng thực thi TPU**, liên kết SHA-256 tới toàn bộ **204 ảnh được công bố**.
- Dựng website tĩnh có thể tái lập từ ba archive Release đã pin checksum.
- Kiểm thử CPU và hồ sơ nghiệm thu Kaggle được lưu giữ riêng.

## Bằng chứng và giới hạn

Mỗi kết luận có phạm vi riêng: thực thi TPU, số liệu thời gian, định danh output và mức độ đáp ứng prompt không đồng nghĩa với nhau. Bộ bằng chứng phân phối công khai đã được lọc thông tin riêng; không phát hành tệp nguồn nguyên bản. Checksum nguồn `raw_sha256` khác mục đích với `public_sha256` của tệp bằng chứng công khai.

Ảnh được công bố dưới dạng **bản phái sinh có watermark**. Không phân phối ảnh gốc chưa watermark, đường dẫn workspace, định danh máy hay khóa truy cập. Một số ảnh chưa đáp ứng hoàn toàn một số ràng buộc của prompt; những giới hạn này được ghi nhận rõ ràng.

Topology đã có bằng chứng là TPU v5e-8 gồm tám thiết bị, mesh 4 × 2 và batch bốn ảnh; **không** khẳng định có bốn instance model độc lập.

## Dựng và kiểm chứng

Xem [Hướng dẫn bắt đầu](README.vi.md) để clone repository, dựng lại website, kiểm tra checksum và chạy local server. Ba archive bắt buộc và SHA-256 chính xác được công bố trong [manifest](manifests/artifacts-v1.0.0.json).

[Website](https://mage-flow-turbo-tpu-v5e8-showcase.dangkhoa.dev/) · [Bằng chứng](docs/EVIDENCE.vi.md) · [Triển khai](docs/ARTIFACT-DEPLOYMENT.vi.md) · [Nghiệm thu Kaggle](https://www.kaggle.com/code/dangkhoa2016/mage-flow-turbo-tpu-v5e8-public-acceptance)

## Giấy phép

MIT — © 2026 Đăng Khoa <i.am@dangkhoa.dev>.
