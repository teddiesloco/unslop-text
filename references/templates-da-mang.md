# Kho 12 Template Thực Chiến Đa Mảng (`TPL-01`..`TPL-12`)

Chống AI slop không chỉ là xóa từ cấm — điều quan trọng hơn là **từ cùng 1 chủ đề, viết ra được các bài thực chiến sắc bén theo đúng kênh, đúng mảng và đúng tâm lý người đọc**.

Tra cứu & sinh dàn ý đa góc tức thì bằng CLI hoặc MCP:

```bash
# Liệt kê toàn bộ 12 template theo 6 mảng
unslop template list
unslop template list --domain business-sme-ops

# Xem chi tiết khung nhịp của 1 template
unslop template show TPL-06

# Từ 1 chủ đề → sinh trọn bộ khung viết đa góc (FB + Tư duy + Reels + Carousel + Sales)
unslop template compose --topic "Đối chiếu sổ quỹ xưởng từ 4 tiếng xuống 18 phút" \
  --templates TPL-01,TPL-03,TPL-06,TPL-11,TPL-12 \
  --facts "xưởng 12 người, 3 ngân hàng, bỏ 3 cột trùng trong Excel, chốt lúc 17h30"
```

## Bản đồ 6 Mảng × 12 Template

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

Xem bộ mẫu thực chiến hoàn chỉnh từ **cùng 1 chủ đề → 5 phiên bản khác nhau (đều đạt 5/5 cổng xuất bản & SlopScore ≤ 10)** tại `references/vi-du-1-chu-de-5-goc.md`.
