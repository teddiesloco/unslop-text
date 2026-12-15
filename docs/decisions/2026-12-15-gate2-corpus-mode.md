# Quyết định: Cổng 2 ở chế độ corpus không trượt vì "≥ 5 cảnh báo" (2026-12-15)

- **Trạng thái:** đã áp dụng từ v6.3.0, có thể hoàn tác.
- **Phạm vi:** chỉ khi `run_publish_gate(..., corpus_label=...)` có nhãn corpus, gồm cả `unslop gate --corpus LABEL`. Khi không truyền corpus, Cổng 2 giữ nguyên như trước.

## Bối cảnh

Đo `run_publish_gate(genre="social", include_custom_tells=False)` trên 1.275 bài người thật (3 nguồn riêng: 2 trang Facebook, 1 blog dài) và 759 bài AI (bài của trợ lý AI và bài benchmark do model sinh), với luật hiện hành:

| Chỉ số | Người thật | AI |
|---|---:|---:|
| Trượt Cổng 2 | 46,5% | 28,6% |
| Trượt vì ≥ 5 cảnh báo | 45,1% | 18,6% |
| SlopScore > 25 | 11,2% | 9,1% |
| Có lỗi cứng | 7,0% | 11,1% |

Tiêu chí "≥ 5 cảnh báo" làm trượt bài người thật nhiều gấp 2,4 lần bài AI. Các luật cảnh báo bắn nhiều nhất trên bài người thật là `CAD_MOBILE_LONG_PARA` (60,0% người / 57,8% AI), `CAD_BRO_POETRY` (34,7% / 18,6%), `CAD_ANAPHORA_OVERLOAD` (28,9% / 12,4%), `RED_TRIGRAM_REPEAT` (25,5% / 11,1%) và `SYN_NOT_X_BUT_Y_VI` (10,1% / 3,3%). Đây là dấu hiệu văn phong mà người thật vẫn dùng. Ở chế độ corpus, Cổng 6 đã đo văn phong trực tiếp so với kho bài thật của chính tác giả, nên tiêu chí đếm cảnh báo vừa thừa vừa gây trượt oan.

## Quyết định

Ở chế độ corpus, Cổng 2 chỉ trượt khi còn **lỗi cứng** (`severity = error`) hoặc **SlopScore vượt trần** của thể loại (25 với social/micro_social/sales/script/visual_text). Các cảnh báo vẫn nằm đủ trong `report.findings`. Detail của Cổng 2 ghi rõ: "Chế độ corpus: N cảnh báo chỉ để tham khảo, không làm trượt (văn phong do Cổng 6 đo)."

## Cách hoàn tác

Trong `scripts/unslop_core.py`, hàm `run_publish_gate`, mục "Cổng 2", đổi

```python
too_many_warns = many_warns and not corpus_label
```

thành

```python
too_many_warns = many_warns
```

rồi xóa test `test_gate2_warning_count_only_fails_outside_corpus_mode` trong `tests/test_corpus.py`, chạy lại `python3 scripts/build_full.py`.
