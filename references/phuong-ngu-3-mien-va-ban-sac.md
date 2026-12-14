# Phương Ngữ 3 Miền Việt Nam & Living Persona Engine (`v6.1.0`)

## 1. Tại sao sạch AI slop thôi vẫn chưa đủ?

Một văn bản đạt `SlopScore ≤ 15` và `PASS 5/5` chỉ chứng minh bài viết **không còn mùi máy**. Để người đọc dừng lại, cảm thấy *"đúng giọng người này ngoài đời"* và sẵn sàng chia sẻ, văn bản cần thêm 2 lớp gốc:

1. **Living Identity (Bản sắc sống của chính người viết):** vai xưng hô, kẻ thù chung trong ngành, kho trải nghiệm/vết sẹo thật (**Story & Proof Bank**), danh sách từ cấm tuyệt đối (`never_say`), và **Protect-List Seam** (các cụm cửa miệng đặc trưng được miễn phạt trong linter để không bị san phẳng thành giọng chung chung).
2. **Sắc thái vùng miền kỷ luật (`north` · `central` · `south` · `neutral`):** nhất quán tiểu từ tình thái, từ nối và nhịp nói — **cấm trộn vùng miền vô duyên** (`DIALECT_MIX_CLASH`) và **cấm giả giọng lố** (`DIALECT_CARICATURE_OVERLOAD`).

---

## 2. Quy chuẩn 4 Hồ Sơ Ngôn Ngữ Việt Nam (`rules/dialects_vn.json`)

| Mã `--dialect` | Vùng | Xưng hô tự nhiên | Tiểu từ chuẩn | Nguyên tắc giữ chất không lố |
|---|---|---|---|---|
| `north` | Miền Bắc (Hà Nội · Đồng bằng Bắc Bộ) | `tôi/bạn`, `mình/anh em`, `em/anh chị`, `bọn mình`, `các bác` | `nhé`, `đấy`, `nhỉ`, `chứ`, `à`, `ạ`, `thôi`, `hẳn`, `cơ` | Nhịp sắc, gọn, thiên lý lẽ & hài khô nhẹ; không rải `nha`, `hông`, `nghen`, `thiệt ra`. |
| `central` | Miền Trung (Huế · Đà Nẵng · Bắc/Nam Trung Bộ tiết chế) | `mình/bạn`, `em/anh chị`, `mình/mọi người`, `tui/bà con` *(chỉ khi rất thân mật)* | `nghe`, `nhen`, `hỉ`, `chớ`, `thiệt tình`, `rứa` | **Giữ ~90% từ vựng phổ thông toàn quốc** để cả 3 miền đọc hiểu ngay; chỉ điểm 1–2 tiểu từ bản sắc đúng chỗ, cấm nhồi *"mô tê răng rứa"* dày đặc. |
| `south` | Miền Nam (Sài Gòn · Đông Nam Bộ · Miền Tây) | `mình/mọi người`, `mình/anh em`, `em/anh chị`, `tụi mình/mấy bạn` | `nha`, `nè`, `hen`, `hén`, `nghen`, `hông`, `luôn á`, `dạ` *(đầu câu)* | Mở bài nhanh, gần gũi, thẳng thắn; chặn AI tự rơi về thói quen miền Bắc mặc định (`đấy nhé`, `nhỉ`, `chả`, `bọn mình`). |
| `neutral` | Phổ thông Toàn quốc | `mình/bạn`, `tôi/anh chị`, `chúng tôi/quý khách` | `nhé` hoặc không tiểu từ | Dùng cho B2B, báo cáo, salepage toàn quốc; sạch từ vùng miền hẹp nhưng vẫn giữ giọng người thật. |

---

## 3. Phỏng Vấn Ngược Thích Ứng & Vòng Tự Học `Edit-Diff`

### A. Quy tắc UX phỏng vấn ngược (`unslop persona interview`)
- **KHÔNG** xả 15 câu hỏi một lúc làm người dùng bỏ cuộc. Luôn hỏi đúng **3–4 câu/lượt**, tự động bỏ qua các trường đã có sẵn.
- **Chế độ Nhanh (`--mode quick` · 2 lượt · 6 câu · 3 phút):** khóa ngay vai/vùng miền, độc giả + kẻ thù chung, 3 từ cửa miệng (`protect_list`) + 3 từ cấm (`never_say`), 1 vết sẹo/số liệu thật, nhịp ngắn-dài + emoji, và mục tiêu 30 ngày.
- **Chế độ Sâu (`--mode deep` · 4 lượt · 15 câu · 10 phút):** mở rộng thêm cột mốc sự nghiệp, quan điểm ngược số đông, **Confidence Zone Map** (`high_conviction` vs `cautious_hedged`), gu hình ảnh, lằn ranh đỏ cá nhân và nạp bài mẫu cũ.

### B. Vòng tự học từ bản người dùng tự sửa (`unslop persona calibrate`)
Mỗi khi người dùng chỉnh sửa lại bản nháp do AI viết:
```bash
unslop persona calibrate ai_draft.md user_edited.md --persona teddy-owner --save
```
- Cụm AI hay viết bị người dùng xóa → tự nạp vào `never_say`.
- Cụm khẩu ngữ / tiểu từ người dùng tự thêm vào → tự nạp vào `signature_phrases` & `protect_list`.
- Nhịp câu (`avg_sentence_words`), độ dài đoạn (`max_para_words`) và ngân sách emoji được cập nhật mượt theo EMA (`70% cũ + 30% mới`).

### C. Kiểm tra độ khớp bản sắc (`unslop persona check`)
Trước khi xuất bản bài gắn `--persona <slug>`, kiểm tra 5 trục:
1. `0` từ dính danh sách `never_say`.
2. `0` lỗi trộn vùng miền `DIALECT_MIX_CLASH` so với `dialect` của persona.
3. Đúng vai xưng hô đã khóa (`pronouns`).
4. Tôn trọng `protect_list` (không bị linter san phẳng).
5. Bám được dữ kiện thật / Story & Proof Bank (không nói chung chung như người ngoài cuộc).
