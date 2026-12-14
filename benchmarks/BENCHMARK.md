# Benchmark Đo Lường Thực Tế — `unslop-text v5.5.0`

> Tự động sinh trực tiếp bởi `python3 scripts/unslop_bench.py` (không hardcode số liệu).  
> **Môi trường đo:** Python `3.12.3` · `Linux aarch64` · **0 external dependencies** · `AgentSea` (MIT)

## 1. Độ chính xác & Chống phạt nhầm trên 44 ca × 9 thể loại

| Phương pháp | TP | TN | FP | FN | Precision | Recall | **F1 Score** | **False Positive Rate** | Tách biệt (Slop vs Sạch) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| unslop-text v5.5.0 (7-Dim + 9-Genre) | 30 | 14 | 0 | 0 | 100.0% | 100.0% | **100.0%** | **0.0%** | +34.1 (35.6 vs 1.4) |
| 7-Dim Single-Genre (general) | 19 | 14 | 0 | 11 | 100.0% | 63.3% | **77.5%** | **0.0%** | +25.0 (25.4 vs 0.4) |
| Keyword-Only Baseline | 11 | 13 | 1 | 19 | 91.7% | 36.7% | **52.4%** | **7.1%** | +17.8 (20.4 vs 2.6) |

## 2. Hiệu năng & Tối ưu tốc độ (Compiled Rule Plan + C-Prefilter)

Đo thật trên **1,100 lượt phân tích hỗn hợp** bằng `time.perf_counter()` và `tracemalloc`:

| Chế độ chạy | Thông lượng (`docs/s`) | Độ trễ (`ms/tệp`) | Ghi chú |
|---|---:|---:|---|
| **`unslop-text v5.5.0` (Full 7-Dim + C-Prefilter)** | **1,093.6** | **0.914 ms** | Nhanh hơn **2.44×** (apples-to-apples) · Peak RAM `321.6 KB` |
| Baseline Full 7-Dim (v5.0 chưa tối ưu C-Prefilter) | 448.6 | 2.229 ms | Quét đầy đủ 7 chiều chưa tiền lọc chuỗi C |

## 3. Cổng Bảo toàn Dữ kiện (`unslop compare` — Fact-Preservation Guard)

- **Kết quả:** **10/10 (100.0%)** nhận diện chính xác cả 5 cặp sửa sạch bảo toàn số liệu lẫn 5 cặp đánh rơi hoặc tự bịa thêm số liệu/giá/mốc giờ.

## 4. Tốc độ & An toàn Học Corpus 100 bài (`unslop learn`)

- **Đầu vào:** 100 bài mẫu (90 bài sạch + 10 bài AI slop nhiễu + 360 token URL/handle/email/SĐT).
- **Kết quả:** Giữ đúng `90` bài sạch, lọc sạch `10` bài AI slop, ẩn danh `360` PII (`zero_leak=True`) chỉ trong **`132.8 ms`** (`753.0 bài/giây`).

## Tái lập kết quả trên máy của bạn

```bash
python3 scripts/unslop_bench.py --export-md benchmarks/BENCHMARK.md --export-svg-dir assets
```
