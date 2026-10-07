# Bằng chứng công khai và nguồn gốc dữ liệu

> Language / Ngôn ngữ: [English](README.md) | **Tiếng Việt**

Gallery công bố lớp bằng chứng có thể kiểm tra cho từng ảnh được tuyển chọn. Lớp này phân biệt định danh ảnh, thông tin thực thi TPU đã ghi nhận, số liệu thời gian và mức độ chứng minh được quan hệ giữa ảnh công bố với lần chạy đã xác minh.

## Cấu trúc bằng chứng

- `index.json`: các lần chạy đã xác minh, trạng thái ánh xạ output và checksum của tệp bằng chứng.
- `normalized/sets/*.json`: descriptor thống nhất cho từng bộ ảnh.
- `timing/*.json`: các bản ghi thực thi hoặc thời gian có sẵn đã được chuẩn hóa để công bố an toàn.

## Tính toàn vẹn và giới hạn

`raw_sha256` định danh bản ghi bằng chứng nguồn do chủ sở hữu lưu trữ; tệp nguồn đó không được phân phối trong gallery. `public_sha256` dùng để kiểm tra bản bằng chứng đã được lọc thông tin riêng tư. **Hai checksum có mục đích khác nhau**, không nhất thiết trùng nhau.

Đối với ảnh, `sha256` định danh output gốc của model, còn `public_sha256` định danh ảnh có watermark được phát hành. Chỉ xác nhận ánh xạ chính xác khi seed, định danh output và hồ sơ thực thi hỗ trợ kết luận đó. Không suy diễn chỉ từ tên tệp hoặc hình ảnh tương tự.

Bằng chứng công khai không chứa định danh máy, đường dẫn workspace cục bộ, khóa truy cập hoặc tham chiếu riêng cho môi trường thực thi. Việc lược bỏ này không làm thay đổi pixel ảnh được công bố và không khẳng định rằng bản bằng chứng đã biên tập giống nguyên byte với tệp nguồn.

Xem thêm [Bằng chứng và provenance](https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase/blob/main/docs/EVIDENCE.vi.md) và [Kiểm thử](https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase/blob/main/docs/VALIDATION.vi.md).
