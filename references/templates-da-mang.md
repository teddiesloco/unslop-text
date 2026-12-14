# Kho 27 Template Thực Chiến Đa Mảng (`TPL-01`..`TPL-27`)

Chống AI slop không chỉ là xóa từ cấm — điều quan trọng hơn là **từ cùng 1 chủ đề, viết ra được các bài thực chiến sắc bén theo đúng kênh, đúng mảng và đúng tâm lý người đọc Việt Nam**.

Tra cứu & sinh dàn ý đa góc tức thì bằng CLI hoặc MCP:

```bash
# Liệt kê toàn bộ 27 template theo 10 mảng
unslop template list
unslop template list --domain sales-offer-conversion

# Xem chi tiết khung nhịp của 1 template
unslop template show TPL-26

# Từ 1 chủ đề → sinh trọn bộ khung viết đa góc (FB nền màu + Bài sâu + Email 1-1 + Website 5s + Reels)
unslop template compose --topic "Đội vận hành 5 người cắt 3 giờ trực tin nhắn mỗi tối" \
  --templates TPL-23,TPL-25,TPL-26,TPL-27,TPL-11 \
  --facts "3 giờ mỗi tối trực Zalo, 4 bước chép tay, sau 11 ngày phản hồi giảm từ 45 phút xuống 2 phút"
```

## Bản đồ 10 Mảng × 27 Template

| Mã | Tên Template | Mảng (`--domain`) | `--genre` | Khuôn | Giọng | Độ dài khuyến nghị |
|---|---|---|---|---|---|---|
| `TPL-01` | Phản biện kỹ thuật & Bóc lỗi thật | `tech-ai-builder` | `social` | `AR-01` | `DS-10` | 150–380 từ |
| `TPL-02` | Sổ tay nén thông số & Benchmark (Share-to-Save) | `tech-ai-builder` | `social` | `AR-02` | `KT-05` | 60–260 từ |
| `TPL-03` | Tư duy nhịp đôi tối giản 0 emoji | `personal-brand-story` | `social` | `AR-03` | `DS-11` | 85–190 từ |
| `TPL-04` | Tự sự hậu trường 6 nhịp (Thẩm quyền tĩnh lặng) | `personal-brand-story` | `social` | `AR-04` | `DS-11` | 420–1.400 từ |
| `TPL-05` | Tái đóng khung kỷ luật 1–3–1 | `business-sme-ops` | `social` | `AR-05` | `DN-04` | 70–260 từ |
| `TPL-06` | Chẩn đoán thực chiến & Tiếng lòng Chủ DN | `business-sme-ops` | `social` | `AR-06` | `DN-01` | 120–360 từ |
| `TPL-07` | Lạ hóa thói quen đời thường | `personal-brand-story` | `social` | `AR-07` | `DS-02` | 130–360 từ |
| `TPL-08` | Bản đồ ý tưởng APAG & Phễu Cộng đồng → Sản phẩm | `business-sme-ops` | `social` | `AR-08` | `CN-08` | 120–380 từ |
| `TPL-09` | Salepage & Landing Page 8 Khối | `sales-offer-conversion` | `sales` | `AR-06` | `CN-11` | 300–1.200 từ |
| `TPL-10` | Chuỗi Email / Tin nhắn Zalo 70/30 | `sales-offer-conversion` | `sales` | `AR-05` | `CN-12` | 80–240 từ |
| `TPL-11` | Kịch bản Reels / Shorts / TikTok 45s | `video-reels-script` | `script` | `AR-09` | `DS-11` | 95–165 từ (~45s) |
| `TPL-12` | Bộ 4–5 Thẻ Carousel / Static Card | `visual-carousel-card` | `visual_text` | `AR-10` | `CN-08` | 45–150 từ |
| `TPL-13` | Phân tích Biên Lãi P&L, Chính Sách Sàn & Vận Hành TMĐT | `ecom-ops-commerce` | `social` | `AR-11` | `DN-01` | 180–520 từ |
| `TPL-14` | Case Vận Hành Thực Tế → Soft-CTA Hài Khô Không Mùi Bán Hàng | `ecom-ops-commerce` | `social` | `AR-11` | `DN-04` | 140–340 từ |
| `TPL-15` | Threads VN / X Micro-Take & Chuỗi Reply Mở Góc Nhìn | `threads-short-social` | `micro_social` | `AR-08` | `DS-10` | 15–65 từ |
| `TPL-16` | TikTok / Reels Caption Bổ Trợ + Pinned Comment Seed | `threads-short-social` | `social` | `AR-09` | `DS-09` | 25–85 từ |
| `TPL-17` | Facebook Group Seeding & Lead Magnet Kéo Bình Luận Tự Nhiên | `threads-short-social` | `social` | `AR-05` | `DN-04` | 130–320 từ |
| `TPL-18` | Performance Ads Copy 3 Góc Tâm Lý (Meta / TikTok Ads VN) | `performance-ads-zalo` | `sales` | `AR-05` | `DN-06` | 60–180 từ |
| `TPL-19` | Zalo OA Broadcast & Kịch Bản Nhắn Tin 1-1 / Chăm Khách | `performance-ads-zalo` | `sales` | `AR-02` | `DN-03` | 35–95 từ |
| `TPL-20` | Copy 2 Lớp Nghĩa — Poster, Visualize Image & Caption Post Viral | `visual-carousel-card` | `visual_text` | `AR-10` | `CN-08` | 12–110 từ |
| `TPL-21` | Kịch Bản Video Dài / YouTube / Podcast / Webinar (3–12 phút) | `video-reels-script` | `script` | `AR-09` | `DS-11` | 450–1.600 từ |
| `TPL-22` | Bài Trụ Cột SEO / AEO / GEO (Answer-First) | `seo-aeo-longform` | `general` | `AR-08` | `KT-05` | 600–1.800 từ |
| `TPL-23` | Status Nền Màu Facebook Siêu Ngắn Viral (5–28 từ) | `threads-short-social` | `micro_social` | `AR-12` | `DS-10` | 5–28 từ |
| `TPL-24` | Tâm Tình Gần Gũi & Triết Lý Ứng Dụng Không Mùi Dạy Đời | `personal-brand-story` | `social` | `AR-13` | `DS-11` | 85–340 từ |
| `TPL-25` | Bài Tư Duy Chuyên Sâu Gần Gũi (Hybrid Deep Editorial) | `personal-brand-story` | `social` | `AR-14` | `DS-11` | 280–650 từ |
| `TPL-26` | Email 1-1 & Zalo OA Phá Điểm Mù Vận Hành (4 Nhịp Không Ép Mua) | `sales-offer-conversion` | `sales` | `AR-05` | `DN-04` | 110–380 từ |
| `TPL-27` | Website / Landing 5 Giây Đầu & Gỡ 4 Tầng Phản Đối (Khung 4 KHÔNG) | `sales-offer-conversion` | `sales` | `AR-06` | `CN-11` | 220–750 từ |

Xem bộ mẫu thực chiến hoàn chỉnh từ **cùng 1 chủ đề → 5 phiên bản khác nhau (đều đạt 5/5 cổng xuất bản & SlopScore ≤ 10)** tại `references/vi-du-1-chu-de-5-goc.md` và cẩm nang tâm lý + bản địa hóa quốc tế tại `references/tam-ly-va-ban-dia-hoa-quoc-te.md`.
