#!/usr/bin/env python3
"""
unslop_lint.py — Cổng linter tương thích ngược cho unslop-text v5.0.0.

Dùng nhanh:
    python3 scripts/unslop_lint.py <file|dir> [--genre social|sales|administrative|technical|academic|english]
    python3 scripts/unslop_lint.py -            # đọc từ stdin
    python3 scripts/unslop_lint.py --demo       # chạy ví dụ tự kiểm

Hàm `check_slop(text, genre='general') -> list[str]` giữ tương thích cho các script import trực tiếp.
"""
from __future__ import annotations

import pathlib
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import unslop_cli as cli  # noqa: E402
import unslop_core as core  # noqa: E402


def check_slop(text: str, genre: str = "general") -> list[str]:
    """Trả về danh sách cảnh báo dạng chuỗi ngắn (tương thích ngược với v4)."""
    rep = core.analyze_text(text, genre=genre)
    sev_icon = {"error": "❌", "warn": "⚠️", "info": "ℹ️"}
    out: list[str] = []
    for f in rep["findings"]:
        icon = sev_icon.get(f["severity"], "•")
        out.append(f"{icon} [{f['code']}/{f['dimension']}] L{f['line']}:{f['col']} {f['label']} — {f['snippet']!r}")
    return out


def lint(text: str, label: str = "<văn bản>", genre: str = "general") -> int:
    rep = core.analyze_text(text, label=label, genre=genre)
    print(core.format_report_text(rep))
    return 0 if rep["passed"] else 1


def main(argv: list[str] | None = None) -> int:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    if not raw_args:
        print(__doc__.strip())
        return 0
    if raw_args[0] in {"-h", "--help"}:
        return cli.main(["lint", "--help"])
    # Cho phép truyền thẳng flag của subcommand `lint`
    return cli.main(["lint", *raw_args])


if __name__ == "__main__":
    sys.exit(main())
