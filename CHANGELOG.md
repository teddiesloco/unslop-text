# Lịch sử phiên bản (`CHANGELOG.md`)

## [5.2.0] — 2026-12-14
### Tối ưu hiệu năng 2.1× + Bộ Benchmark 4 trục tái lập + Visual Identity GitHub Flagship (AgentSea · MIT)
- **Tối ưu lõi `scripts/unslop_core.py`:** thêm `Compiled Rule Plan` + tiền lọc chuỗi C-level cho 56/62 luật + gộp regex tiểu từ tiếng Việt + cache JSON theo `mtime_ns` + toán tử `mean/pstdev` thuần float → đạt **3,300+ tài liệu/giây (`~0.30 ms/tệp`)**, nhanh hơn **2.1×** (apples-to-apples) mà giữ 0 thư viện ngoài.
- **Sửa tinh vi `NUMBER_UNIT_RE`:** thêm boundary `(?![A-Za-zÀ-ỹ])` sau đơn vị chữ (`g`, `m`, `h`...) và bổ sung đơn vị `ms` để không bắt nhầm chuỗi kiểu `12/12 giá` thành `12 g`.
- **Bộ Benchmark 4 trục tự động (`scripts/unslop_bench.py` + `benchmarks/BENCHMARK.md`):**
  1. Đối chiếu độ chính xác trên 44 ca × 9 thể loại (`unslop-text` F1 100% / FPR 0% vs Single-Genre F1 77.5% vs Keyword-Only Baseline F1 52.4% / FPR 7.1%).
  2. Đo throughput & peak RAM thực tế (1,100 lượt).
  3. Kiểm định Fact-Preservation Guard (10/10 = 100%).
  4. Đo tốc độ & Zero-Leak của `unslop learn` trên 100 bài viết mẫu (~43 ms, 0 leak).
  - Tự sinh cặp biểu đồ `assets/benchmark-dark.svg` & `assets/benchmark-light.svg` trực tiếp từ số liệu chạy thật.
- **Giao diện GitHub Flagship & Quản trị repo chuyên nghiệp (AgentSea · MIT):**
  - Banner Hero adaptive `<picture>` (`assets/hero-dark.svg`, `assets/hero-light.svg`), Ghostty-style `assets/terminal-demo.svg`, và GitHub Social Preview OG Image `assets/social-preview.png` (`1280×640`).
  - Đầy đủ `.github/ISSUE_TEMPLATE/{bug_report,feature_request,new_slop_pattern,config}.yml`, `.github/PULL_REQUEST_TEMPLATE.md`, `CODE_OF_CONDUCT.md`.
  - Thống nhất thương hiệu gọn sạch **AgentSea** (MIT License) và tích hợp cổng `unslop_bench.py` vào GitHub Actions CI.

## [5.1.0] — 2026-12-14
### Tập trung 1 nỗi đau: triệt tận gốc AI Slop cho mọi định dạng chữ gốc + Packaging Đa Agent Coding
- Bổ sung 2 thể loại `script` (kịch bản video/Reels/voiceover) và `visual_text` (chữ trên ảnh/carousel/static card), tổng 9 genres & 10 Archetypes (`AR-01..AR-10`).
- Bổ sung `unslop learn` / `unslop_learn_corpus` (học DNA ẩn danh 50–100+ bài), `unslop compare` / `unslop_compare` (đối chiếu Trước → Sau bảo toàn số liệu), `unslop benchmark`, `unslop star` / `unslop_star_repo`.
- Đóng gói đầy đủ 8 plugin manifests cho 7 AI coding agent + `NOTICE`, `CITATION.cff`, `llms.txt`, `pyproject.toml`.

## [5.0.0] — 2026-12-14
### Phát hành bản hợp nhất Zero-Dependency đầu tiên
- Engine chấm SlopScore 7 chiều minh bạch (`rules/rules.json`), 82 giọng văn, 8 Archetypes (`AR-01..AR-08`), 5 Cổng Xuất Bản + 3 Vùng Đỏ, đọc HTML/DOCX/thư mục, xuất SARIF 2.1.0, CLI 10 lệnh & MCP 10 công cụ.
