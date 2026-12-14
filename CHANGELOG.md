# Nhật ký thay đổi (Changelog)

## [5.0.0] — 2026-12-14

### Nâng cấp cốt lõi
- **Engine 7 chiều minh bạch (`scripts/unslop_core.py` + `rules/rules.json`):** tách toàn bộ luật sang Rules-as-Data; đo `artifacts`, `lexical`, `syntax`, `cadence` (CV burstiness, bro-poetry, anaphora, đoạn đều gạch, mobile >45 từ), `redundancy` (trigram + Root-TTR + zlib compression ratio), `formatting`, và `human_counterweight` (tín hiệu người thật) với vị trí bằng chứng chính xác `line:col`.
- **7 Hồ sơ thể loại chống phạt nhầm (`--genre`):** `general`, `administrative` (miễn phạt công thức Nghị định 30 & 05-HD/VPTW, tự bật soát H7 cấp huyện & 36-HD), `technical` (miễn phạt phiếu thao tác KT-03, bật Vùng Đỏ 3), `social`, `sales`, `academic`, `english`.
- **8 Khuôn viết, nhịp Spacing, ngôn ngữ hình ảnh & tâm lý lan truyền (`rules/archetypes.json` + `references/khuon-viet-va-spacing.md`):** định lượng 8 khuôn `AR-01`..`AR-08`, 6 chuẩn ảnh chống visual slop và lệnh `unslop archetype match`.
- **Khung Chuyển đổi & Kể chuyện không mùi AI (`references/chuyen-doi-va-ke-chuyen.md`):** ICP Insight, 5 mức nhận biết, Value Proposition, Phương trình Offer, Copywriting 5 bước, Storytelling 6 nhịp, Sales Page 8 khối, Chuỗi nuôi dưỡng 70/30.
- **Mở rộng lên 82 giọng văn:** bổ sung `CN-11` (Sales Page), `CN-12` (Email/tin nhắn nuôi dưỡng), `DS-10` (Tech Builder), `DS-11` (Storytelling).
- **CLI đầy đủ (`scripts/unslop_cli.py`, `bin/unslop`)**: `lint`, `gate`, `clean`, `voice`, `archetype`, `platform`, `prompt`, `rules`, `eval`, `doctor`; hỗ trợ `.txt/.md/.html/.jsx/.tsx/.vue/.svelte/.docx`/thư mục/`stdin` và đầu ra `text`, `json`, `markdown`, `sarif` (SARIF 2.1.0).
- **Máy chủ MCP stdio 10 công cụ (`scripts/unslop_mcp.py`)** + **Cài đặt 6 AI host (`scripts/install_hosts.py`)** + **CI GitHub Actions**.
- **32 ca eval tự động** và bộ kiểm thử đầy đủ `tests/` (unit, CLI, MCP, zero-leak sanitization).

## [4.0.0]

- Hợp nhất bộ nhận diện văn AI tiếng Việt (78 giọng, 14 chế độ), bộ lọc slop 3 tầng, linter Python cơ bản và 5 cổng kiểm trước khi xuất bản.
