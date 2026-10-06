# Kiến trúc

> Language / Ngôn ngữ: [English](ARCHITECTURE.md) | **Tiếng Việt**

Dự án là **website công bố dữ liệu tĩnh**, không phải API inference. Các lớp giao diện gồm HTML, CSS, JavaScript, bảy tệp ngôn ngữ, catalog tuyển chọn, thumbnails và ảnh PNG có watermark.

Repository mã nguồn chứa giao diện, tài liệu, tests, manifest và công cụ dựng website. Website hoàn chỉnh được phục hồi từ ba archive Release đã pin checksum. Quá trình build không chạy model.

## Mô hình bằng chứng

Gallery công bố 51 descriptor chuẩn hóa và 57 hồ sơ thực thi/thời gian an toàn để phân phối. Mỗi tệp có checksum riêng. Checksum của bản ghi nguồn được giữ như tham chiếu, nhưng tệp nguồn riêng cho môi trường thực thi không được phát hành. Bản bằng chứng công khai **không** được mô tả là giống nguyên byte với hồ sơ nguồn.

Ánh xạ output tuyển chọn chính xác cần SHA-256 của output nguồn và seed tương ứng. Dữ liệu thời gian đơn lẻ không đủ chứng minh thực thi TPU; chạy TPU thành công cũng không bảo đảm tuân thủ hoàn toàn prompt.

## Ranh giới inference

Khi đã kiểm chứng, cấu hình được ghi nhận là tám thiết bị TPU v5e-8, mesh 4 × 2 và batch bốn ảnh. Gallery không chạy model.

Xem [bằng chứng](EVIDENCE.vi.md), [chính sách tài nguyên](ASSET-POLICY.vi.md) và [kiểm thử](VALIDATION.vi.md).
