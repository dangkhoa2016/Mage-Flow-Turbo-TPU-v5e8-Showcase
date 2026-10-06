# Bằng chứng và nguồn gốc dữ liệu

> Language / Ngôn ngữ: [English](EVIDENCE.md) | **Tiếng Việt**

## Dự án chứng minh những gì

Gallery gồm 51 bộ ảnh, 204 ảnh có watermark và 51 hồ sơ bằng chứng thực thi TPU, với ánh xạ SHA-256 tới toàn bộ ảnh công bố.

Thực thi TPU, thời gian xử lý, định danh ảnh và mức độ tuân thủ prompt là các thuộc tính khác nhau. Một lần chạy TPU thành công không đồng nghĩa mọi ảnh đều hoàn toàn đúng prompt.

## Hợp đồng bằng chứng công khai

Gallery phân phối descriptor chuẩn hóa và các hồ sơ bằng chứng thực thi, thời gian được kiểm tra checksum.

- `raw_sha256` là checksum tham chiếu đến hồ sơ nguồn tương ứng.
- `public_sha256` dùng để kiểm tra tệp bằng chứng đã công bố.
- `sha256` của ảnh định danh output model nguyên bản.
- `public_sha256` của ảnh định danh PNG có watermark phân phối cho người xem.

Chỉ xác nhận ánh xạ chính xác khi SHA-256 của output gốc, seed và hồ sơ chạy chứng minh quan hệ đó. Đường dẫn hoặc hình ảnh trông giống nhau không đủ làm bằng chứng.

## Phạm vi khẳng định kiến trúc

Khi có bằng chứng, cấu hình được ghi nhận là TPU v5e-8 gồm tám thiết bị với mesh 4 × 2 và batch bốn ảnh. Điều này **không** chứng minh có bốn instance model độc lập.

## Chất lượng và giới hạn

Một bộ ảnh tuyển chọn có output chưa tuân thủ đầy đủ yêu cầu về số lượng đối tượng. Ảnh được giữ nguyên, không chỉnh sửa nhằm che giấu hạn chế này. Đây là nhận xét về khả năng tuân thủ prompt, không phải bằng chứng thất bại khi thực thi TPU.

Để xác minh từng tệp, xem [bằng chứng công khai](../showcase-public/evidence/README.vi.md) và [kiểm thử](VALIDATION.vi.md).

### Phạm vi công bố nguồn prompt

Trường `raw_evidence` trong mỗi descriptor chỉ liệt kê các hồ sơ thực sự có mặt trong gói công khai. Trường `prompt_provenance.public_source` mô tả tham chiếu và phạm vi kiểm chứng: `published-execution-record` là hồ sơ thực thi có prompt và ánh xạ SHA-256; `redacted-source-summary-published` là bản tóm tắt nguồn đã được lược bỏ thông tin nhạy cảm; `catalog-prompt-only` cho biết tệp nguồn prompt gốc không được phân phối và prompt tuyển chọn được công bố trong catalog. Trạng thái cuối **không có nghĩa** ánh xạ ảnh/đầu ra TPU chưa được xác minh.
