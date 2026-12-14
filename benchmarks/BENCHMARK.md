# Benchmark Đo Lường Thực Tế — `unslop-text v6.1.0`

> Tự động sinh trực tiếp bởi `python3 scripts/unslop_bench.py` (không hardcode số liệu).  
> **Môi trường đo:** Python `3.9.6` · `Darwin arm64` · **0 external dependencies** · `AgentSea` (Apache-2.0)

## 1. Độ chính xác & Chống phạt nhầm trên 48 ca × 10 thể loại

| Phương pháp | TP | TN | FP | FN | Precision | Recall | **F1 Score** | **False Positive Rate** | Tách biệt (Slop vs Sạch) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| unslop-text v6.1.0 (7-Dim + 10-Genre) | 33 | 15 | 0 | 0 | 100.0% | 100.0% | **100.0%** | **0.0%** | +33.0 (34.8 vs 1.8) |
| 7-Dim Single-Genre (general) | 21 | 15 | 0 | 12 | 100.0% | 63.6% | **77.8%** | **0.0%** | +23.7 (24.6 vs 0.9) |
| Keyword-Only Baseline | 12 | 14 | 1 | 21 | 92.3% | 36.4% | **52.2%** | **6.7%** | +17.2 (19.6 vs 2.4) |

## 2. Hiệu năng & Tối ưu tốc độ (Compiled Rule Plan + C-Prefilter)

Đo thật trên **1,200 lượt phân tích hỗn hợp** bằng `time.perf_counter()` và `tracemalloc`:

| Chế độ chạy | Thông lượng (`docs/s`) | Độ trễ (`ms/tệp`) | Ghi chú |
|---|---:|---:|---|
| **`unslop-text v6.1.0` (Full 7-Dim + C-Prefilter)** | **1,760.4** | **0.568 ms** | Nhanh hơn **2.19×** (apples-to-apples) · Peak RAM `316.2 KB` |
| Baseline Full 7-Dim (v5.0 chưa tối ưu C-Prefilter) | 805.5 | 1.241 ms | Quét đầy đủ 7 chiều chưa tiền lọc chuỗi C |

## 3. Cổng Bảo toàn Dữ kiện (`unslop compare` — Fact-Preservation Guard)

- **Kết quả:** **10/10 (100.0%)** nhận diện chính xác cả 5 cặp sửa sạch bảo toàn số liệu lẫn 5 cặp đánh rơi hoặc tự bịa thêm số liệu/giá/mốc giờ.

## 4. Tốc độ & An toàn Học Corpus 100 bài (`unslop learn`)

- **Đầu vào:** 100 bài mẫu (90 bài sạch + 10 bài AI slop nhiễu + 360 token URL/handle/email/SĐT).
- **Kết quả:** Giữ đúng `90` bài sạch, lọc sạch `10` bài AI slop, ẩn danh `360` PII (`zero_leak=True`) chỉ trong **`86.5 ms`** (`1,155.9 bài/giây`).

## Tái lập kết quả trên máy của bạn

```bash
python3 scripts/unslop_bench.py --export-md benchmarks/BENCHMARK.md --export-svg-dir assets
```
