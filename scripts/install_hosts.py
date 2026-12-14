#!/usr/bin/env python3
"""
install_hosts.py — Cài đặt an toàn skill + máy chủ MCP + CLI wrapper cho mọi agent coding:
claude, antigravity, codex, cursor, opencode, vscode, windsurf (hoặc all).

Mặc định hỗ trợ --dry-run để xem trước mọi đường dẫn sẽ ghi mà không sửa đĩa.
Chỉ merge đúng khóa 'unslop-text'; KHÔNG bao giờ ghi đè phá hỏng tệp JSON lỗi/JSONC
hoặc tự xóa thư mục/tệp thật chưa backup.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import time
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME = pathlib.Path.home()
REPO_URL = "https://github.com/teddiesloco/unslop-text"
MCP_ENTRY = {
    "command": "python3",
    "args": [str(ROOT / "scripts" / "unslop_mcp.py")],
}


def merge_json_key(path: pathlib.Path, top_key: str, server_name: str, entry: dict[str, Any], dry_run: bool) -> str:
    data: dict[str, Any] = {}
    if path.exists():
        raw = path.read_text(encoding="utf-8")
        try:
            loaded = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Không thể tự merge {path} (lỗi JSON hoặc JSONC có comment: {exc}). "
                "Vui lòng thêm thủ công mục 'unslop-text' để tránh mất cấu hình cũ."
            ) from exc
        if not isinstance(loaded, dict):
            raise ValueError(f"Tệp cấu hình {path} không phải JSON object.")
        data = loaded

    section = data.get(top_key)
    if section is None:
        section = {}
        data[top_key] = section
    elif not isinstance(section, dict):
        raise ValueError(f"Khóa '{top_key}' trong {path} không phải JSON object.")

    section[server_name] = entry
    if dry_run:
        return f"[DRY-RUN] merge {top_key}.{server_name} → {path}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return f"[OK] merged {top_key}.{server_name} → {path}"


def link_path(src: pathlib.Path, dest: pathlib.Path, dry_run: bool) -> str:
    if dry_run:
        note = " (sẽ sao lưu bản cũ trước khi gắn symlink)" if (dest.exists() and not dest.is_symlink()) else ""
        return f"[DRY-RUN] symlink {dest} → {src}{note}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_symlink():
        dest.unlink()
    elif dest.exists():
        backup = dest.with_name(f"{dest.name}.bak-{int(time.time())}")
        dest.rename(backup)
        os.symlink(src, dest)
        return f"[OK] linked {dest} → {src} (đã sao lưu bản cũ tại {backup})"
    os.symlink(src, dest)
    return f"[OK] linked {dest} → {src}"


def install_host(host: str, dry_run: bool) -> list[str]:
    logs: list[str] = []
    if host == "claude":
        logs.append(link_path(ROOT, HOME / ".claude" / "skills" / "unslop-text", dry_run))
        claude_mcp = HOME / ".claude.json"
        if claude_mcp.exists():
            logs.append(merge_json_key(claude_mcp, "mcpServers", "unslop-text", MCP_ENTRY, dry_run))
    elif host == "antigravity":
        logs.append(link_path(ROOT, HOME / ".gemini" / "skills" / "unslop-text", dry_run))
        logs.append(link_path(ROOT, HOME / ".agents" / "skills" / "unslop-text", dry_run))
        logs.append(merge_json_key(HOME / ".gemini" / "antigravity" / "mcp_config.json", "mcpServers", "unslop-text", MCP_ENTRY, dry_run))
        logs.append(merge_json_key(HOME / ".gemini" / "antigravity-cli" / "mcp_config.json", "mcpServers", "unslop-text", MCP_ENTRY, dry_run))
    elif host == "codex":
        logs.append(link_path(ROOT, HOME / ".codex" / "skills" / "unslop-text", dry_run))
    elif host == "cursor":
        logs.append(merge_json_key(HOME / ".cursor" / "mcp.json", "mcpServers", "unslop-text", MCP_ENTRY, dry_run))
    elif host == "opencode":
        logs.append(
            merge_json_key(
                HOME / ".config" / "opencode" / "opencode.json",
                "mcp",
                "unslop-text",
                {"type": "local", "command": ["python3", str(ROOT / "scripts" / "unslop_mcp.py")], "enabled": True},
                dry_run,
            )
        )
    elif host == "vscode":
        logs.append(
            merge_json_key(
                pathlib.Path.cwd() / ".vscode" / "mcp.json",
                "servers",
                "unslop-text",
                {"type": "stdio", **MCP_ENTRY},
                dry_run,
            )
        )
    elif host == "windsurf":
        logs.append(merge_json_key(HOME / ".codeium" / "windsurf" / "mcp_config.json", "mcpServers", "unslop-text", MCP_ENTRY, dry_run))
    else:
        raise ValueError(f"Host không hỗ trợ: {host}")
    return logs


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Cài unslop-text (Skill + MCP + CLI) cho mọi AI coding agent.")
    p.add_argument(
        "--host",
        default="all",
        choices=["all", "claude", "antigravity", "codex", "cursor", "opencode", "vscode", "windsurf"],
    )
    p.add_argument("--install-bin", action="store_true", help="Gắn symlink ~/.local/bin/unslop để gọi lệnh 'unslop' ở mọi terminal")
    p.add_argument("--dry-run", action="store_true", help="Chỉ xem kế hoạch, không ghi đĩa")
    args = p.parse_args(argv)

    hosts = ["claude", "antigravity", "codex", "cursor", "opencode", "vscode"] if args.host == "all" else [args.host]
    exit_code = 0
    for h in hosts:
        try:
            for line in install_host(h, args.dry_run):
                print(line)
        except ValueError as exc:
            print(f"[ERROR] {h}: {exc}", file=sys.stderr)
            exit_code = 1

    if args.install_bin:
        print(link_path(ROOT / "bin" / "unslop", HOME / ".local" / "bin" / "unslop", args.dry_run))

    if exit_code == 0:
        print(f"\n★ Hoàn tất! Thả 1 sao ủng hộ unslop-text (Teddy100x / AgentSea Labs): {REPO_URL}  |  unslop star")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
