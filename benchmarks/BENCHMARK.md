# Benchmark Đo Lường Thực Tế — `unslop-text v6.2.0`

> Tự động sinh trực tiếp bởi `python3 scripts/unslop_bench.py` (không hardcode số liệu).  
> **Môi trường đo:** Python `3.9.6` · `Darwin arm64` · **0 external dependencies** · `AgentSea` (Apache-2.0)

## 1. Độ chính xác & Chống phạt nhầm trên 54 ca × 10 thể loại

| Phương pháp | TP | TN | FP | FN | Precision | Recall | **F1 Score** | **False Positive Rate** | Tách biệt (Slop vs Sạch) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| unslop-text v6.2.0 (7-Dim + 10-Genre) | 37 | 17 | 0 | 0 | 100.0% | 100.0% | **100.0%** | **0.0%** | +32.1 (33.2 vs 1.1) |
| 7-Dim Single-Genre (general) | 21 | 17 | 0 | 16 | 100.0% | 56.8% | **72.4%** | **0.0%** | +21.1 (21.9 vs 0.8) |
| Keyword-Only Baseline | 13 | 16 | 1 | 24 | 92.9% | 35.1% | **51.0%** | **5.9%** | +15.9 (18 vs 2.1) |

## 2. Hiệu năng & Tối ưu tốc độ (Compiled Rule Plan + C-Prefilter)

Đo thật trên **1,350 lượt phân tích hỗn hợp** bằng `time.perf_counter()` và `tracemalloc`:

| Chế độ chạy | Thông lượng (`docs/s`) | Độ trễ (`ms/tệp`) | Ghi chú |
|---|---:|---:|---|
| **`unslop-text v6.2.0` (Full 7-Dim + C-Prefilter)** | **2,637.5** | **0.379 ms** | Nhanh hơn **2.99×** (apples-to-apples) · Peak RAM `323.9 KB` |
| Baseline Full 7-Dim (v5.0 chưa tối ưu C-Prefilter) | 883.0 | 1.132 ms | Quét đầy đủ 7 chiều chưa tiền lọc chuỗi C |

## 3. Cổng Bảo toàn Dữ kiện (`unslop compare` — Fact-Preservation Guard)

- **Kết quả:** **10/10 (100.0%)** nhận diện chính xác cả 5 cặp sửa sạch bảo toàn số liệu lẫn 5 cặp đánh rơi hoặc tự bịa thêm số liệu/giá/mốc giờ.

## 4. Tốc độ & An toàn Học Corpus 100 bài (`unslop learn`)

- **Đầu vào:** 100 bài mẫu (90 bài sạch + 10 bài AI slop nhiễu + 360 token URL/handle/email/SĐT).
- **Kết quả:** Giữ đúng `90` bài sạch, lọc sạch `10` bài AI slop, ẩn danh `360` PII (`zero_leak=True`) chỉ trong **`62.3 ms`** (`1,604.0 bài/giây`).

## Tái lập kết quả trên máy của bạn

```bash
python3 scripts/unslop_bench.py --export-md benchmarks/BENCHMARK.md --export-svg-dir assets
```
