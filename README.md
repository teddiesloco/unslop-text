# unslop-text (v5.0.0)

[![Version](https://img.shields.io/badge/version-5.0.0-10b981.svg)](#)
[![License](https://img.shields.io/badge/license-MIT-1f6f3d.svg)](LICENSE)
[![Zero Deps](https://img.shields.io/badge/dependencies-zero_(Python_3.10%2B_stdlib)-0e6ba8.svg)](#)
[![Dimensions](https://img.shields.io/badge/SlopScore-7_Dimensions_%2B_7_Genres-c2410c.svg)](#)
[![Voices](https://img.shields.io/badge/Voices-82_Vietnamese_%2B_English-4f46e5.svg)](references/giong-viet.md)
[![Archetypes](https://img.shields.io/badge/Spacing_%26_Layout-8_Archetypes_(AR--01..08)-15803d.svg)](references/khuon-viet-va-spacing.md)
[![MCP](https://img.shields.io/badge/MCP_Server-10_Stdio_Tools-f59e0b.svg)](#máy-chủ-mcp-10-công-cụ)

> **Văn máy thành văn người — bộ công cụ, quy chuẩn biên tập 2 lượt, linter 7 chiều, 8 khuôn spacing/hình ảnh, 5 cổng xuất bản và máy chủ MCP cho tiếng Việt & tiếng Anh.**  
> **100% offline · Zero external dependencies (Python 3.10+ stdlib) · Đổi cách nói, không đổi điều được nói.**

---

## Điểm khác biệt cốt lõi

Phần lớn công cụ "chống văn AI" chỉ chạy tìm-và-thay bảng từ cấm, dễ rơi vào hai bẫy: (1) phạt nhầm văn bản hành chính/kỹ thuật chuẩn; (2) xóa hết sáo ngữ xong để lại đoạn văn trơ, cụt và vô hồn. `unslop-text v5.0.0` giải quyết đồng thời cả hai:

1. **SlopScore 0–100 minh bạch trên 7 chiều (`rules/rules.json`)**: không phán đen trắng "bài này AI viết", mà trả về điểm giải trình theo từng chiều (`artifacts`, `lexical`, `syntax`, `cadence`, `redundancy`, `formatting`, `human_counterweight`) kèm vị trí bằng chứng chính xác `line:col`, đoạn trích và gợi ý sửa.
2. **7 Hồ sơ thể loại chống phạt nhầm (`--genre`)**: tách bạch `general`, `administrative` (miễn phạt công thức chuẩn Nghị định 30/2020/NĐ-CP & Hướng dẫn 05-HD/VPTW, tự soát H7 địa giới 2 cấp sau 01/7/2025), `technical` (miễn phạt phiếu thao tác KT-03, bật khóa lộ API key), `social`, `sales`, `academic`, `english`.
3. **82 giọng văn theo mã (`references/giong-viet.md`) + 14 chế độ biên tập 2 lượt**: từ trường học, chính quyền tỉnh–xã, Đảng, đoàn thể, doanh nghiệp, nhà máy kỹ thuật, ngành chuyên môn (bao gồm Sales Page `CN-11`, Email nuôi dưỡng `CN-12`), đời sống cá nhân (bao gồm Tech Builder `DS-10`, Storytelling `DS-11`) tới tiếng Anh (`EN-01`).
4. **8 Khuôn viết, nhịp Spacing, ngôn ngữ hình ảnh & tâm lý lan truyền (`AR-01`..`AR-08`)**: chuẩn hóa định lượng độ dài đoạn, biến thiên nhịp câu (CV), khoảng trắng mobile, 6 chuẩn ảnh chống visual slop và cơ chế tâm lý phía sau lớp chữ (`unslop archetype match`).
5. **Khung Chuyển đổi & Kể chuyện không mùi AI (`references/chuyen-doi-va-ke-chuyen.md`)**: ICP Insight & VoC, 5 tầng nhận biết, Value Proposition Canvas, Phương trình Offer, Copywriting phản hồi trực tiếp 5 bước, Storytelling 6 nhịp, Trang bán hàng 8 khối và chuỗi chăm sóc 70/30.
6. **5 Cổng Xuất Bản + Khóa 3 Vùng Đỏ (`unslop gate`)**: chặn trước khi phát hành nếu thiếu dữ kiện thật, còn chỗ trống `[Tên...]`, chạm từ cấm, mở bài dọn họng, lộ khóa bí mật hoặc cam kết tiền/doanh thu không căn cứ.
7. **Đa định dạng đầu vào & CI-ready**: đọc thẳng `.txt`, `.md`, `.html`/`.jsx`/`.tsx`/`.vue`/`.svelte`, `.docx` (giải nén XML bằng `zipfile` stdlib), `stdin`, quét cả thư mục đệ quy, xuất `text`, `json`, `markdown`, và **SARIF 2.1.0** cho GitHub Code Scanning.

---

## Cài đặt & Chạy nhanh (30 giây)

Không cần cài bất kỳ thư viện ngoài nào — chỉ cần Python 3.10+.

```bash
git clone https://github.com/teddiesloco/unslop-text.git
cd unslop-text

# Tự kiểm tra toàn bộ gói và chạy 32 ca eval
python3 scripts/unslop_cli.py doctor
python3 scripts/unslop_cli.py eval

# Thử linter 7 chiều trên ví dụ mẫu
python3 scripts/unslop_cli.py lint --demo
```

### Cài 1 lệnh cho 6 AI Host (Claude Code, Antigravity, Codex, Cursor, OpenCode, VS Code)

```bash
# Xem trước kế hoạch cài (không ghi đĩa)
python3 scripts/install_hosts.py --host all --dry-run

# Cài cho từng nền tảng
python3 scripts/install_hosts.py --host claude
python3 scripts/install_hosts.py --host antigravity
python3 scripts/install_hosts.py --host codex
python3 scripts/install_hosts.py --host cursor
python3 scripts/install_hosts.py --host opencode
python3 scripts/install_hosts.py --host vscode
```

Chi tiết cho từng nền tảng và gói một tệp (`UNSLOP-TEXT-full.md`, `dist/unslop-text-compact.md`, `dist/unslop-text-skill.zip`): xem [docs/cai-dat/README.md](docs/cai-dat/README.md).

---

## Tham khảo CLI

```bash
# 1. Chấm SlopScore 7 chiều (tệp đơn, HTML, DOCX, stdin hoặc cả thư mục CI)
python3 scripts/unslop_cli.py lint draft.md --genre social
python3 scripts/unslop_cli.py lint landing.html --genre sales --prompt
python3 scripts/unslop_cli.py lint cong-van.docx --genre administrative
python3 scripts/unslop_cli.py lint ./docs --fail-above 35 --format sarif

# 2. Chạy 5 Cổng Xuất Bản + kiểm tra 3 Vùng Đỏ
python3 scripts/unslop_cli.py gate post.md --genre social
python3 scripts/unslop_cli.py gate salespage.html --genre sales --format json

# 3. Dọn rác kỹ thuật an toàn (<think>, dấu trích nguồn AI, lời trợ lý)
python3 scripts/unslop_cli.py clean raw.txt --dry-run
python3 scripts/unslop_cli.py clean raw.txt --out clean.txt

# 4. Học Hồ Sơ Giọng cá nhân (Style Fingerprint) & áp vào linter
python3 scripts/unslop_cli.py voice extract bai1.md bai2.md --name my-voice --out voice.json
python3 scripts/unslop_cli.py lint draft.md --voice voice.json
python3 scripts/unslop_cli.py voice list
python3 scripts/unslop_cli.py voice show CN-11

# 5. Đối chiếu 8 Khuôn Viết, Spacing & Ngôn Ngữ Hình Ảnh (AR-01..AR-08)
python3 scripts/unslop_cli.py archetype list
python3 scripts/unslop_cli.py archetype show AR-03
python3 scripts/unslop_cli.py archetype match draft.md --target-id AR-03

# 6. Ước lượng kiểu nền tảng N1–N10 & sinh prompt biên tập 2 lượt
python3 scripts/unslop_cli.py platform draft.md
python3 scripts/unslop_cli.py prompt draft.md --mode sua --genre social --voice-code DS-11

# 7. Liệt kê luật, chạy eval và dựng lại gói phân phối
python3 scripts/unslop_cli.py rules
python3 scripts/unslop_cli.py eval
python3 scripts/build_full.py
```

Cũng có thể gọi trực tiếp wrapper `./bin/unslop <subcommand>` hoặc giữ lệnh cũ `python3 scripts/unslop_lint.py <file>`.

---

## Máy chủ MCP (10 công cụ)

Chạy bằng `python3 scripts/unslop_mcp.py` (JSON-RPC 2.0 stdio, hỗ trợ cả newline-JSON và `Content-Length`):

| Công cụ MCP | Chức năng |
|---|---|
| `unslop_lint` | Chấm SlopScore 0–100 trên 7 chiều + vị trí bằng chứng từng dòng (hỗ trợ text & HTML) |
| `unslop_gate` | Chạy 5 Cổng Xuất Bản + kiểm tra 3 Vùng Đỏ |
| `unslop_clean` | Dọn rác kỹ thuật an toàn (H3/H4/H6) không làm đổi nghĩa |
| `unslop_extract_voice` | Trích xuất Hồ Sơ Giọng JSON từ bài mẫu người dùng |
| `unslop_platform_hint` | Ước lượng xu hướng nền tảng `N1–N10` kèm cảnh báo giới hạn |
| `unslop_rewrite_plan` | Sinh kế hoạch + prompt biên tập 2 lượt gắn bằng chứng |
| `unslop_list_voices` | Tra cứu 82 giọng văn theo mã hoặc từ khóa |
| `unslop_list_rules` | Xuất toàn bộ luật định lượng từ `rules/rules.json` |
| `unslop_list_archetypes` | Tra cứu 8 khuôn viết & spacing (`AR-01`..`AR-08`) |
| `unslop_match_archetype` | Đo độ khớp spacing/nhịp của văn bản với 8 khuôn viết & gợi ý ảnh đi kèm |

---

## Cấu trúc thư mục

```text
unslop-text/
├── SKILL.md                          Quy trình 5 bước, 14 chế độ, quy tắc an toàn
├── README.md                         Tài liệu tổng quan & tham khảo CLI/MCP
├── LICENSE                           Giấy phép MIT
├── .mcp.json / gemini-extension.json / .claude-plugin/plugin.json
├── bin/unslop                        Wrapper CLI thực thi nhanh
├── rules/
│   ├── rules.json                    Bộ luật Rules-as-Data (7 chiều, 7 thể loại, 3 Vùng Đỏ)
│   └── archetypes.json               Thông số định lượng 8 khuôn viết & spacing (AR-01..08)
├── references/
│   ├── dau-hieu-ai.md                43+ dấu hiệu văn AI tiếng Việt (A–F) + bảng thay thế
│   ├── dau-hieu-nen-tang.md          7 dấu vết kỹ thuật (H) + 10 kiểu nền tảng (N1–N10)
│   ├── anti-slop.md                  Bộ lọc 7 chiều, Slop Thế hệ 2, biên tập 2 lượt
│   ├── khuon-viet-va-spacing.md      8 khuôn viết, spacing, 6 chuẩn ảnh & checklist insight
│   ├── chuyen-doi-va-ke-chuyen.md    ICP, Value Prop, Offer, Copywriting 5 bước, Storytelling 6 nhịp
│   ├── cong-xuat-ban.md              5 cổng xuất bản, 3 Vùng Đỏ & 4 module tài sản nội dung
│   ├── che-do.md                     Chi tiết 14 chế độ biên tập
│   ├── giong-viet.md                 Danh mục 82 mã giọng văn
│   ├── giong/*.md                    7 tệp quy chuẩn theo môi trường (GD, HC, DG/DT, DN, KT, CN, DS)
│   ├── chuc-vu-xung-ho.md            5 hướng quan hệ & quy tắc đổi xưng hô nhất quán
│   ├── van-su-pham.md                Giáo án, bài văn mẫu, nhận xét, sáng kiến kinh nghiệm
│   ├── bai-dang-mxh.md               Facebook, X, Threads, Zalo
│   ├── tieng-anh.md                  Quy chuẩn tiếng Anh cập nhật 2026
│   ├── cham-diem.md                  Thang SlopScore 0–100 & mẫu báo cáo
│   └── vi-du-mau.md                  13 ví dụ trọn vẹn trước/sau
├── scripts/
│   ├── unslop_core.py                Engine lõi 7 chiều, HTML/DOCX reader, SARIF, archetype matcher
│   ├── unslop_cli.py                 CLI đầy đủ 10 subcommands
│   ├── unslop_lint.py                Linter tương thích ngược
│   ├── unslop_mcp.py                 Máy chủ MCP stdio 10 công cụ
│   ├── build_full.py                 Dựng gói 1 tệp, bản gọn & ZIP phân phối
│   └── install_hosts.py              Cài đặt cho 6 AI host (có --dry-run)
├── evals/evals.json                  32 ca kiểm định tự động
├── tests/                            Bộ kiểm thử đơn vị, CLI, MCP & quét sạch toàn vẹn
└── dist/                             Gói dựng sẵn cho nền tảng đọc 1 tệp / ZIP
```

---

## Kiểm thử & Xác minh

```bash
python3 scripts/unslop_cli.py doctor
python3 scripts/unslop_cli.py eval
python3 -m unittest discover -s tests -v
```

## Tuyên bố minh bạch

`unslop-text` tối ưu độ rõ ràng, tính cụ thể và nhịp điệu tự nhiên cho người đọc thật. SlopScore và ước lượng nền tảng `N1–N10` phản ánh mật độ khuôn mẫu ngôn ngữ, **không phải** công cụ xác định tác giả và không dùng để buộc tội bất kỳ ai.

## Giấy phép

Phát hành theo giấy phép [MIT](LICENSE).
