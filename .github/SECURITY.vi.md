# Chính sách bảo mật

> 🌐 Language / Ngôn ngữ: [English](SECURITY.md) | **Tiếng Việt**

## Báo cáo lỗ hổng

Vui lòng báo cáo vấn đề bảo mật riêng tư tới **Đăng Khoa <i.am@dangkhoa.dev>** trước khi công bố công khai. Hãy kèm đường dẫn bị ảnh hưởng, cách tái hiện, mức tác động và biện pháp giảm thiểu nếu có.

## Dữ liệu nhạy cảm

Không commit hoặc đính kèm:

- access token, API key, cookie hoặc credential;
- file `.env` có secret;
- private tunnel credential hoặc runtime authentication material;
- credential của model/provider;
- file bí mật mang tính cá nhân hoặc riêng cho máy.

Historical evidence có thể chứa runtime path không phải secret. Các path đó là provenance và không nên bị viết lại chỉ vì chúng gắn với máy cụ thể.

## Phạm vi

Security report có thể liên quan static showcase, build/validation tools, workflow, publication packaging, evidence handling hoặc vô tình lộ secret. Tranh luận về chất lượng evidence nhưng không có tác động bảo mật nên dùng issue thông thường.
