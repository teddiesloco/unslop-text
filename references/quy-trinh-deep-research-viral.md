# Quy Trình Deep-Research Bài Viral & Cập Nhật Liên Tục (`unslop learn`)

Kho khuôn viết (`rules/archetypes.json`) và 12 template (`rules/templates.json`) được thiết kế để **tiến hóa liên tục theo thị trường thật**, không đóng băng theo một thời điểm.

## Vòng lặp 5 bước khép kín (học bài viral mới → nâng cấp skill → kiểm định tự động)

```text
[1] THU THẬP CORPUS (50–100 bài/nguồn kèm reactions, comments, shares, ngày đăng, ảnh)
       ↓
[2] CHƯNG CẤT ẨN DANH (`unslop learn <posts.jsonl> --name <style-id>`)
    • Gỡ sạch 100% URL, @handle, email, SĐT, đường dẫn
    • Lọc bỏ bài quảng cáo/nhiễm AI slop (--max-sample-slop 45)
    • Phân tầng TOP 20% vs BOTTOM 50% + xu hướng sớm vs gần đây
       ↓
[3] CẬP NHẬT KHO KHUÔN / TEMPLATE (chỉ lưu thông số định lượng & khung nhịp — 0 câu nguyên văn)
       ↓
[4] CHẠY CỔNG KIỂM THỬ 5 TẦNG (doctor + eval + unslop_bench.py + unittest Zero-Leak + build_full)
       ↓
[5] VIẾT THỬ CÙNG 1 CHỦ ĐỀ BẰNG KHUÔN MỚI & ĐO `unslop gate` + `unslop compare`
```

## Định dạng tệp đầu vào khuyến nghị (`.jsonl`)

Mỗi dòng là một bản ghi JSON gồm trường `text` và (tùy chọn) số liệu tương tác để tự tách TOP 20% vs BOTTOM 50%:

```json
{"text": "Nội dung bài viết...", "reactions": 820, "comments": 95, "shares": 140, "has_image": true, "created_at": "2026-11-18"}
```

## Lệnh chạy trọn gói sau khi thu thập 50–100 bài

```bash
# 1. Phân tích & xuất Voice Profile + Archetype Candidate sạch Zero-Leak
unslop learn /tmp/corpus-new.jsonl \
  --name style-domain-x \
  --archetype-id AR-11 \
  --max-sample-slop 45 \
  --out-voice /tmp/voice-x.json \
  --out-archetype /tmp/ar-11.json

# 2. Sau khi rà thông số & duyệt nạp vào rules/archetypes.json (hoặc dùng --merge-archetype),
#    chạy ngay trọn bộ cổng kiểm định trước khi phát hành:
python3 scripts/unslop_cli.py doctor --no-star-prompt
python3 scripts/unslop_cli.py eval --no-star-prompt
python3 scripts/unslop_bench.py --export-md benchmarks/BENCHMARK.md --export-svg-dir assets
python3 -m unittest discover -s tests -v
python3 scripts/build_full.py

# 3. Xóa sạch tệp thô /tmp/corpus-new.jsonl sau khi chưng cất xong
```

## Luật bất biến khi cập nhật bản public
- **Tuyệt đối 0 dữ liệu thô** (không lưu bài gốc, không lưu tên tác giả, link profile Facebook/X/TikTok hay câu trích nguyên văn) trong cây repo public.
- Mọi thay đổi đều phải vượt cổng `tests/test_sanitize_and_integrity.py` (SHA-256 Zero-Leak) và giữ vững `F1 = 100%`, `FPR = 0.0%` trên `scripts/unslop_bench.py`.
