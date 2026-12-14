# Bộ lọc slop — 7 chiều đo, quy tắc 2026 và biên tập 2 lượt

Bộ lọc định lượng chạy song song với quy trình ở `SKILL.md`. Toàn bộ luật regex và ngưỡng được khai báo tập trung tại `rules/rules.json` và thực thi offline không tốn token qua `scripts/unslop_cli.py` (hoặc `scripts/unslop_lint.py` và máy chủ MCP `scripts/unslop_mcp.py`).

## 1. Vì sao phải lọc — và tránh bẫy "văn trơ"

Người đọc nhận ra văn máy rất nhanh, nhưng **chỉ xóa từ cấm mà không trả lại giọng người** sẽ sinh ra "văn trơ vô hồn" — sạch bảng từ nhưng phẳng lì và nhàm chán. Bộ lọc trong `unslop-text` chạy theo nguyên tắc **biên tập hai lượt (Two-Pass Discipline)**:

1. **Lượt 1 (Cắt rác & gỡ khuôn):** Dọn dấu vết kỹ thuật H1–H7, cắt cụm dọn họng/phóng đại, phá 4 tật cú pháp máy móc, gỡ định dạng công nghiệp.
2. **Lượt 2 (Trả giọng & kiểm nhịp):** Giữ nguyên dữ kiện/con số thật, kéo về quan sát vi mô, khôi phục nhịp thở câu dài xen câu ngắn (burstiness CV), giữ thái độ và hồ sơ giọng riêng (`--voice`).

**Cảnh báo quan trọng (2026):** Cấm thay từ quen thuộc bằng từ đồng nghĩa lạ tai để "né máy dò" — đó là dấu hiệu mới rất dễ lộ của công cụ viết lại tự động.

## 2. Bảy chiều đo định lượng (0–100 SlopScore)

Thay vì phán đen trắng "bài này do AI viết", engine trả về **SlopScore 0–100** (càng thấp càng tự nhiên; `HumanityScore = 100 - SlopScore`) kèm **vị trí bằng chứng từng dòng (`line:col`)** trên 7 chiều:

| Chiều | Đo cái gì | Ví dụ phổ biến |
|---|---|---|
| 1. `artifacts` | Dấu vết kỹ thuật H1–H7 & Vùng Đỏ | `[Tên của bạn]`, `【4†source】`, `<think>`, "Chắc chắn rồi! Dưới đây là...", lẫn chữ ngoài Latin/Việt, địa danh cấp huyện / căn cứ 36-HD lỗi thời |
| 2. `lexical` | Mở bài thời đại hóa, dọn họng, phóng đại, dịch thô, CTA sáo, từ slop tiếng Anh | "trong kỷ nguyên số", "chìa khóa vàng", "trải nghiệm liền mạch", "mở khóa tiềm năng", "hãy bắt đầu hành trình ngay hôm nay", *delve, tapestry, pivotal, seamless* |
| 3. `syntax` | Phủ định song song, bộ ba cân xứng, né "là/có", false agency, câu đồng tình rỗng A9, dash connector, rào đón kiểu 2026 | "không chỉ… mà còn", "không phải X, mà là Y", "nhanh chóng, chính xác và hiệu quả", "Đúng vậy.", "Sáng dậy - chạy bộ - làm việc", "nên được xem như X thay vì Y" |
| 4. `cadence` | Biến thiên độ dài câu (CV & SD), bro-poetry/micro-staccato (≥ 3 câu ≤ 8 từ), anaphora (≥ 3 câu lặp từ đầu), đoạn đều gạch, đoạn mobile > 45 từ | Toàn bài câu nào cũng 18–20 từ; hoặc 4 câu cụt liên tiếp không có liên từ; hoặc 5 đoạn dài y hệt nhau |
| 5. `redundancy` | Lặp 3-gram/5-gram dày, độ phong phú từ vựng (Root-TTR), tỉ lệ nén `zlib` bất thường | Cùng một cụm từ khóa hoặc cấu trúc ý lặp đi lặp lại khắp bài |
| 6. `formatting` | Bôi đậm giữa câu, gạch đầu dòng nhãn đậm dày, tiêu đề Viết Hoa Từng Chữ, lạm dụng `—` và dấu hai chấm `:`, emoji đầu dòng, poster slop `/ ... /` | `- **Hiệu quả:** ...`, 🚀✨💡 đầu mọi dòng, nhiều dấu `—` trong một đoạn |
| 7. `human_counterweight` | Điểm trừ thưởng cho tín hiệu người thật (tối đa `-18`) | Số liệu kèm đơn vị/mốc giờ cụ thể, trích dẫn thật, tiểu từ tình thái tiếng Việt tự nhiên (*nhỉ, đấy, nhé, chứ, nha, ạ*) trong văn phi hành chính, từ láy tiếng Việt |

