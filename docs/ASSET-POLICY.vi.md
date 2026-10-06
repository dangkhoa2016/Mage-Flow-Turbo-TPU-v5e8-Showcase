# Chính sách tài nguyên công khai

> Language / Ngôn ngữ: [English](ASSET-POLICY.md) | **Tiếng Việt**

Repository Git lưu mã nguồn giao diện, bảy bản dịch, tests, tài liệu và manifest có checksum cố định. Dữ liệu website, bằng chứng, thumbnail và PNG được phân phối qua GitHub Release `v1.0.0`, không nhân bản vào lịch sử mã nguồn.

Website sử dụng ba archive bắt buộc:
- `showcase-data-v1.0.0.tar.gz`: catalog, 51 descriptor, 204 thumbnail và evidence index.
- `historical-evidence-v1.0.0.tar.gz`: 57 bản ghi bằng chứng an toàn để công bố.
- `public-watermarked-images-v1.0.0.tar.gz`: 204 PNG tuyển chọn có watermark.

Chỉ phát hành các ảnh phái sinh đã được phê duyệt. Không phân phối PNG gốc chưa watermark, model weights, bằng chứng nguồn riêng, định danh máy hoặc thông tin xác thực. `sha256` của ảnh định danh output gốc, còn `public_sha256` kiểm tra bản phái sinh được phân phối. Checksum của bằng chứng nguồn và bản ghi công khai cũng có mục đích riêng biệt.

Mỗi lần dựng website đều xác minh kích thước và SHA-256 chính xác của archive theo [manifest](../manifests/artifacts-v1.0.0.json), kiểm tra từng tệp sau giải nén và từ chối archive không an toàn. Tên asset đơn thuần không đủ bảo đảm tính toàn vẹn.

Xem [triển khai](ARTIFACT-DEPLOYMENT.vi.md) và [bằng chứng](EVIDENCE.vi.md).
