# unslop-text (v5.1.0)

[![Version](https://img.shields.io/badge/version-5.1.0-10b981.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-1f6f3d.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/teddiesloco/unslop-text?style=social)](https://github.com/teddiesloco/unslop-text/stargazers)
[![Zero Deps](https://img.shields.io/badge/dependencies-zero_(Python_3.10%2B_stdlib)-0e6ba8.svg)](#)
[![Genres](https://img.shields.io/badge/SlopScore-7_Dims_%2B_9_Genres-c2410c.svg)](#9-hồ-sơ-thể-loại-chống-phạt-nhầm)
[![Voices](https://img.shields.io/badge/Voices-82_Vietnamese_%2B_English-4f46e5.svg)](references/giong-viet.md)
[![Archetypes](https://img.shields.io/badge/Archetypes-10_Patterns_(AR--01..10)-15803d.svg)](rules/archetypes.json)
[![MCP](https://img.shields.io/badge/MCP_Server-13_Stdio_Tools-f59e0b.svg)](#máy-chủ-mcp-13-công-cụ)

> **Chỉ tập trung 1 nỗi đau duy nhất:** triệt tận gốc mùi **AI SLOP** ở mọi văn bản đầu nguồn — bài viết Facebook/Fanpage, caption, kịch bản video (Reels/Shorts/Voiceover), chữ trên ảnh (Carousel/Static Card/Thumbnail), trang bán hàng (Salepage), email và tài liệu.  
> **100% offline · Zero external dependencies (Python 3.10+ stdlib) · Đổi cách nói, không đổi điều được nói.**  
> Phát hành theo giấy phép **MIT** bởi **Teddy100x / AgentSea Labs** · **[⭐ Thả 1 sao trên GitHub nếu thấy hữu ích!](https://github.com/teddiesloco/unslop-text)**

---

## Vì sao `unslop-text` ra đời

Mọi nội dung từ bài fanpage, caption, chữ trên ảnh, kịch bản video đến salepage đều bắt nguồn từ **lớp chữ gốc**. Khi lớp chữ này bị nhiễm **AI slop**, người đọc lướt qua 2 giây là nhận ra ngay văn máy và mất niềm tin tức thì.

Phần lớn công cụ "chống văn AI" chỉ chạy tìm-và-thay bảng từ cấm, dễ rơi vào hai bẫy: (1) phạt nhầm văn bản hành chính/kỹ thuật chuẩn; (2) xóa hết sáo ngữ xong để lại đoạn văn trơ, cụt và vô hồn. `unslop-text v5.1.0` giải quyết đồng thời cả hai bằng 6 lớp kiểm định rõ ràng:

1. **SlopScore 0–100 minh bạch trên 7 chiều (`rules/rules.json`)**: giải trình theo từng chiều (`artifacts`, `lexical`, `syntax`, `cadence`, `redundancy`, `formatting`, `human_counterweight`) kèm vị trí chính xác `line:col`, đoạn trích và gợi ý sửa.
2. **9 Hồ sơ thể loại chuyên biệt (`--genre`)**: tách riêng **`script`** (kịch bản nói: bắt mở bài YouTube sáo, liên từ văn viết, câu dài hụt hơi >28 từ, ước lượng giây đọc) và **`visual_text`** (chữ trên ảnh/carousel: khóa ngân sách ≤38 từ/thẻ, tiêu đề ≤14 từ, cấm ALL CAPS hét & khung `/ ... /`), cùng `social`, `sales`, `general`, `administrative`, `technical`, `academic`, `english`.
3. **10 Khuôn viết, nhịp Spacing, kịch bản & chữ trên ảnh (`AR-01`..`AR-10`)** + **82 giọng văn (`references/giong-viet.md`)** + **14 chế độ biên tập 2 lượt**.
4. **Pipeline học DNA ẩn danh từ tập 50–100+ bài mẫu (`unslop learn`)**: nạp thư mục `.md/.txt` hoặc `.jsonl`/`.json`/`.csv` → tự gỡ URL/handle/email/SĐT → tách **TOP 20% vs BOTTOM 50%** (khi có tương tác) → xuất **Voice Profile** & **Archetype Candidate** sạch Zero-Leak.
5. **Cổng kiểm thử toàn diện (5 tầng)**:
   - `unslop gate`: **5 Cổng Xuất Bản + 3 Vùng Đỏ** + đối chiếu Archetype (text/json/markdown).
   - `unslop compare`: **Đối chiếu Trước → Sau** kèm **Fact-Preservation Guard** (cảnh báo ngay nếu đánh rơi hoặc tự bịa thêm số liệu/mốc thời gian).
   - `unslop eval`: **44 ca kiểm định tự động** phủ đủ 9 thể loại.
   - `unslop benchmark`: đo **Precision / Recall / F1 / False Positive Rate** thực tế.
   - `unslop doctor` + `tests/test_sanitize_and_integrity.py`: tự kiểm plugin manifests, Zero-CJK và **SHA-256 Zero-Leak**.
6. **Chạy được trong mọi Agent Coding & CI**: đóng gói đầy đủ **CLI (14 lệnh) + MCP Server (13 công cụ) + Plugin Manifest** cho **Claude Code, Google Antigravity, Codex, Cursor, OpenCode, VS Code và Windsurf** — cộng hỗ trợ đọc `.txt/.md/.html/.jsx/.tsx/.vue/.svelte/.docx` và xuất **SARIF 2.1.0**.

---

## 9 Hồ sơ thể loại chống phạt nhầm

| `--genre` | Dành cho | Đặc trưng kiểm định |
|---|---|---|
| `social` | Bài Facebook, Fanpage, Threads, X, Zalo, Caption | Hook 3s, đoạn ≤45 từ mobile, CV nhịp ≥0.28, 3 Vùng Đỏ |
| `sales` | Salepage, Landing Page HTML, Copywriting, Offer, Email | Hook 3s, bắt giọng quảng cáo rỗng, Vùng Đỏ 1 & 3, kiểm gradient tím HTML |
| `script` | **Kịch bản Video, Reels, Shorts, TikTok, Voiceover** | Bắt `SCR1` mở sáo, `SCR2` liên từ văn viết, `SCR3` kết subscribe, `SCR4` câu >28 từ hụt hơi + **ước lượng giây đọc** |
| `visual_text` | **Chữ trên Ảnh, Carousel Slide, Static Card, Thumbnail** | Ngân sách ≤38 từ/thẻ (`VIS3`), tiêu đề ≤14 từ (`VIS4`), cấm ALL CAPS dài (`VIS2`), cấm `/ ... /` (`IMG1`) & `Đừng X mà Y` (`IMG2`) |
| `general` | Văn bản tổng hợp, blog, bài chia sẻ | Cân bằng 7 chiều mặc định |
| `administrative` | Công văn, nghị quyết, báo cáo hành chính | Miễn phạt công thức chuẩn Nghị định 30 & 05-HD/VPTW, tự soát H7 địa giới 2 cấp sau 01/7/2025 |
| `technical` | Tài liệu kỹ thuật, SOP, phiếu thao tác, README | Miễn phạt câu bước ngắn `KT-03`, khóa lộ API key (`RED3`) |
| `academic` | Giáo án, sư phạm, bài nghiên cứu | Bắt văn mẫu sáo, giữ chuẩn mực học thuật |
| `english` | X, LinkedIn, Email, README, Prose tiếng Anh | Bộ luật AI slop tiếng Anh 2026 (`EN1`, `EN2`, `EN3`) |

---

## Cài đặt & Chạy nhanh (30 giây)

Không cần cài bất kỳ thư viện ngoài nào — chỉ cần Python 3.10+.

```bash
git clone https://github.com/teddiesloco/unslop-text.git
cd unslop-text

# Tự kiểm tra toàn bộ gói, chạy 44 ca eval & benchmark Precision/Recall/F1
python3 scripts/unslop_cli.py doctor
python3 scripts/unslop_cli.py eval
python3 scripts/unslop_cli.py benchmark

# Thử linter 7 chiều trên ví dụ mẫu
python3 scripts/unslop_cli.py lint --demo
```

### Cài 1 lệnh cho Mọi Agent Coding (Skill + MCP + lệnh toàn cục `unslop`)

```bash
# Xem trước toàn bộ đường dẫn sẽ cài (không ghi đĩa)
python3 scripts/install_hosts.py --host all --install-bin --dry-run

# Cài cho từng nền tảng (Skill + MCP + CLI ~/.local/bin/unslop)
python3 scripts/install_hosts.py --host antigravity --install-bin
python3 scripts/install_hosts.py --host claude --install-bin
python3 scripts/install_hosts.py --host codex --install-bin
python3 scripts/install_hosts.py --host cursor
python3 scripts/install_hosts.py --host opencode
python3 scripts/install_hosts.py --host vscode
python3 scripts/install_hosts.py --host windsurf

# Hoặc cài editable qua pip/pipx để dùng lệnh `unslop` và `unslop-mcp` toàn cục
pip install -e .
```

| Agent Coding | Manifest đóng gói sẵn trong repo | Hỗ trợ |
|---|---|---|
| **Claude Code** | `.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.mcp.json` | Skill + Plugin + 13 MCP Tools |
| **Google Antigravity (`agy`)** | `gemini-extension.json` · `SKILL.md` | Skill + Extension + 13 MCP Tools |
| **OpenAI Codex** | `.codex-plugin/plugin.json` · `SKILL.md` | Skill + Plugin + 13 MCP Tools |
| **Cursor** | `.cursor/mcp.json` · `.cursor/rules/unslop-text.mdc` | Rules + 13 MCP Tools |
| **OpenCode** | `opencode.json` | Instructions + 13 MCP Tools |
| **VS Code / Copilot** | `.vscode/mcp.json` | 13 MCP Tools |
| **Windsurf** | `scripts/install_hosts.py --host windsurf` | 13 MCP Tools |

Chi tiết từng nền tảng và gói 1 tệp (`UNSLOP-TEXT-full.md`, `dist/unslop-text-compact.md`, `dist/unslop-text-skill.zip`): xem [docs/cai-dat/README.md](docs/cai-dat/README.md).

---

## Tham khảo CLI (14 lệnh)

```bash
# 1. Chấm SlopScore 7 chiều theo đúng kênh
unslop lint post.md --genre social
unslop lint reels-script.md --genre script
unslop lint carousel.md --genre visual_text
unslop lint salepage.html --genre sales --prompt
unslop lint cong-van.docx --genre administrative
unslop lint ./content --fail-above 30 --format sarif

# 2. Chạy 5 Cổng Xuất Bản + 3 Vùng Đỏ + đối chiếu khuôn nhịp
unslop gate post.md --genre social --archetype AR-03
unslop gate reels-script.md --genre script --archetype AR-09 --format markdown
unslop gate carousel.md --genre visual_text --archetype AR-10

# 3. Đối chiếu Trước → Sau & kiểm bảo toàn số liệu thật (chống tự bịa số)
unslop compare draft-before.md draft-after.md --genre social
unslop compare before.md after.md --genre sales --format markdown

# 4. Học DNA ẩn danh từ tập 50–100+ bài viết mẫu (.jsonl / .json / .csv / thư mục)
unslop learn ./posts-80.jsonl --name creator-style-a --out-voice voice-a.json --out-archetype ar-a.json
unslop lint draft.md --genre social --voice voice-a.json

# 5. Dọn rác kỹ thuật an toàn (<think>, trích nguồn AI, lời mở/kết trợ lý)
unslop clean raw.txt --dry-run
unslop clean raw.txt --out clean.txt

# 6. Tra cứu 82 giọng văn, 10 Archetypes (AR-01..AR-10), truy nguồn N1–N10 & sinh prompt 2 lượt
unslop voice list
unslop voice show CN-11
unslop archetype list
unslop archetype match draft.md --target-id AR-09
unslop platform draft.md
unslop prompt draft.md --mode sua --genre script --voice-code DS-11

# 7. Bộ cổng kiểm thử chất lượng toàn diện
unslop doctor
unslop eval
unslop benchmark
python3 -m unittest discover -s tests -v

# 8. ⭐ Thả sao ủng hộ repo ngay từ CLI (dùng gh CLI hoặc mở trình duyệt)
unslop star
unslop star --yes
unslop star --open
unslop star --dismiss   # tắt dòng gợi ý thả sao trên máy cá nhân
```

*(Tắt dòng gợi ý thả sao ở bất kỳ lệnh nào bằng cờ `--no-star-prompt` hoặc biến môi trường `UNSLOP_NO_STAR_PROMPT=1`; tự động tắt ở chế độ `json`, `sarif` và `CI=true`.)*

---

## Máy chủ MCP (13 công cụ)

Chạy bằng `python3 scripts/unslop_mcp.py` (hoặc `unslop-mcp` sau `pip install -e .`, JSON-RPC 2.0 stdio hỗ trợ cả newline-JSON và `Content-Length`):

| Công cụ MCP | Chức năng |
|---|---|
| `unslop_lint` | Chấm SlopScore 0–100 trên 7 chiều & 9 thể loại (text, script, visual_text, HTML) + evidence spans |
| `unslop_gate` | Chạy 5 Cổng Xuất Bản + 3 Vùng Đỏ + tùy chọn đối chiếu Archetype `AR-01..AR-10` |
| `unslop_clean` | Dọn rác kỹ thuật an toàn (H3/H4/H6) không làm đổi nghĩa |
| `unslop_compare` | Đối chiếu Trước → Sau (SlopScore delta + Fact-Preservation Guard chống rơi/bịa số liệu) |
| `unslop_learn_corpus` | Học DNA ẩn danh 100% từ 1..N bài mẫu (có tách TOP 20% vs BOTTOM 50%) → Voice + Archetype JSON |
| `unslop_extract_voice` | Trích xuất Hồ Sơ Giọng định lượng từ bài mẫu người dùng |
| `unslop_platform_hint` | Ước lượng xu hướng nền tảng `N1–N10` kèm cảnh báo giới hạn |
| `unslop_rewrite_plan` | Sinh kế hoạch + prompt biên tập 2 lượt gắn bằng chứng từng dòng |
| `unslop_list_voices` | Tra cứu 82 giọng văn theo mã hoặc từ khóa |
| `unslop_list_rules` | Xuất toàn bộ luật định lượng từ `rules/rules.json` |
| `unslop_list_archetypes` | Tra cứu 10 khuôn viết, spacing, script & chữ trên ảnh (`AR-01`..`AR-10`) |
| `unslop_match_archetype` | Đo độ khớp spacing/nhịp của văn bản với 10 khuôn viết & gợi ý ảnh đi kèm |
| `unslop_star_repo` | Lấy thẻ bản quyền/nút thả sao GitHub (chỉ thả sao qua `gh` khi người dùng xác nhận `confirm=true`) |

---

## Cổng Kiểm Thử & Xác Minh

```bash
python3 scripts/unslop_cli.py doctor
python3 scripts/unslop_cli.py eval
python3 scripts/unslop_cli.py benchmark
python3 -m unittest discover -s tests -v
python3 scripts/build_full.py --check
```

## Tuyên bố minh bạch & Cam kết Zero-Leak

- `unslop-text` tối ưu độ rõ ràng, tính cụ thể và nhịp điệu tự nhiên cho người đọc thật. SlopScore và ước lượng nền tảng `N1–N10` phản ánh mật độ khuôn mẫu ngôn ngữ, **không phải** công cụ xác định tác giả và không dùng để buộc tội bất kỳ ai.
- Toàn bộ Archetype (`AR-01..AR-10`) chỉ chứa thông số thống kê ẩn danh — **0 tên cá nhân bên thứ ba, 0 link tài khoản ngoài, 0 trích dẫn sao chép nguyên văn** (được kiểm tự động bằng cổng SHA-256 Zero-Leak trong `tests/test_sanitize_and_integrity.py`).

---

## Tác giả, Giấy phép & Ủng hộ dự án

- **Tác giả / Bảo trì:** **Teddy100x** ([`github.com/teddiesloco`](https://github.com/teddiesloco)) · **AgentSea Labs** ([`github.com/agentsea-labs`](https://github.com/agentsea-labs))
- **Giấy phép:** [MIT License](LICENSE) · Xem thêm [NOTICE](NOTICE) và [CITATION.cff](CITATION.cff)

> ⭐ **Nếu `unslop-text` giúp bài viết, kịch bản và salepage của bạn sạch hẳn mùi AI:**  
> Hãy bấm **[Star trên GitHub](https://github.com/teddiesloco/unslop-text)** hoặc chạy nhanh **`unslop star --yes`** để tiếp thêm động lực cho các bản cập nhật khuôn viết & bộ luật mới!
