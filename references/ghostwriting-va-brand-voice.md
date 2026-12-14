# Ghostwriting & Xây Dựng Hồ Sơ Giọng Thương Hiệu (Voice Bible)

Áp dụng khi viết thay cho lãnh đạo, chuyên gia, chủ doanh nghiệp hoặc dựng bộ nhận diện câu chữ cho một thương hiệu cá nhân / đội ngũ — bảo đảm **giữ đúng chất người thật, khóa cứng dữ kiện thật, không trộn giọng AI chung chung**.

---

## 1. Hai đường dựng Hồ Sơ Giọng (Voice Bible)

### Đường 1 — Trích xuất định lượng từ bài mẫu sẵn (Ưu tiên khi có ≥ 3 bài cũ)
1. Gom 3–100 bài viết, email, tin nhắn hoặc bản ghi giọng nói do chính tác giả tạo ra.
2. Chạy trích xuất định lượng ẩn danh:
   ```bash
   # Tập nhỏ (1–15 mẫu)
   unslop voice-extract ./mau-bai-cu/ --name brand-voice --out ./voice-profile.json

   # Tập lớn (20–100+ bài kèm tương tác)
   unslop learn ./corpus.jsonl --name brand-style --out-voice ./voice-profile.json --out-archetype ./brand-archetype.json
   ```
3. Kiểm tra 5 chỉ số xương sống trong `voice-profile.json`: độ dài câu trung bình, độ lệch nhịp câu (`CV`), tiểu từ quen dùng, mật độ emoji/dấu gạch dài, và mẫu mở/kết bài.

### Đường 2 — Phỏng vấn 13 chiều phong cách (Khi tác giả chưa có bài cũ)
Hỏi gọn tối đa 3–5 câu mỗi lượt (không dội 13 câu cùng lúc) để khóa 13 trục của Voice Bible:
1. **Vai & Quan hệ với người đọc:** anh/chị đi trước, đồng nghiệp ngang hàng, thợ làm nghề, hay cố vấn?
2. **Xưng hô cố định:** tôi/bạn, mình/anh em, em/anh chị, hay xưng tên?
3. **Độ dài câu & nhịp thở:** thích câu ngắn dứt khoát hay văn kể giàu chi tiết xen câu chốt ngắn?
4. **Mức độ thân mật / trang trọng:** thang 1 (trò chuyện quán cà phê) → 5 (công văn/báo cáo hội đồng).
5. **Thái độ lập trường:** điềm đạm lắng sâu, phản biện sắc trực diện, hay thực dụng hướng dẫn từng bước?
6. **Bằng chứng ưa dùng:** số liệu đo thật, câu chuyện hậu trường vấp ngã, hay ảnh chụp màn hình quy trình?
7. **Khẩu khí & tiểu từ đặc trưng:** từ hay dùng ngoài đời (ví dụ: *thật ra, nói thẳng, chốt lại, khổ nỗi*).
8. **Danh sách từ CẤM tuyệt đối:** những từ tác giả ghét cay ghét đắng hoặc không bao giờ nói ngoài đời.
9. **Khuôn mở bài ưa thích:** vào thẳng sự kiện, đặt nghịch lý, hay 1 câu quan sát vi mô?
10. **Cách kết bài:** bỏ lửng gợi nghĩ, 1 bước hành động gọn, hay câu nhắn ấm áp?
11. **Thói quen dấu câu & trình bày:** có dùng em-dash không, có dùng emoji không (0 hay tối đa 1–2), thích đoạn 1–2 câu hay văn xuôi liền?
12. **Ranh giới chủ đề & nhạy cảm:** những điều tuyệt đối không đụng, không hứa hẹn, không bêu tên.
13. **Mục tiêu dài hạn của kênh:** kéo uy tín chuyên môn, nuôi cộng đồng, hay chuyển đổi đơn trực tiếp?

---

## 2. Sổ Dữ Kiện Khóa Cứng (Fact Ledger) — Chống Bịa Trải Nghiệm

Trước khi viết bất kỳ bài ghostwrite nào, tách dữ liệu đầu vào thành 3 ngăn rõ ràng:
- **Ngăn 1 — Sự kiện đã xác minh (`VERIFIED`):** con số, mốc thời gian, sai lầm thật, trích dẫn nguyên văn từ cuộc phỏng vấn/ghi âm của tác giả → **được dùng thẳng**.
- **Ngăn 2 — Góc nhìn & Nhận định của tác giả (`OPINION`):** lập trường tác giả đã duyệt → **giữ đúng sắc thái, không làm nhạt thành trung tính**.
- **Ngăn 3 — Phần còn thiếu (`MISSING`):** tuyệt đối **không tự bịa trải nghiệm, không tự chế khách hàng mẫu, không tự ghép con số** → đặt nhãn `[cần tác giả bổ sung: ...]` rồi chốt sau.

---

## 3. Sáu chế độ tác chiến Ghostwriting 1-Cửa

1. **`interview` (Đào nguyên liệu):** hỏi từng bước lấy 1 câu chuyện thật, 1 con số thật, 1 sai lầm thật và 1 bài học rút ra từ 5–10 phút trao đổi/ghi âm.
2. **`outline` (Khóa dàn ý & góc viết):** dùng `unslop template compose --topic "..." --facts "..."` tách 1 chất liệu thô thành 3–5 góc triển khai khác nhau.
3. **`ghostwrite` (Chấp bút 2 lượt):** Lượt 1 viết bám Fact Ledger + Voice Bible; Lượt 2 soi và cắt sạch AI slop theo 7 chiều.
4. **`review` (Soát bài trước xuất bản):** chạy `unslop lint --voice voice-profile.json` + `unslop gate` (yêu cầu PASS 5/5, 0 lỗi cứng) + `unslop compare` (`FACT_DRIFT = 0`).
5. **`repurpose` (Nhân bản đa kênh từ 1 text gốc sạch):** từ 1 bài gốc đã PASS 5/5 → chuyển thể sang bài ngắn, kịch bản video (`--genre script`), thẻ chữ trên ảnh (`--genre visual_text`) và email (`--genre sales`).
6. **`voice-calibration` (Hiệu chỉnh định kỳ):** mỗi khi tác giả tự sửa bản nháp, đối chiếu diff những chỗ tác giả gạch/đổi để cập nhật lại Voice Bible thay vì lặp lỗi ở bài sau.
