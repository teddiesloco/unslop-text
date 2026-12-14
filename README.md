<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg">
  <img alt="unslop-text by AgentSea" src="./assets/hero-dark.svg" width="100%">
</picture>

<br/>

**Chỉ tập trung 1 nỗi đau duy nhất:** triệt tận gốc mùi **AI slop** ở mọi lớp chữ đầu nguồn — bài Facebook/Fanpage, caption, kịch bản video, chữ trên ảnh/carousel, salepage, email và tài liệu.  
*Đổi cách nói, không đổi điều được nói · 100% offline Python 3.10+ stdlib · 0 external dependencies.*

<p>
  <a href="https://github.com/teddiesloco/unslop-text/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/teddiesloco/unslop-text/ci.yml?style=flat-square&logo=github&label=CI" alt="CI"></a>
  <a href="https://github.com/teddiesloco/unslop-text/releases"><img src="https://img.shields.io/badge/release-v5.5.0-10b981?style=flat-square" alt="v5.5.0"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-0f172a?style=flat-square" alt="MIT License"></a>
  <a href="https://github.com/teddiesloco/unslop-text/stargazers"><img src="https://img.shields.io/github/stars/teddiesloco/unslop-text?style=flat-square&color=f59e0b" alt="GitHub Stars"></a>
</p>

<p>
  <a href="#chạy-trong-30-giây"><b>Quick Start</b></a> ·
  <a href="#benchmark-đo-lường-thực-tế"><b>Benchmark</b></a> ·
  <a href="#9-hồ-sơ-thể-loại-chống-phạt-nhầm"><b>9 Genres</b></a> ·
  <a href="#cài-cho-mọi-agent-coding"><b>7 AI Hosts</b></a> ·
  <a href="#tham-khảo-cli--mcp"><b>CLI &amp; MCP</b></a> ·
  <a href="https://github.com/teddiesloco/unslop-text"><b>⭐ Star Repo</b></a>
</p>

</div>

---

## Khung sản xuất thực chiến (1 Chủ đề → Nhiều bài chuẩn kênh)

| Bộ công cụ thực chiến | Tài nguyên trong gói | Lệnh chạy ngay |
|---|---|---|
| **14 Template × 7 Mảng & 1 Chủ Đề → 5 Góc** | `rules/templates.json` · [templates-da-mang.md](references/templates-da-mang.md) · [vi-du-1-chu-de-5-goc.md](references/vi-du-1-chu-de-5-goc.md) | `unslop template compose --topic "..."` |
| **Deep-Research Viral & Update Liên Tục** | [quy-trinh-deep-research-viral.md](references/quy-trinh-deep-research-viral.md) | `unslop learn ./posts.jsonl --name <style>` |

---

## Xem chạy thực tế

<p align="center">
  <img src="./assets/terminal-demo.svg" alt="unslop-text Ghostty Terminal Demo" width="100%">
</p>

---

## Benchmark đo lường thực tế

Thay vì hứa suông *"viết tự nhiên hơn"*, mọi tuyên bố của `unslop-text` được kiểm chứng tự động bằng bộ benchmark 4 trục tái lập được tại máy (`python3 scripts/unslop_bench.py` — xem báo cáo đầy đủ tại [benchmarks/BENCHMARK.md](benchmarks/BENCHMARK.md)):

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/benchmark-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/benchmark-light.svg">
    <img alt="unslop-text v5.5.0 Benchmark Chart" src="./assets/benchmark-dark.svg" width="100%">
  </picture>
</p>

| Phương pháp (trên cùng 44 ca × 9 thể loại) | Precision | Recall | **F1 Score** | **False Positive** | Tách biệt (Slop vs Sạch) |
|---|---:|---:|---:|---:|---:|
| **`unslop-text v5.5.0` (7-Dim + 9-Genre)** | **100.0%** | **100.0%** | **100.0%** | **0.0%** | **+35.0 điểm** (`35.6` vs `0.6`) |
| 7-Dim Single-Genre (không tách thể loại) | 100.0% | 63.3% | 77.5% | 0.0% | +25.4 điểm |
| Keyword-Only Baseline (chỉ lọc từ cấm) | 91.7% | 36.7% | 52.4% | 7.1% | +17.8 điểm |