## 3. Hồ sơ theo thể loại (7 Genre Profiles — Chống phạt nhầm)

Không thể dùng cùng một thước đo cho bài Facebook và công văn UBND tỉnh. Linter hỗ trợ 7 hồ sơ (`--genre`):

- `general`: mặc định cân bằng cho bài viết, email, ghi chú.
- `administrative`: hành chính nhà nước & văn bản tổ chức (Nghị định 30/2020/NĐ-CP, Hướng dẫn 05-HD/VPTW) — **miễn phạt** công thức chuẩn (*chủ trì, phối hợp*, *bảo đảm*, *theo dõi, đôn đốc, tổng hợp*, `./.`) và tự bật soát H7 (cấp huyện sau 01/7/2025, 36-HD sau 27/5/2026).
- `technical`: kỹ thuật, phiếu thao tác, tài liệu phần mềm — **miễn phạt** chuỗi câu mệnh lệnh ngắn trong phiếu thao tác; bật kiểm Vùng Đỏ 3 (lộ khóa API).
- `social`: mạng xã hội (Facebook, X, Threads, Zalo) — bật chặt đoạn mobile ≤ 45 từ, mở bài 3 giây, trần emoji, chống câu kết xin bình luận.
- `sales`: trang bán hàng, copywriting, email chào hàng, kịch bản video — bật chặt hook 3 giây, CTA sáo, chữ trên ảnh, Vùng Đỏ 1 & 3.
- `academic`: giáo dục, sư phạm, nghiên cứu.
- `english`: văn bản tiếng Anh (EN-01).

## 4. Tầng 2 — Bốn tật cú pháp lõi + Slop Thế hệ 2

### Bốn tật cú pháp phải phá
1. **Luật số 3 (Rule of Three):** "Nhanh chóng, chính xác và hiệu quả" (kể cả biến thể 2026 gắn thêm một mệnh đề đuôi). Sửa: chọn 1 kết quả có số đo, hoặc 2 ý đối nghịch, hoặc danh sách bất đối xứng.
2. **Phủ định song song:** "Không chỉ X mà còn Y", "Không phải X, mà là Y". Sửa: nói thẳng Y; chỉ giữ phủ định khi bác bỏ một hiểu lầm thật của người đọc.
3. **Né từ "là/có" (Copula Avoidance):** "đóng vai trò như một giải pháp", "sở hữu ưu điểm". Sửa: "là", "có".
4. **Gán ý chí cho vật vô tri (False Agency):** "Bài viết này khám phá…", "Hệ thống nỗ lực mang lại…". Sửa: nêu chủ thể người thật ("Tôi thử…", "Nhóm vận hành đo…").

### Sáu cờ Slop Thế hệ 2 (khi bài qua bảng từ cấm nhưng vẫn lộ mùi máy)
1. **Đoạn đều gạch (`para_std` thấp):** 4–6 đoạn liên tiếp dài gần bằng nhau (ví dụ đoạn nào cũng 32–36 từ).
2. **Bro-poetry / khẩu hiệu mini rời rạc:** 3–5 câu ngắn ≤ 8 từ xếp nối nhau không có quan hệ nhân quả hay tương phản.
3. **Lạm dụng dấu hai chấm `:` thay cho `—`:** nhiều dòng cấu trúc `Nhãn: giải thích ngắn` thay vì văn xuôi có mạch.
4. **Bịa chi tiết giả cụ thể:** chèn con số tròn trịa nghe có vẻ thật nhưng không có nguồn hay bối cảnh.
5. **Trang trí bằng tiếng lóng gượng:** rải vài từ khẩu ngữ lạc tông giữa đoạn văn dịch máy cứng nhắc.
6. **Chữ trên ảnh trùng lặp nguyên văn caption** hoặc dùng khung gạch chéo `/ ... /`, khẩu hiệu đạo lý "Đừng X mà Y".

## 5. Hồ sơ giọng cá nhân (Style Fingerprint) và `.unsloprc.json`

Khi có 2–5 bài viết thật của chính tác giả, trích xuất hồ sơ giọng định lượng trước khi chạy linter:

```bash
python3 scripts/unslop_cli.py voice extract mau1.md mau2.md --name my-voice --out voice.json
python3 scripts/unslop_cli.py lint draft.md --voice voice.json
```

Hồ sơ giọng tự lưu độ dài câu trung bình, CV nhịp câu, thói quen dùng dấu `—` hay dấu `!`, đại từ ưu tiên và `allowlist` riêng để linter không xóa nhầm cá tính của người viết.

## 6. Lệnh tự kiểm nhanh

```bash
python3 scripts/unslop_cli.py lint draft.md --genre social --prompt
python3 scripts/unslop_cli.py gate landing.html --genre sales
python3 scripts/unslop_cli.py clean raw.txt --out clean.txt
```
