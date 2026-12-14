# Hướng dẫn cài đặt `unslop-text` cho mọi công cụ AI & CI

`unslop-text` chạy **100% offline bằng thư viện chuẩn Python 3.10+** (không cần `pip install`, không cần API key).

## 1. Cài tự động 1 lệnh cho 6 AI Host

```bash
# Xem trước kế hoạch cài (không ghi đĩa)
python3 scripts/install_hosts.py --host all --dry-run

# Cài từng host cụ thể
python3 scripts/install_hosts.py --host claude
python3 scripts/install_hosts.py --host antigravity
python3 scripts/install_hosts.py --host codex
python3 scripts/install_hosts.py --host cursor
python3 scripts/install_hosts.py --host opencode
python3 scripts/install_hosts.py --host vscode
```

## 2. Cấu hình thủ công theo từng nền tảng

| Nền tảng | Cách dùng |
|---|---|
| **Claude Code** | Cài plugin từ gốc repo (`.claude-plugin/plugin.json` + `.mcp.json`) hoặc symlink thư mục repo vào `~/.claude/skills/unslop-text`. |
| **Antigravity (`agy`)** | Dùng `gemini-extension.json` hoặc symlink thư mục repo vào `~/.gemini/skills/unslop-text` và `~/.agents/skills/unslop-text`. |
| **Codex** | Symlink thư mục repo vào `~/.codex/skills/unslop-text`. |
| **Cursor / VS Code / OpenCode** | Thêm máy chủ MCP `python3 <repo>/scripts/unslop_mcp.py` vào file cấu hình MCP tương ứng. |
| **Chatbot một tệp (ChatGPT, Claude web, Gemini web, Perplexity)** | Tải lên `dist/unslop-text-skill.zip`, hoặc dán `UNSLOP-TEXT-full.md` (bản đầy đủ) / `dist/unslop-text-compact.md` (bản gọn). |
| **GitHub Actions / Pre-commit CI** | Chạy `python3 scripts/unslop_cli.py lint ./docs --fail-above 35 --format sarif`. |

## 3. Tự kiểm tra sau khi cài

```bash
python3 scripts/unslop_cli.py doctor
python3 scripts/unslop_cli.py eval
python3 scripts/unslop_cli.py lint --demo
```
