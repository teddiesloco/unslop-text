# Lịch sử phiên bản (`CHANGELOG.md`)

## [5.1.0] — 2026-12-14
### Tập trung 1 nỗi đau: triệt tận gốc AI Slop cho mọi định dạng chữ gốc + Packaging Đa Agent Coding + Branding MIT
- **2 hồ sơ thể loại mới (7 → 9 genres):**
  - `script` (Kịch bản Video, Reels, Shorts, TikTok, Voiceover): thêm luật `SCR1` (mở bài video sáo), `SCR2` (liên từ văn viết lọt vào lời nói), `SCR3` (kết like/share/subscribe rập khuôn), `SCR4` (câu thoại >28 từ hụt hơi) và ước lượng thời lượng đọc theo giây (`estimated_spoken_seconds`).
  - `visual_text` (Chữ trên Ảnh, Carousel Slide, Static Card, Infographic, Thumbnail): thêm luật `VIS2` (chuỗi ALL CAPS dài), `VIS3` (ngân sách ≤38 từ/thẻ), `VIS4` (tiêu đề ảnh ≤14 từ), áp sẵn `IMG1` (`/ ... /`) và `IMG2` (`Đừng X mà Y`).
- **2 Archetype mới (`AR-09`, `AR-10`, tổng 10 khuôn):** chuẩn định lượng riêng cho kịch bản video ngắn 30–90s và chuỗi chữ trên ảnh/carousel (`references/kich-ban-va-chu-tren-anh.md`).
- **3 công cụ mới trong CLI (10 → 14 lệnh) & MCP (10 → 13 tools):**
  - `unslop learn` / `unslop_learn_corpus`: học DNA ẩn danh 100% từ 10–500+ bài mẫu (`.jsonl`/`.json`/`.csv`/`.md`/thư mục), tự gỡ URL/handle/email/SĐT, tách phân tầng **TOP 20% vs BOTTOM 50%** và xu hướng thời gian, xuất sẵn Voice Profile & Archetype Candidate sạch Zero-Leak.
  - `unslop compare` / `unslop_compare`: đối chiếu Trước → Sau kèm **Fact-Preservation Guard** chống đánh rơi hoặc tự bịa thêm số liệu/mốc thời gian.
  - `unslop benchmark`: đo **Precision / Recall / F1 / False Positive Rate** thực tế trên toàn bộ **44 ca kiểm định** (`evals/evals.json`).
  - `unslop star` / `unslop_star_repo`: cơ chế ủng hộ thả sao GitHub tinh tế, tôn trọng pipe/JSON/CI và cho phép `--dismiss` hoặc `--no-star-prompt`.
- **Packaging Đa Agent Coding & Claim Branding đầy đủ:**
  - License MIT chính chủ `Teddy100x / AgentSea Labs`, bổ sung `NOTICE`, `CITATION.cff`, `llms.txt`, `pyproject.toml` (`unslop` + `unslop-mcp`).
  - Đầy đủ manifest cho 7 AI coding agent: `.claude-plugin/{plugin,marketplace}.json`, `.codex-plugin/plugin.json`, `gemini-extension.json`, `.mcp.json`, `opencode.json`, `.cursor/{mcp.json,rules/unslop-text.mdc}`, `.vscode/mcp.json`, và `scripts/install_hosts.py` hỗ trợ cài Skill + MCP + `--install-bin` (`~/.local/bin/unslop`).

## [5.0.0] — 2026-12-14
### Phát hành bản hợp nhất Zero-Dependency đầu tiên
- Engine chấm SlopScore 7 chiều minh bạch (`rules/rules.json`, 7 thể loại, 82 giọng văn, 14 chế độ 2 lượt).
- 8 Archetypes chưng cất ẩn danh (`AR-01..AR-08`), 5 Cổng Xuất Bản + 3 Vùng Đỏ, đọc HTML/DOCX/thư mục, xuất SARIF 2.1.0.
- CLI 10 lệnh, máy chủ MCP stdio 10 công cụ, 32 ca eval, CI GitHub Actions và cổng kiểm thử SHA-256 Zero-Leak.
