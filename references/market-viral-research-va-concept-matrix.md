# Market Viral Research, Concept Matrix (Ngắn · Nền Màu FB · Ảnh Visualize · Chuyên Sâu Gần Gũi) & Newsjacking (`v6.1.0`)

## 1. Nguyên tắc cốt lõi: Nghiên cứu sóng thị trường trước — Chọn đúng độ dài & concept sau

Sai lầm phổ biến nhất của AI khi viết bài marketing là **đóng khung mọi đề tài thành một bài 500 chữ 5 đoạn**. Thực tế mạng xã hội Việt Nam vận hành khác hẳn:
- Có chủ đề chỉ cần **1 câu 12 chữ trên nền màu có sẵn của Facebook** (`AR-12` / `TPL-23`) là nổ hàng trăm bình luận và chia sẻ vì đánh trúng nỗi ấm ức ngầm trong 1,5 giây.
- Có chủ đề cần **1 tấm ảnh Visualize / Infographic / So sánh 2 cột sắc nét + caption ngắn 60–110 từ** (`TPL-20`) để người đọc lưu về gửi đồng nghiệp.
- Chỉ khi có bài toán P&L, hậu trường sâu hoặc case vận hành nhiều tầng số liệu mới cần bài dài `350–900` từ (`AR-04`, `AR-11`, `TPL-13`).

**Thứ tự làm nội dung chuẩn `v6.1.0`:**
1. **Quét sóng thị trường thật (Live Market Research):** dùng công cụ tìm kiếm (`web_search` / `Tavily` / `Exa` / `x_search`) soi xem 24h–7 ngày qua ngành đang bùng nổ chuyện gì, phe nào đang tranh cãi, đám đông đang lặp câu sáo nào.
2. **Bẻ góc (Angle-Jacking / Newsjacking):** gọi `unslop_research_brief` (hoặc `unslop research`) nạp các tín hiệu thật vừa quét để tìm **Angle Gap** — góc nhìn sâu hơn, sắc hơn hoặc đời thường hơn mặt bằng chung.
3. **Chọn đúng Concept trong 11 Concept toàn phổ độ dài:**
   - **Siêu ngắn (`5–28` từ · `micro_social`):** `fb_bg_oneliner` (nền màu có sẵn của Facebook), `threads_micro_chain`.
   - **Ngắn kèm Ảnh (`35–150` từ · `social` / `visual_text`):** `visualize_image_caption` (1 ảnh đắt + caption bổ trợ), `carousel_visual_story` (5–7 slide), `zalo_ads_conversion`.
   - **Trung bình (`120–380` từ · `social`):** `newsjack_viral_take`, `story_scar_medium`, `group_seeding_gift`, `AR-13` / `TPL-24` Tâm tình gần gũi.
   - **Sâu (`280–900+` từ · `social` / `script`):** `deep_editorial_essay` (`AR-14`/`TPL-25` — Tư duy chuyên sâu gần gũi, đoạn đầy `35–58` từ xen câu chuyển trục + 1 Ẩn dụ + 1 Khái niệm đặt tên), `ecom_pnl_deep_dive`, `reels_tiktok_video`, `TPL-21` YouTube Long Script, `TPL-22` SEO/AEO/GEO.
4. **Qua cổng sạch + xuất gói đa định dạng & Visualize Image (`ContentBundle v1`):** gọi `unslop_gate` đạt **PASS 5/5** rồi gọi `unslop_export_bundle` để xuất ngay `visualize_image_brief` (prompt chuẩn Art Director + `headline_on_image` đã qua `visual_text` gate + `caption_companion`), `fb_background_card`, `visual_slides[]` và `video_beats[]`.

---

## 2. Quy chuẩn Ảnh Visualize Đẹp & Caption Post Viral

1. **Ảnh làm nhiệm vụ chặn ngón tay lướt (Thumb-stop) trong 2 giây:**
   - Ưu tiên **1 trong 6 dạng ảnh có tỷ lệ Save/Share cao nhất**: (a) Biểu đồ số liệu 1 điểm nhấn (`data_chart_card`), (b) Sơ đồ so sánh 2 cột Trái/Phải (`comparison_two_column`), (c) Sơ đồ quy trình 3–4 nấc (`framework_diagram`), (d) Ảnh đời thật/biên tập ánh sáng tự nhiên (`editorial_photo_metaphor`), (e) Minh họa màu nước/gouache biên tập 4:5 trên giấy mỹ thuật gân nhám (`editorial_watercolor` — hợp bài `AR-14`), (f) Thẻ quote nền màu tối giản (`quote_poster`).
   - Giữ tối thiểu **65% khoảng trắng**, tối đa **1 màu nhấn**, **cấm nền gradient tím AI & cấm da bóng nhựa AI**.
   - **An toàn dấu tiếng Việt:** Khi tạo ảnh bằng `image_gen`, ưu tiên tạo phần hình minh họa sạch có vùng trống an toàn (hoặc giữ tối đa ≤ 6 từ cực rõ), hoặc render SVG/HTML card sắc nét cho infographic cần chữ Việt dài — luôn tự kiểm 0 mất dấu trước khi gửi.
2. **Caption đi kèm ảnh bổ trợ chiều sâu — KHÔNG lặp lại nguyên văn chữ trên ảnh:**
   - 2 dòng đầu trước nút *Xem thêm* khóa thẳng bối cảnh hoặc cú lật ngược.
   - Độ dài tối ưu `35–120` từ, chia đoạn ≤ 45 từ, 0 mở bài rào đón.
   - Với **Status nền màu Facebook (`TPL-23`)**: KHÔNG kèm ảnh, KHÔNG kèm link, viết đúng 1–2 câu `5–28` từ cực sắc để chữ nổi thẳng trên nền màu sẵn của Facebook.
