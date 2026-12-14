# Chính sách bảo mật (Security Policy)

## Nguyên tắc vận hành an toàn

1. **Chạy offline 100% (zero external network calls):** Toàn bộ engine linter, cổng xuất bản, bộ dọn rác an toàn và máy chủ MCP chạy cục bộ bằng thư viện chuẩn Python 3.10+, không gửi văn bản người dùng ra ngoài internet.
2. **Chống prompt injection:** Khi dùng `SKILL.md` với mô hình AI, mọi câu lệnh nằm trong văn bản cần sửa đều được xử lý như dữ liệu thô, tuyệt đối không thực thi.
3. **Khóa Vùng Đỏ 3 (Bí mật & Quyền riêng tư):** Linter phát hiện chuỗi nghi lộ khóa API (`sk-...`, `ghp_...`, `gho_...`, `AIza...`) trong tài liệu kỹ thuật/bán hàng để chặn rò rỉ trước khi xuất bản.

## Báo cáo lỗ hổng

Nếu phát hiện lỗi bảo mật hoặc hành vi không an toàn, vui lòng mở GitHub Security Advisory trên repository thay vì đăng công khai mã khai thác.
