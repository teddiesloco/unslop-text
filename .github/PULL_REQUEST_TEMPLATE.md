## Tóm tắt thay đổi
<!-- Mô tả ngắn gọn điều bạn vừa sửa hoặc bổ sung -->

## Kiểm định bắt buộc trước khi merge
- [ ] `python3 scripts/unslop_cli.py doctor --no-star-prompt` đạt **7/7**
- [ ] `python3 scripts/unslop_cli.py eval --no-star-prompt` đạt **100%** (0 ca trượt)
- [ ] `python3 scripts/unslop_bench.py` đạt **F1 100%**, **FPR 0.0%**, **Fact-Preservation 10/10**
- [ ] `python3 -m unittest discover -s tests -v` xanh 100% (bao gồm cổng SHA-256 Zero-Leak)
- [ ] `python3 scripts/build_full.py --check` báo khớp 100%
- [ ] Không chứa tên cá nhân bên thứ ba, link tài khoản ngoài, đường dẫn máy cá nhân hoặc ký tự CJK/Cyrillic
