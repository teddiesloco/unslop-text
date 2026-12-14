# Hướng dẫn đóng góp (Contributing)

Chào mừng mọi đóng góp giúp văn viết tiếng Việt và tiếng Anh rõ ràng, tự nhiên và trung thực hơn.

## Quy tắc chung

1. **Zero dependencies:** Mọi script trong `scripts/` chỉ dùng thư viện chuẩn Python 3.10+.
2. **Rules-as-Data:** Thêm hoặc sửa quy tắc nhận diện tại `rules/rules.json`, sau đó bổ sung ca kiểm thử vào `tests/` và `evals/evals.json`.
3. **Không phạt nhầm văn bản chuẩn:** Mọi luật mới phải vượt kiểm thử không báo lỗi oan trên văn bản hành chính chuẩn (Nghị định 30/2020/NĐ-CP, Hướng dẫn 05-HD/VPTW) và phiếu thao tác kỹ thuật.
4. **Sạch thông tin nội bộ & bên thứ ba:** Không đưa khóa API, đường dẫn máy cá nhân, dữ liệu khách hàng hoặc tên thương hiệu/cá nhân bên thứ ba không cần thiết vào bộ luật hay ví dụ.

## Kiểm định trước khi mở Pull Request

```bash
python3 scripts/unslop_cli.py doctor
python3 scripts/unslop_cli.py eval
python3 -m unittest discover -s tests -v
python3 scripts/build_full.py --check
```
