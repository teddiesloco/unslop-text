#!/usr/bin/env python3
"""
unslop_mcp.py — Máy chủ MCP stdio chuẩn JSON-RPC 2.0 cho unslop-text v5.0.0.

Zero-dependency (chỉ dùng thư viện chuẩn Python 3.10+).
Hỗ trợ cả 2 kiểu khung truyền stdio: newline-delimited JSON và Content-Length header.

10 công cụ được mở:
  1. unslop_lint             — Chấm SlopScore 0–100 trên 7 chiều + evidence spans
  2. unslop_gate             — Chạy 5 Cổng Xuất Bản + 3 Vùng Đỏ
  3. unslop_clean            — Dọn rác kỹ thuật an toàn (H3/H4/H6)
  4. unslop_extract_voice    — Trích xuất Hồ Sơ Giọng định lượng từ bài mẫu
  5. unslop_platform_hint    — Ước lượng xu hướng kiểu nền tảng N1–N10
  6. unslop_rewrite_plan     — Sinh kế hoạch + prompt biên tập 2 lượt
  7. unslop_list_voices      — Tra cứu 82 giọng văn theo mã hoặc từ khóa
  8. unslop_list_rules       — Liệt kê luật kiểm định từ rules/rules.json
  9. unslop_list_archetypes  — Tra cứu 8 khuôn viết & spacing (AR-01..AR-08)
  10. unslop_match_archetype — Đo độ khớp spacing/nhịp & gợi ý ảnh đi kèm
"""
from __future__ import annotations

import json
import pathlib
import sys
from typing import Any

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import unslop_core as core  # noqa: E402

PROTOCOL_VERSION = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "unslop_lint",
        "description": "Chấm SlopScore 0–100 trên 7 chiều (artifacts, lexical, syntax, cadence, redundancy, formatting, human_counterweight) kèm vị trí bằng chứng từng dòng.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Nội dung văn bản hoặc HTML cần kiểm tra."},
                "genre": {
                    "type": "string",
                    "enum": ["general", "administrative", "technical", "social", "sales", "academic", "english"],
                    "default": "general",
                },
                "is_html": {"type": "boolean", "default": False},
                "fail_above": {"type": "integer", "default": 40},
                "voice_profile": {"type": "object", "description": "Hồ sơ giọng JSON (tùy chọn)."},
            },
            "required": ["text"],
        },
    },
    {
        "name": "unslop_gate",
        "description": "Chạy 5 Cổng Xuất Bản (Nguyên liệu thật, Bộ lọc slop 7 chiều, Mở bài 3 giây, Kỹ thuật & 3 Vùng Đỏ, Phán quyết).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "genre": {
                    "type": "string",
                    "enum": ["general", "administrative", "technical", "social", "sales", "academic", "english"],
                    "default": "social",
                },
                "is_html": {"type": "boolean", "default": False},
            },
            "required": ["text"],
        },
    },
    {
        "name": "unslop_clean",
        "description": "Dọn tự động chỉ các rác kỹ thuật an toàn (thẻ <think>, dấu trích nguồn công cụ AI, lời mở/kết trợ lý), không làm đổi nghĩa.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    },
    {
        "name": "unslop_extract_voice",
        "description": "Trích xuất Hồ Sơ Giọng định lượng (Style Fingerprint) từ 1..N văn bản mẫu do người dùng tự viết.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "samples": {"type": "array", "items": {"type": "string"}, "minItems": 1},
                "name": {"type": "string", "default": "custom-voice"},
            },
            "required": ["samples"],
        },
    },
    {
        "name": "unslop_platform_hint",
        "description": "Ước lượng xu hướng kiểu nền tảng N1–N10 dựa trên tổ hợp thói quen viết (kèm cảnh báo không phải bằng chứng tác giả).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "genre": {"type": "string", "default": "general"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "unslop_rewrite_plan",
        "description": "Phân tích bản nháp và sinh prompt biên tập 2 lượt (Two-Pass Rewrite) có danh sách bằng chứng từng dòng.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "mode": {"type": "string", "default": "sua"},
                "genre": {"type": "string", "default": "general"},
                "voice_code": {"type": "string"},
                "voice_profile": {"type": "object"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "unslop_list_voices",
        "description": "Liệt kê hoặc tìm kiếm trong danh mục 82 mã giọng văn tiếng Việt & tiếng Anh.",
        "inputSchema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Mã giọng (VD: HC-03, DN-04, CN-11) hoặc từ khóa."}},
        },
    },
    {
        "name": "unslop_list_rules",
        "description": "Tra cứu danh mục luật chống văn AI từ rules/rules.json, có thể lọc theo chiều.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "dimension": {
                    "type": "string",
                    "enum": ["artifacts", "lexical", "syntax", "formatting"],
                }
            },
        },
    },
    {
        "name": "unslop_list_archetypes",
        "description": "Liệt kê 8 khuôn viết, spacing, hình ảnh và cơ chế tâm lý viral (AR-01..AR-08).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Mã AR-01..AR-08 hoặc từ khóa (tùy chọn)."}
            },
        },
    },
    {
        "name": "unslop_match_archetype",
        "description": "Đo độ dài đoạn, spacing, CV nhịp câu, emoji và kết bài của văn bản rồi đối chiếu với 8 Archetype để gợi ý chỉnh hơi thở & ảnh đi kèm.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "target_id": {"type": "string", "description": "Mã khuôn mục tiêu như AR-01..AR-08 (tùy chọn)."},
            },
            "required": ["text"],
        },
    },
]