- **Tốc độ xử lý thực đo (`Compiled Rule Plan + C-Prefilter`):** **3,300+ tài liệu/giây** (`~0.30 ms/tệp`, nhanh hơn **2.1×** so với bản chưa tối ưu, Peak RAM `~309 KB`, **0 thư viện ngoài**).
- **Cổng bảo toàn số liệu (`unslop compare`):** **10/10 (100%)** bắt đúng mọi ca đánh rơi hoặc tự bịa thêm con số, giá bán hay mốc thời gian.
- **Học Corpus ẩn danh (`unslop learn`):** xử lý & gỡ sạch 100% PII (URL, handle, email, SĐT) cho **100 bài mẫu trong ~43 ms**, 0 dữ liệu thô lọt ra output.

---

## Chạy trong 30 giây

Chỉ cần Python 3.10+ — không cần cài bất kỳ package ngoài nào, không cần API key.

```bash
git clone https://github.com/teddiesloco/unslop-text.git
cd unslop-text

# Cài 1 lệnh cho AI host bạn đang dùng + gắn lệnh toàn cục `unslop`
python3 scripts/install_hosts.py --host antigravity --install-bin

# Thử ngay linter 7 chiều + 4 trục benchmark
unslop lint --demo
python3 scripts/unslop_bench.py
```

<details>
<summary><b>Hoặc cài editable bằng pip / uv / pipx để mở toàn cục `unslop` và `unslop-mcp`</b></summary>

```bash
pip install -e .
# Kiểm tra toàn vẹn gói & cổng chất lượng
unslop doctor && unslop eval && unslop benchmark
```
</details>

---

## 9 Hồ sơ thể loại chống phạt nhầm

Phần lớn công cụ chống AI slop rơi vào hai bẫy: (1) phạt nhầm công văn hành chính/phiếu kỹ thuật chuẩn; (2) xóa hết sáo ngữ rồi để lại câu cụt vô hồn. `unslop-text` tách bạch **9 hồ sơ thể loại (`--genre`)** đi kèm **7 chiều SlopScore** và **11 khuôn viết (`AR-01..AR-11`)**:

| `--genre` | Kênh nội dung | Cơ chế kiểm định chuyên biệt |
|---|---|---|
| `social` | Facebook, Fanpage, Threads, X, Zalo, Caption | Hook 3s, đoạn ≤45 từ mobile, CV nhịp ≥0.28, 3 Vùng Đỏ |
| `sales` | Salepage, Landing Page HTML, Copywriting, Offer, Email | Hook 3s, bắt quảng cáo rỗng, Vùng Đỏ 1 & 3, kiểm gradient tím HTML |
| `script` | **Kịch bản Video, Reels, Shorts, TikTok, Voiceover** | Bắt `SCR1` mở sáo, `SCR2` liên từ văn viết, `SCR3` kết subscribe, `SCR4` câu >28 từ hụt hơi + **ước lượng giây đọc** |
| `visual_text` | **Chữ trên Ảnh, Carousel Slide, Static Card, Thumbnail** | Ngân sách ≤38 từ/thẻ (`VIS3`), tiêu đề ≤14 từ (`VIS4`), cấm ALL CAPS hét (`VIS2`), cấm `/ ... /` & `Đừng X mà Y` |
| `general` | Blog, bài chia sẻ, văn bản tổng hợp | Cân bằng 7 chiều mặc định |
| `administrative` | Công văn, nghị quyết, báo cáo hành chính | Miễn phạt công thức chuẩn Nghị định 30 & 05-HD/VPTW, tự soát H7 địa giới 2 cấp sau 01/7/2025 |
| `technical` | Tài liệu kỹ thuật, SOP, phiếu thao tác, README | Miễn phạt câu bước ngắn `KT-03`, khóa lộ API key (`RED3`) |
| `academic` | Giáo án, sư phạm, bài nghiên cứu | Bắt văn mẫu sáo, giữ chuẩn mực học thuật |
| `english` | X, LinkedIn, Email, README, Prose tiếng Anh | Bộ luật AI slop tiếng Anh 2026 (`EN1`, `EN2`, `EN3`) |

---

## Cài cho mọi Agent Coding

Đóng gói sẵn manifest chính chủ cho **7 AI coding agent** — cài 1 lệnh qua `scripts/install_hosts.py` (hỗ trợ `--dry-run`):

