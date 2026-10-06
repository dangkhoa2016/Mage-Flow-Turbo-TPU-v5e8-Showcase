# Đóng góp

> 🌐 Language / Ngôn ngữ: [English](CONTRIBUTING.md) | **Tiếng Việt**

Cảm ơn bạn đã giúp cải tiến Mage-Flow-Turbo TPU v5e-8 Showcase. Mọi thay đổi cần dễ review, tôn trọng evidence và có thể validation an toàn mà không cần TPU, trừ khi thay đổi đó trực tiếp liên quan đến runtime evidence.

## Nguyên tắc phát triển

- Giữ commit tập trung và có thể review độc lập.
- Bảo toàn raw historical evidence theo từng byte.
- Không tăng mức độ claim về TPU/output identity nếu không có evidence tương ứng.
- Không commit model weights, secrets, runtime caches, full-resolution deployment PNG hoặc các tệp liên kết riêng cho môi trường.
- Cập nhật tài liệu English và Vietnamese cùng nhau.

## Validation

Trước khi mở pull request, chạy các lệnh validation được ghi trong [../docs/VALIDATION.vi.md](../docs/VALIDATION.vi.md). Tối thiểu cần kiểm tra showcase test suite, JSON parsing, JavaScript syntax, whitespace integrity, cặp tài liệu song ngữ và repository hygiene.

## Chính sách tài liệu song ngữ

Mọi tài liệu Markdown được duy trì phải có cặp English/Vietnamese trong cùng thư mục. Mỗi cặp phải có language switch gần đầu tài liệu. Khi sửa một phía, phía còn lại nên được cập nhật trong cùng commit.

## Thay đổi evidence

Với thay đổi liên quan evidence, hãy nêu rõ:

- set/run nào bị ảnh hưởng;
- nguồn là raw historical evidence hay normalized reviewer-facing metadata;
- SHA-256 mapping có thay đổi hay không;
- claim là exact, partial hay not established;
- validation nào chứng minh raw evidence vẫn nguyên vẹn ở nơi bắt buộc.

## Pull request

Pull request cần mô tả thay đổi, lý do, các kiểm tra đã chạy và public evidence semantics có thay đổi hay không. Tránh trộn các thay đổi UI, provenance, documentation và publication không liên quan trong cùng một commit.