def call_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "unslop_lint":
        raw = str(arguments["text"])
        is_html = bool(arguments.get("is_html", False))
        plain = core.extract_plain_text_from_html(raw) if is_html else raw
        return core.analyze_text(
            plain,
            label="mcp-input",
            genre=str(arguments.get("genre", "general")),
            voice_profile=arguments.get("voice_profile") or {},
            raw_html=(raw if is_html else None),
            fail_above=int(arguments.get("fail_above", 40)),
        )
    if name == "unslop_gate":
        raw = str(arguments["text"])
        is_html = bool(arguments.get("is_html", False))
        plain = core.extract_plain_text_from_html(raw) if is_html else raw
        return core.run_publish_gate(
            plain,
            label="mcp-input",
            genre=str(arguments.get("genre", "social")),
            raw_html=(raw if is_html else None),
        )
    if name == "unslop_clean":
        cleaned, changes = core.clean_safe_artifacts(str(arguments["text"]))
        return {"cleaned_text": cleaned, "changes": changes, "changed": cleaned != str(arguments["text"])}
    if name == "unslop_extract_voice":
        samples = [str(s) for s in arguments.get("samples", [])]
        return core.extract_voice_fingerprint(samples, name=str(arguments.get("name", "custom-voice")))
    if name == "unslop_platform_hint":
        rep = core.analyze_text(str(arguments["text"]), genre=str(arguments.get("genre", "general")))
        return {"slop_score": rep["slop_score"], "band": rep["band"], "platform_hint": rep["platform_hint"]}
    if name == "unslop_rewrite_plan":
        text = str(arguments["text"])
        genre = str(arguments.get("genre", "general"))
        vp = arguments.get("voice_profile") or {}
        rep = core.analyze_text(text, genre=genre, voice_profile=vp)
        prompt = core.build_rewrite_prompt(
            text, rep, mode=str(arguments.get("mode", "sua")),
            voice_code=arguments.get("voice_code"), voice_profile=(vp or None),
        )
        return {"slop_score": rep["slop_score"], "findings_count": rep["total_findings"], "prompt": prompt}
    if name == "unslop_list_voices":
        q = arguments.get("query")
        voices = core.find_voice(str(q)) if q else core.list_voices()
        return {"count": len(voices), "voices": voices}
    if name == "unslop_list_rules":
        data = core.load_rules()
        dim = arguments.get("dimension")
        rules = [r for r in data["rules"] if (not dim or r["dimension"] == dim)]
        return {"count": len(rules), "genres": list(data["genres"].keys()), "rules": rules}
    if name == "unslop_list_archetypes":
        ars = core.load_archetypes().get("archetypes", [])
        q = str(arguments.get("query") or "").strip().lower()
        if q:
            ars = [a for a in ars if q == a["id"].lower() or q in a["name"].lower() or any(q in u.lower() for u in a["use_cases"])]
        return {"count": len(ars), "archetypes": ars}
    if name == "unslop_match_archetype":
        return core.match_archetype(str(arguments["text"]), target_id=arguments.get("target_id"))
    raise ValueError(f"Không tồn tại tool MCP: {name}")


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "unslop-text", "version": core.VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        tname = params.get("name", "")
        targs = params.get("arguments") or {}
        try:
            result = call_tool(tname, targs)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Lỗi khi chạy {tname}: {exc}"}],
                    "isError": True,
                },
            }
    if req_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def _read_message(stream: Any) -> tuple[Any, bool]:
    """Đọc 1 JSON-RPC message; hỗ trợ cả newline-JSON và block header Content-Length."""
    while True:
        first = stream.readline()
        if not first:
            return None, False
        stripped = first.strip()
        if not stripped:
            continue
        if stripped.startswith(b"{") or stripped.startswith(b"["):
            return json.loads(stripped.decode("utf-8")), False
        # Đọc block HTTP-style headers (hỗ trợ Content-Type đứng trước Content-Length)
        headers: dict[str, str] = {}
        line = first
        while True:
            if not line or line in {b"\r\n", b"\n"}:
                break
            if b":" in line:
                k, v = line.decode("ascii", errors="ignore").split(":", 1)
                headers[k.strip().lower()] = v.strip()
            line = stream.readline()
        if "content-length" not in headers:
            raise ValueError("Thiếu header Content-Length trong gói MCP stdio.")
        length = int(headers["content-length"])
        body = stream.read(length)
        if len(body) < length:
            return None, True
        return json.loads(body.decode("utf-8")), True


def _write_message(stream: Any, payload: dict[str, Any], use_content_length: bool) -> None:
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if use_content_length:
        header = f"Content-Length: {len(raw)}\r\n\r\n".encode("ascii")
        stream.write(header + raw)
    else:
        stream.write(raw + b"\n")
    stream.flush()


def serve_stdio() -> int:
    in_buf = sys.stdin.buffer
    out_buf = sys.stdout.buffer
    while True:
        use_cl = False
        try:
            msg, use_cl = _read_message(in_buf)
        except Exception as exc:
            _write_message(out_buf, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}, False)
            continue
        if msg is None:
            break
        if not isinstance(msg, dict):
            _write_message(out_buf, {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request: expected JSON object"}}, use_cl)
            continue
        try:
            resp = handle_request(msg)
        except Exception as exc:
            resp = {"jsonrpc": "2.0", "id": msg.get("id"), "error": {"code": -32603, "message": f"Internal error: {exc}"}}
        if resp is not None:
            _write_message(out_buf, resp, use_cl)
    return 0


if __name__ == "__main__":
    sys.exit(serve_stdio())