| Agent Coding | Manifest trong repo | Lệnh cài 1 dòng |
|---|---|---|
| **Claude Code** | `.claude-plugin/{plugin,marketplace}.json` · `.mcp.json` | `python3 scripts/install_hosts.py --host claude --install-bin` |
| **Google Antigravity** | `gemini-extension.json` · `SKILL.md` | `python3 scripts/install_hosts.py --host antigravity --install-bin` |
| **OpenAI Codex** | `.codex-plugin/plugin.json` · `SKILL.md` | `python3 scripts/install_hosts.py --host codex --install-bin` |
| **Cursor** | `.cursor/mcp.json` · `.cursor/rules/unslop-text.mdc` | `python3 scripts/install_hosts.py --host cursor` |
| **OpenCode** | `opencode.json` | `python3 scripts/install_hosts.py --host opencode` |
| **VS Code / Copilot** | `.vscode/mcp.json` | `python3 scripts/install_hosts.py --host vscode` |
| **Windsurf** | `scripts/install_hosts.py` | `python3 scripts/install_hosts.py --host windsurf` |

*Chatbot một tệp (ChatGPT, Claude web, Gemini web): tải gói sẵn ở [Releases](https://github.com/teddiesloco/unslop-text/releases) (`unslop-text-skill.zip` / `unslop-text-compact.md`). Chi tiết: [docs/cai-dat/README.md](docs/cai-dat/README.md).*

---

## Học thêm phong cách viết từ tập 50–100+ bài mẫu (`unslop learn`)

Khi muốn nạp thêm DNA văn phong từ một bộ 50–100+ bài viết thật (`.jsonl`, `.json`, `.csv`, `.md` hoặc cả thư mục):

```bash
unslop learn ./corpus-posts.jsonl \
  --name custom-style-01 \
  --max-sample-slop 45 \
  --out-voice ./voice.json \
  --out-archetype ./archetype.json
```

Engine tự động gỡ sạch 100% URL, `@handle`, email, SĐT, đường dẫn; loại bài nhiễm slop; tách phân tầng **TOP 20% vs BOTTOM 50%** (khi có số liệu tương tác) và xuất **Voice Profile + Archetype Candidate** sạch Zero-Leak.

---

## Tham khảo CLI & MCP

<details open>
<summary><b>CLI — 15 lệnh cốt lõi (`unslop`)</b></summary>

```bash
# Chấm SlopScore 7 chiều (hỗ trợ .txt/.md/.html/.jsx/.tsx/.docx/thư mục/stdin/SARIF)
unslop lint post.md --genre social
unslop lint reels-script.md --genre script
unslop lint carousel.md --genre visual_text
unslop lint salepage.html --genre sales --prompt
unslop lint ./content --fail-above 30 --format sarif

# 1 Chủ đề → Dàn ý đa góc (14 Template × 7 Mảng: FB, TMĐT P&L, Tư duy, SME, Reels, Carousel, Sales)
unslop template list
unslop template compose --topic "Rút đối chiếu sổ quỹ từ 4 tiếng còn 18 phút" --facts "12 người;3 ngân hàng"

# 5 Cổng Xuất Bản + 3 Vùng Đỏ + đối chiếu khuôn nhịp AR-01..AR-11
unslop gate reels-script.md --genre script --archetype AR-09 --format markdown

# Đối chiếu Trước → Sau & kiểm bảo toàn số liệu thật (chống tự bịa số)
unslop compare draft-before.md draft-after.md --genre social

# Dọn rác kỹ thuật an toàn (<think>, trích nguồn AI, lời mở/kết trợ lý)
unslop clean raw.txt --dry-run

# Tra cứu 82 giọng văn, 10 Archetypes, truy nguồn N1–N10 & sinh prompt biên tập 2 lượt
unslop voice list && unslop archetype list
unslop archetype match post.md --target-id AR-03
unslop prompt draft.md --mode sua --genre script --voice-code DS-11

# Bộ cổng kiểm thử chất lượng toàn diện
unslop doctor && unslop eval && unslop benchmark
python3 scripts/unslop_bench.py && python3 -m unittest discover -s tests -v

# ⭐ Thả sao ủng hộ repo ngay từ terminal (hoặc tắt gợi ý bằng --dismiss)
unslop star --yes
```
*(Dòng gợi ý thả sao tự tắt trong chế độ `json`, `sarif`, `CI=true`, `--no-star-prompt` hoặc `UNSLOP_NO_STAR_PROMPT=1`.)*
</details>

<details>
<summary><b>Máy chủ MCP — 15 công cụ stdio JSON-RPC 2.0 (`scripts/unslop_mcp.py`)</b></summary>

| Công cụ MCP | Chức năng |
|---|---|
| `unslop_lint` | Chấm SlopScore 0–100 trên 7 chiều & 9 thể loại (text, script, visual_text, HTML) + evidence spans |
| `unslop_gate` | Chạy 5 Cổng Xuất Bản + 3 Vùng Đỏ + tùy chọn đối chiếu Archetype `AR-01..AR-11` |
| `unslop_clean` | Dọn rác kỹ thuật an toàn (H3/H4/H6) không làm đổi nghĩa |
| `unslop_compare` | Đối chiếu Trước → Sau (SlopScore delta + Fact-Preservation Guard chống rơi/bịa số liệu) |
| `unslop_learn_corpus` | Học DNA ẩn danh 100% từ 1..N bài mẫu (có tách TOP 20% vs BOTTOM 50%) → Voice + Archetype JSON |
| `unslop_list_templates` | Tra cứu kho 14 Template thực chiến theo 7 mảng (`TPL-01..TPL-14`, gồm `ecom-ops-commerce`) |
| `unslop_compose_brief` | Từ 1 chủ đề + dữ kiện thật, sinh trọn bộ dàn ý đa góc (FB, TMĐT P&L, Tư duy, SME, Reels, Carousel, Sales) |
| `unslop_extract_voice` | Trích xuất Hồ Sơ Giọng định lượng từ bài mẫu người dùng |
| `unslop_platform_hint` | Ước lượng xu hướng nền tảng `N1–N10` kèm cảnh báo giới hạn |
| `unslop_rewrite_plan` | Sinh kế hoạch + prompt biên tập 2 lượt gắn bằng chứng từng dòng |
| `unslop_list_voices` | Tra cứu 82 giọng văn theo mã hoặc từ khóa |
| `unslop_list_rules` | Xuất toàn bộ luật định lượng từ `rules/rules.json` |
| `unslop_list_archetypes` | Tra cứu 11 khuôn viết, spacing, TMĐT, script & chữ trên ảnh (`AR-01`..`AR-11`) |
| `unslop_match_archetype` | Đo độ khớp spacing/nhịp của văn bản với 11 khuôn viết & gợi ý ảnh đi kèm |
| `unslop_star_repo` | Trả thẻ bản quyền/nút thả sao GitHub (chỉ thả sao qua `gh` khi người dùng xác nhận `confirm=true`) |

</details>

---

## Minh bạch & Cam kết Zero-Leak

- SlopScore và ước lượng `N1–N10` phản ánh mật độ khuôn mẫu ngôn ngữ để hỗ trợ biên tập rõ ràng hơn cho người đọc thật — **không phải** công cụ xác định tác giả và không dùng để buộc tội bất kỳ ai.
- Toàn bộ Archetypes (`AR-01..AR-11`) chỉ lưu thông số thống kê tổng hợp — **0 tên cá nhân bên thứ ba, 0 link tài khoản ngoài, 0 trích dẫn sao chép nguyên văn** (được kiểm tự động bằng bộ 46 mã băm SHA-256 rút gọn 16 hex và bộ lọc đường dẫn/URL/ký tự trong `tests/test_sanitize_and_integrity.py`).
- Lệnh `unslop learn` khử các thông tin liên hệ được hỗ trợ (URL, `@handle`, email, SĐT, đường dẫn) trước khi đo và không lưu nguyên văn bài gốc; lệnh `unslop compare` kiểm tra bảo toàn số liệu, số lần xuất hiện và ghép cặp chủ thể cục bộ (không thay thế kiểm chứng nguồn dữ kiện bên ngoài).

---

<div align="center">

### Ủng hộ `unslop-text`

Phát hành theo giấy phép **[MIT](LICENSE)** bởi **AgentSea** · [NOTICE](NOTICE) · [CITATION.cff](CITATION.cff) · [BENCHMARK.md](benchmarks/BENCHMARK.md)

Nếu `unslop-text` giúp bài viết, kịch bản và salepage của bạn sạch hẳn mùi AI, hãy tặng dự án **1 sao trên GitHub** hoặc chạy nhanh `unslop star --yes`!

<a href="https://github.com/teddiesloco/unslop-text/stargazers"><img src="https://img.shields.io/badge/⭐_Star_unslop--text_on_GitHub-10b981?style=for-the-badge" alt="Star unslop-text on GitHub"></a>

</div>
