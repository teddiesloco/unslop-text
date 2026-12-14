#!/usr/bin/env python3
"""
unslop_core.py — Lõi phân tích, chấm điểm 7 chiều, cổng xuất bản 5 bước,
dọn rác kỹ thuật an toàn và trích xuất hồ sơ giọng cho unslop-text v5.0.0.

Chạy 100% bằng thư viện chuẩn Python 3.10+ (zero external dependencies).
"""
from __future__ import annotations

import html as html_lib
import json
import math
import pathlib
import re
import statistics
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections import Counter
from typing import Any

VERSION = "5.0.0"
ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "rules" / "rules.json"
ARCHETYPES_PATH = ROOT / "rules" / "archetypes.json"
VOICES_INDEX_PATH = ROOT / "references" / "giong-viet.md"

VI_CHAR_RE = re.compile(
    r"[ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]",
    re.IGNORECASE,
)
WORD_RE = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*", re.UNICODE)
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
BOLD_MID_RE = re.compile(r"[^\s*#>\-•]\s+\*\*[^*\n]{2,45}\*\*\s+[^\s*]")
BOLD_BULLET_RE = re.compile(r"^\s*(?:[-*•]|\d+\.)\s+\*\*[^*\n]{2,40}:?\*\*", re.MULTILINE)
TITLE_CASE_HEADING_RE = re.compile(r"^\s*#{1,4}\s+([A-ZÀ-Ỹ][a-zà-ỹ]+(?:\s+[A-ZÀ-Ỹ][a-zà-ỹ]+){3,})\s*$", re.MULTILINE)
NUMBER_UNIT_RE = re.compile(
    r"\b\d+(?:[.,]\d+)?\s*(?:%|triệu|tỷ|nghìn|ngàn|đồng|vnđ|vnd|usd|đ|k|tr|giờ|tiếng|phút|giây|ngày|tuần|tháng|năm|cm|mm|m|km|kg|g|gb|mb|hz|kwh|v|a|h\b)",
    re.IGNORECASE,
)
TIME_DATE_RE = re.compile(r"\b(?:\d{1,2}h(?:\d{2})?|\d{1,2}/\d{1,2}(?:/\d{2,4})?|\d{1,2}:\d{2})\b")
QUOTE_RE = re.compile(r'["“][^"”\n]{6,120}["”]')
HOOK_BAD_RE = re.compile(
    r"^\s*(?:chào (?:các bạn|cả nhà|mọi người)|xin chào|hôm nay (?:tôi|mình|em) (?:sẽ |muốn )?(?:chia sẻ|giới thiệu|nói về)|bài viết này (?:sẽ |nhằm )|trong (?:kỷ nguyên|thời đại|bối cảnh|thế giới))",
    re.IGNORECASE,
)

SUPPORTED_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".docx",
}
SKIP_DIRS = {".git", "node_modules", "dist", "build", "__pycache__", ".venv", "venv", ".next"}


def load_rules(rules_path: pathlib.Path | None = None) -> dict[str, Any]:
    path = rules_path or RULES_PATH
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_archetypes(path: pathlib.Path | None = None) -> dict[str, Any]:
    p = path or ARCHETYPES_PATH
    with p.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def match_archetype(text: str, target_id: str | None = None) -> dict[str, Any]:
    """Đo spacing, độ dài đoạn, nhịp câu, emoji và kết bài để đối chiếu với 8 Archetype (AR-01..AR-08)."""
    data = load_archetypes()
    archetypes = data.get("archetypes", [])
    rep = analyze_text(text, label="archetype-check", genre="social")
    has_double_nl = bool(re.search(r"\n\s*\n", text))
    if has_double_nl:
        blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip() and not re.match(r"^[-=*_]{3,}$", b.strip())]
        paras = [{"text": b, "word_count": len(WORD_RE.findall(b))} for b in blocks]
    else:
        paras = split_paragraphs(text)
    words = rep["metrics"].get("total_words", 0)
    avg_pw = round(words / max(1, len(paras)), 1)
    avg_sw = rep["metrics"].get("mean_sentence_words", 0.0)
    cv = rep["metrics"].get("cv_sentence_words", 0.0)
    emojis = rep["metrics"].get("emoji_count", 0)
    ends_q = bool(paras and paras[-1]["text"].strip().endswith("?"))

    scored: list[dict[str, Any]] = []
    for ar in archetypes:
        mt = ar["metrics_target"]
        score = 100
        gaps: list[str] = []

        lo_w, hi_w = mt["median_words"]
        if words < lo_w:
            score -= 15
            gaps.append(f"Độ dài bài ({words} từ) ngắn hơn vùng khuyến nghị ({lo_w}–{hi_w} từ).")
        elif words > hi_w:
            score -= 12
            gaps.append(f"Độ dài bài ({words} từ) vượt vùng khuyến nghị ({lo_w}–{hi_w} từ).")

        lo_p, hi_p = mt["avg_para_words"]
        if avg_pw < lo_p or avg_pw > hi_p:
            score -= 20
            gaps.append(f"Độ dài đoạn TB ({avg_pw} từ) lệch nhịp chuẩn {ar['id']} ({lo_p}–{hi_p} từ/đoạn).")

        lo_s, hi_s = mt["avg_sentence_words"]
        if avg_sw and (avg_sw < lo_s or avg_sw > hi_s):
            score -= 15
            gaps.append(f"Độ dài câu TB ({avg_sw} từ) ngoài khung ({lo_s}–{hi_s} từ/câu).")

        if rep["metrics"].get("sentence_count", 0) >= 4 and cv < mt["cv_min"]:
            score -= 15
            gaps.append(f"Biến thiên nhịp câu CV={cv:.2f} thấp hơn mức tối thiểu {mt['cv_min']}.")

        if mt.get("double_newline_spacing") and len(paras) >= 2 and not has_double_nl:
            score -= 15
            gaps.append("Thiếu dòng trống ngăn cách giữa các đoạn (spacing bí mắt trên điện thoại).")

        if emojis > mt["emoji_max"]:
            score -= 10
            gaps.append(f"Số emoji ({emojis}) vượt trần của {ar['id']} (tối đa {mt['emoji_max']}).")

        if (not mt.get("ends_with_question", False)) and ends_q:
            score -= 10
            gaps.append("Bài kết bằng dấu hỏi '?' — nên kết bằng câu chốt tĩnh hoặc bước hành động cụ thể.")

        scored.append({
            "id": ar["id"],
            "name": ar["name"],
            "fit_score": max(0, score),
            "gaps": gaps,
            "spacing_and_layout": ar["spacing_and_layout"],
            "visual_language": ar["visual_language"],
            "hook_pattern": ar["hook_pattern"],
            "psychology_insight": ar["psychology_insight"],
        })

    scored.sort(key=lambda x: -x["fit_score"])
    selected = None
    if target_id:
        for item in scored:
            if item["id"].lower() == target_id.strip().lower():
                selected = item
                break
        if selected is None:
            raise ValueError(f"Không tìm thấy Archetype: {target_id}")
    else:
        selected = scored[0]

    return {
        "measured": {
            "words": words,
            "paragraphs": len(paras),
            "avg_para_words": avg_pw,
            "avg_sentence_words": avg_sw,
            "cv": cv,
            "double_newline_spacing": has_double_nl,
            "emoji_count": emojis,
            "ends_with_question": ends_q,
            "slop_score": rep["slop_score"],
        },
        "best_match": scored[0],
        "selected": selected,
        "ranking": [{"id": s["id"], "name": s["name"], "fit_score": s["fit_score"]} for s in scored],
    }


def load_user_config(config_path: pathlib.Path | str | None = None) -> dict[str, Any]:
    if not config_path:
        default_rc = pathlib.Path.cwd() / ".unsloprc.json"
        if not default_rc.exists():
            return {}
        config_path = default_rc
    p = pathlib.Path(config_path)
    if not p.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp cấu hình: {p}")
    with p.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_voice_profile(voice_path: pathlib.Path | str | None = None) -> dict[str, Any]:
    if not voice_path:
        return {}
    p = pathlib.Path(voice_path)
    if not p.exists():
        raise FileNotFoundError(f"Không tìm thấy hồ sơ giọng: {p}")
    with p.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def extract_plain_text_from_html(raw_html: str) -> str:
    cleaned = re.sub(r"<!--[\s\S]*?-->", "\n", raw_html)
    cleaned = re.sub(r"<(script|style|noscript|svg)\b[^>]*>[\s\S]*?</\1>", "\n", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(
        r"</(?:p|div|section|article|header|footer|main|aside|li|h[1-6]|blockquote|tr|dt|dd)>|<br\s*/?>",
        "\n",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = html_lib.unescape(cleaned)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in cleaned.splitlines()]
    return "\n\n".join(ln for ln in lines if ln)


def extract_plain_text_from_docx(path: pathlib.Path, max_xml_bytes: int = 25 * 1024 * 1024) -> str:
    with zipfile.ZipFile(path, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            raise ValueError(f"Tệp DOCX không hợp lệ (thiếu word/document.xml): {path}")
        info = zf.getinfo("word/document.xml")
        if info.file_size > max_xml_bytes:
            raise ValueError(f"word/document.xml vượt giới hạn an toàn ({info.file_size:,} B > {max_xml_bytes:,} B)")
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    paragraphs: list[str] = []
    for p_el in root.iter():
        if p_el.tag.endswith("}p"):
            chunks = [t_el.text for t_el in p_el.iter() if t_el.tag.endswith("}t") and t_el.text]
            joined = "".join(chunks).strip()
            if joined:
                paragraphs.append(joined)
    return "\n\n".join(paragraphs)


def read_document(path: pathlib.Path) -> tuple[str, str, bool]:
    """Đọc tệp bất kỳ được hỗ trợ → (plain_text, raw_text, is_html)."""
    ext = path.suffix.lower()
    if ext == ".docx":
        plain = extract_plain_text_from_docx(path)
        return plain, plain, False
    raw = path.read_text(encoding="utf-8", errors="replace")
    is_html = ext in {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}
    if is_html:
        return extract_plain_text_from_html(raw), raw, True
    return raw, raw, False


def collect_target_files(target: pathlib.Path) -> list[pathlib.Path]:
    if target.is_file():
        return [target]
    files: list[pathlib.Path] = []
    for p in sorted(target.rglob("*")):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS:
            files.append(p)
    return files


def detect_language(text: str) -> str:
    vi_chars = len(VI_CHAR_RE.findall(text))
    words = WORD_RE.findall(text)
    if not words:
        return "vi"
    ratio = vi_chars / max(1, len(text))
    if ratio >= 0.03:
        return "vi"
    return "en"


def line_col_from_offset(text: str, offset: int) -> tuple[int, int]:
    line = text.count("\n", 0, offset) + 1
    last_nl = text.rfind("\n", 0, offset)
    col = offset + 1 if last_nl == -1 else offset - last_nl
    return line, col


def split_paragraphs(text: str) -> list[dict[str, Any]]:
    paras: list[dict[str, Any]] = []
    idx = 0
    offset = 0
    for block in re.split(r"\n+", text):
        pos = text.find(block, offset)
        if pos == -1:
            pos = offset
        offset = pos + len(block)
        stripped = block.strip()
        if not stripped:
            continue
        # Bỏ qua heading thuần hoặc dòng ngăn cách
        if re.match(r"^[-=*_]{3,}$", stripped):
            continue
        idx += 1
        words = WORD_RE.findall(stripped)
        line, _ = line_col_from_offset(text, pos)
        paras.append({
            "index": idx,
            "line": line,
            "start": pos,
            "text": stripped,
            "word_count": len(words),
            "is_heading": stripped.startswith("#"),
        })
    return paras


def split_sentences(text: str) -> list[dict[str, Any]]:
    # Tách câu theo dấu kết thúc thực sự, tránh tách ./., số thập phân 4.0, ngày 01/7/2025
    protected = text.replace("./.", " ")
    protected = re.sub(r"(\d)\.(\d)", r"\1,\2", protected)
    sentences: list[dict[str, Any]] = []
    for para in split_paragraphs(protected):
        if para["is_heading"]:
            continue
        raw_parts = re.split(r"(?<=[.!?…])\s+", para["text"])
        for part in raw_parts:
            cleaned = re.sub(r"^[\s\-–—•*>\d.)]+", "", part).strip()
            if not cleaned:
                continue
            words = WORD_RE.findall(cleaned)
            if not words:
                continue
            sentences.append({
                "paragraph": para["index"],
                "line": para["line"],
                "text": cleaned,
                "words": words,
                "word_count": len(words),
            })
    return sentences


def _is_exempt_span(text_low: str, start: int, end: int, admin_exempts: list[str]) -> bool:
    window = text_low[max(0, start - 35): min(len(text_low), end + 35)]
    return any(ex in window for ex in admin_exempts)


def _match_regex_rules(
    text: str,
    rules_data: dict[str, Any],
    genre: str,
    lang: str,
    allowlist: set[str],
    disabled: set[str],
    extra_rules: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    genre_cfg = rules_data["genres"][genre]
    admin_exempts = [p.lower() for p in rules_data.get("admin_exempt_phrases", [])] if genre_cfg.get("exempt_admin_formulas") else []
    low = text.lower()
    raw_hits: list[dict[str, Any]] = []

    all_rules = list(rules_data.get("rules", [])) + list(extra_rules)
    for rule in all_rules:
        rid = rule["id"]
        if rid in disabled:
            continue
        genres_only = rule.get("genres_only")
        if genres_only and genre not in genres_only:
            continue
        rlang = rule.get("lang", "any")
        if rlang != "any" and rlang != lang:
            # EN_SLOP_WORDS vẫn bắt trong văn Việt vì lang='any'
            continue
        try:
            rx = re.compile(rule["pattern"], re.IGNORECASE | re.UNICODE)
        except re.error:
            continue
        for m in rx.finditer(text):
            matched = m.group(0).strip()
            if not matched:
                continue
            if matched.lower() in allowlist:
                continue
            if admin_exempts and rule["dimension"] in {"lexical", "syntax"}:
                if _is_exempt_span(low, m.start(), m.end(), admin_exempts):
                    continue
            line, col = line_col_from_offset(text, m.start())
            raw_hits.append({
                "rule_id": rid,
                "code": rule.get("code", rid),
                "dimension": rule["dimension"],
                "severity": rule.get("severity", "warn"),
                "weight": int(rule.get("weight", 5)),
                "label": rule["label"],
                "snippet": matched[:100].replace("\n", " "),
                "line": line,
                "col": col,
                "start": m.start(),
                "end": m.end(),
                "suggestion": rule.get("suggestion", ""),
            })

    # Lọc trùng span: chỉ loại trùng khi cùng mã code hoặc chồng lấp >= 70% của span ngắn hơn
    raw_hits.sort(key=lambda h: (h["start"], -(h["end"] - h["start"])))
    dedup: list[dict[str, Any]] = []
    kept_spans: list[tuple[int, int, str]] = []
    for hit in raw_hits:
        s, e, code = hit["start"], hit["end"], hit["code"]
        overlap_dup = False
        for ks, ke, kcode in kept_spans:
            inter = max(0, min(e, ke) - max(s, ks))
            if inter <= 0:
                continue
            min_len = max(1, min(e - s, ke - ks))
            if kcode == code or (inter / min_len) >= 0.7 and (abs((e - s) - (ke - ks)) <= 8):
                overlap_dup = True
                break
        if not overlap_dup:
            dedup.append({k: v for k, v in hit.items() if k not in {"start", "end"}})
            kept_spans.append((s, e, code))
    return dedup


def _analyze_cadence(
    text: str,
    paragraphs: list[dict[str, Any]],
    sentences: list[dict[str, Any]],
    genre_cfg: dict[str, Any],
    voice_profile: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    lengths = [s["word_count"] for s in sentences]
    mean_len = statistics.mean(lengths) if lengths else 0.0
    sd_len = statistics.pstdev(lengths) if len(lengths) >= 2 else 0.0
    cv = (sd_len / mean_len) if mean_len > 0 else 0.0
    min_len = min(lengths) if lengths else 0
    max_len = max(lengths) if lengths else 0
    ratio = (max_len / max(1, min_len)) if lengths else 0.0

    # 1. Nhịp câu đều tăm tắp (dài đều hoặc đều nhịp toàn bài)
    if len(lengths) >= 5 and not genre_cfg.get("exempt_short_steps"):
        min_cv = float(voice_profile.get("min_cv_cadence", genre_cfg.get("min_cv_cadence", 0.22)))
        min_sd = float(genre_cfg.get("min_sd_cadence", 3.0))
        if cv < min_cv and sd_len < min_sd:
            findings.append({
                "rule_id": "CAD_UNIFORM_RHYTHM",
                "code": "B3",
                "dimension": "cadence",
                "severity": "warn",
                "weight": 8,
                "label": f"Nhịp câu quá đều (CV={cv:.2f}, SD={sd_len:.1f}, trung bình={mean_len:.1f} từ)",
                "snippet": f"{len(lengths)} câu có độ dài từ {min_len} đến {max_len} từ",
                "line": sentences[0]["line"],
                "col": 1,
                "suggestion": "Trộn câu dài 20–30 từ gợi bối cảnh với câu ngắn 4–7 từ chốt ý (hoặc gộp câu ngắn đều bằng quan hệ nhân quả).",
            })

    # 2. Bro-poetry / Micro-staccato (3+ câu <= 8 từ đứng liền nhau)
    if not genre_cfg.get("exempt_short_steps"):
        run: list[dict[str, Any]] = []
        for s in sentences:
            if 1 <= s["word_count"] <= 8:
                run.append(s)
            else:
                if len(run) >= 3:
                    findings.append({
                        "rule_id": "CAD_BRO_POETRY",
                        "code": "B3",
                        "dimension": "cadence",
                        "severity": "warn",
                        "weight": 7,
                        "label": f"Chuỗi {len(run)} câu cụt (≤ 8 từ) nối tiếp kiểu bro-poetry",
                        "snippet": " ".join(x["text"] for x in run[:4])[:100],
                        "line": run[0]["line"],
                        "col": 1,
                        "suggestion": "Gộp các câu cùng ý bằng liên từ thật (vì, nên, nhưng, khi) và giữ 1 câu ngắn ở điểm chốt.",
                    })
                run = []
        if len(run) >= 3:
            findings.append({
                "rule_id": "CAD_BRO_POETRY",
                "code": "B3",
                "dimension": "cadence",
                "severity": "warn",
                "weight": 7,
                "label": f"Chuỗi {len(run)} câu cụt (≤ 8 từ) nối tiếp kiểu bro-poetry",
                "snippet": " ".join(x["text"] for x in run[:4])[:100],
                "line": run[0]["line"],
                "col": 1,
                "suggestion": "Gộp các câu cùng ý bằng liên từ thật (vì, nên, nhưng, khi) và giữ 1 câu ngắn ở điểm chốt.",
            })

    # 3. Anaphora overload: 3+ câu liền nhau mở bằng cùng một từ
    if len(sentences) >= 3:
        openers = [s["words"][0].lower() for s in sentences if s["words"]]
        streak = 1
        for i in range(1, len(openers)):
            if openers[i] == openers[i - 1]:
                streak += 1
                if streak == 3:
                    findings.append({
                        "rule_id": "CAD_ANAPHORA_OVERLOAD",
                        "code": "B2",
                        "dimension": "cadence",
                        "severity": "warn",
                        "weight": 5,
                        "label": f"Lặp cùng từ mở đầu '{openers[i]}' ở 3+ câu liền nhau",
                        "snippet": sentences[i - 2]["text"][:90],
                        "line": sentences[i - 2]["line"],
                        "col": 1,
                        "suggestion": "Đổi cấu trúc mở câu, gộp ý hoặc lược chủ ngữ lặp.",
                    })
            else:
                streak = 1

    # 4. Đoạn đều gạch (Slop thế hệ 2: >= 4 đoạn văn xuôi dài đều tăm tắp)
    prose_paras = [p for p in paragraphs if not p["is_heading"] and p["word_count"] >= 12]
    para_sd = statistics.pstdev([p["word_count"] for p in prose_paras]) if len(prose_paras) >= 4 else None
    if para_sd is not None and para_sd < 3.5 and not genre_cfg.get("exempt_short_steps"):
        findings.append({
            "rule_id": "CAD_UNIFORM_PARAGRAPHS",
            "code": "B3",
            "dimension": "cadence",
            "severity": "info",
            "weight": 5,
            "label": f"Độ dài các đoạn văn quá đều (SD đoạn={para_sd:.1f} trên {len(prose_paras)} đoạn)",
            "snippet": ", ".join(f"{p['word_count']} từ" for p in prose_paras[:6]),
            "line": prose_paras[0]["line"],
            "col": 1,
            "suggestion": "Phá khuôn 'đoạn đều gạch': cho có đoạn kể chi tiết dài hơn và đoạn chốt đứng riêng 1–2 câu.",
        })

    # 5. Đoạn quá dài trên mobile (khi genre bật check_mobile_paragraphs)
    max_w = int(genre_cfg.get("max_words_per_paragraph", 90))
    long_paras = [p for p in paragraphs if not p["is_heading"] and p["word_count"] > max_w]
    if genre_cfg.get("check_mobile_paragraphs") and long_paras:
        for lp in long_paras[:5]:
            findings.append({
                "rule_id": "CAD_MOBILE_LONG_PARA",
                "code": "MOB1",
                "dimension": "cadence",
                "severity": "warn",
                "weight": 5,
                "label": f"Đoạn {lp['index']} dài {lp['word_count']} từ (> {max_w} từ, khó đọc lướt trên điện thoại)",
                "snippet": lp["text"][:90],
                "line": lp["line"],
                "col": 1,
                "suggestion": f"Tách thành 2 đoạn ngắn ≤ {max_w} từ theo nhịp ngắt ý.",
            })

    stats = {
        "sentence_count": len(lengths),
        "mean_sentence_words": round(mean_len, 2),
        "sd_sentence_words": round(sd_len, 2),
        "cv_sentence_words": round(cv, 3),
        "min_sentence_words": min_len,
        "max_sentence_words": max_len,
        "max_min_ratio": round(ratio, 2),
        "paragraph_sd": round(para_sd, 2) if para_sd is not None else None,
        "long_paragraph_count": len(long_paras),
    }
    return findings, stats


def _analyze_redundancy(text: str, words: list[str], genre_cfg: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    low_words = [w.lower() for w in words]
    n = len(low_words)
    unique_n = len(set(low_words))
    root_ttr = (unique_n / math.sqrt(n)) if n > 0 else 0.0

    encoded = text.encode("utf-8")
    comp_ratio = (len(zlib.compress(encoded, level=6)) / len(encoded)) if len(encoded) >= 120 else 1.0

    # Trigram repetition
    trigrams = [" ".join(low_words[i:i + 3]) for i in range(max(0, n - 2))]
    tri_counts = Counter(trigrams)
    repeated_tris = [(ng, c) for ng, c in tri_counts.most_common(5) if c >= 4 and len(ng) >= 10]
    if n >= 80 and repeated_tris and not genre_cfg.get("exempt_admin_formulas"):
        top_ng, top_c = repeated_tris[0]
        findings.append({
            "rule_id": "RED_TRIGRAM_REPEAT",
            "code": "G10",
            "dimension": "redundancy",
            "severity": "warn",
            "weight": 5,
            "label": f"Cụm 3 từ lặp dày ({top_c} lần): '{top_ng}'",
            "snippet": top_ng,
            "line": 1,
            "col": 1,
            "suggestion": "Giảm lặp cụm từ khóa hoặc gộp các câu trùng ý.",
        })

    # Compression ratio thấp bất thường (văn bản dài >= 450 byte lặp khuôn nhiều)
    if len(encoded) >= 450 and comp_ratio < 0.36 and not genre_cfg.get("exempt_admin_formulas"):
        findings.append({
            "rule_id": "RED_LOW_ENTROPY_COMPRESS",
            "code": "RED2",
            "dimension": "redundancy",
            "severity": "info",
            "weight": 5,
            "label": f"Độ lặp cấu trúc cao bất thường (tỉ lệ nén zlib={comp_ratio:.2f} < 0.36)",
            "snippet": f"{n} từ, {unique_n} từ duy nhất (Root-TTR={root_ttr:.2f})",
            "line": 1,
            "col": 1,
            "suggestion": "Cắt các câu diễn giải lặp lại cùng một ý bằng cách nói gần giống nhau.",
        })

    return findings, {
        "total_words": n,
        "unique_words": unique_n,
        "root_ttr": round(root_ttr, 2),
        "compression_ratio": round(comp_ratio, 3),
        "repeated_trigrams": repeated_tris,
    }


def _analyze_formatting(
    text: str,
    genre_cfg: dict[str, Any],
    voice_profile: dict[str, Any],
    lang: str,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    findings: list[dict[str, Any]] = []

    # 1. Bôi đậm giữa câu (D1)
    for m in BOLD_MID_RE.finditer(text):
        line, col = line_col_from_offset(text, m.start())
        findings.append({
            "rule_id": "FMT_BOLD_MID_SENTENCE",
            "code": "D1",
            "dimension": "formatting",
            "severity": "warn",
            "weight": 4,
            "label": "Bôi đậm trang trí rải rác giữa câu",
            "snippet": m.group(0).strip()[:80],
            "line": line,
            "col": col,
            "suggestion": "Bỏ bôi đậm giữa câu văn xuôi; chỉ bôi đậm tiêu đề hoặc nhãn thật sự cần.",
        })
        break

    # 2. Gạch đầu dòng nhãn đậm dày (D2)
    bold_bullets = list(BOLD_BULLET_RE.finditer(text))
    if len(bold_bullets) >= 3:
        line, col = line_col_from_offset(text, bold_bullets[0].start())
        findings.append({
            "rule_id": "FMT_BOLD_LABEL_BULLETS",
            "code": "D2",
            "dimension": "formatting",
            "severity": "warn",
            "weight": 5,
            "label": f"Lạm dụng danh sách gạch đầu dòng có nhãn in đậm ({len(bold_bullets)} dòng)",
            "snippet": bold_bullets[0].group(0).strip()[:80],
            "line": line,
            "col": col,
            "suggestion": "Gộp thành 2–3 đoạn văn xuôi nếu không phải bảng thông số hay bước thao tác thật.",
        })

    # 3. Tiêu đề Viết Hoa Từng Chữ (D3 — tiếng Việt)
    if lang == "vi":
        tc = TITLE_CASE_HEADING_RE.search(text)
        if tc:
            line, col = line_col_from_offset(text, tc.start())
            findings.append({
                "rule_id": "FMT_TITLE_CASE_VI",
                "code": "D3",
                "dimension": "formatting",
                "severity": "info",
                "weight": 3,
                "label": "Tiêu đề tiếng Việt viết hoa từng chữ kiểu tiếng Anh",
                "snippet": tc.group(0).strip()[:80],
                "line": line,
                "col": col,
                "suggestion": "Chỉ viết hoa chữ cái đầu câu và tên riêng theo chuẩn tiếng Việt.",
            })

    # 4. Lạm dụng dấu gạch ngang dài em-dash (B6)
    em_dashes = [m.start() for m in re.finditer(r"—", text)]
    allow_em_dash = bool(voice_profile.get("uses_em_dash", False))
    if len(em_dashes) >= 2 and not allow_em_dash:
        line, col = line_col_from_offset(text, em_dashes[0])
        findings.append({
            "rule_id": "FMT_EM_DASH",
            "code": "B6",
            "dimension": "formatting",
            "severity": "warn",
            "weight": 4 if len(em_dashes) == 2 else 6,
            "label": f"Lạm dụng dấu gạch ngang dài '—' ({len(em_dashes)} lần)",
            "snippet": text[max(0, em_dashes[0] - 25): min(len(text), em_dashes[0] + 35)].replace("\n", " "),
            "line": line,
            "col": col,
            "suggestion": "Thay bằng dấu phẩy, ngoặc đơn hoặc tách thành câu mới.",
        })

    # 5. Lạm dụng dấu hai chấm trong văn xuôi (dấu hiệu thay thế em-dash 2026)
    prose_colons = re.findall(r"[^\n:#]{12,}:[ \t]+[^\n]{8,}", text)
    if len(prose_colons) >= 6 and not genre_cfg.get("exempt_admin_formulas") and not genre_cfg.get("exempt_short_steps"):
        findings.append({
            "rule_id": "FMT_COLON_OVERUSE_2026",
            "code": "B6",
            "dimension": "formatting",
            "severity": "info",
            "weight": 4,
            "label": f"Mật độ dấu hai chấm giải thích cao ({len(prose_colons)} dòng)",
            "snippet": prose_colons[0].strip()[:80],
            "line": 1,
            "col": 1,
            "suggestion": "Chuyển bớt cấu trúc 'Nhãn: giải thích' thành câu văn xuôi tự nhiên.",
        })

    # 6. Emoji flood & emoji đầu dòng
    emojis = EMOJI_RE.findall(text)
    bullet_emoji_lines = sum(
        1 for ln in text.splitlines() if re.match(r"^\s*[\U0001F300-\U0001FAFF\u2600-\u27BF]", ln)
    )
    max_e = int(voice_profile.get("max_emoji_total", genre_cfg.get("max_emoji_total", 4)))
    max_eb = int(genre_cfg.get("max_emoji_bullet_lines", 2))
    if len(emojis) > max_e or (max_eb >= 0 and bullet_emoji_lines > max_eb):
        findings.append({
            "rule_id": "FMT_EMOJI_BULLETS",
            "code": "D3",
            "dimension": "formatting",
            "severity": "warn",
            "weight": 6,
            "label": f"Emoji công nghiệp ({len(emojis)} emoji, {bullet_emoji_lines} dòng mở bằng icon)",
            "snippet": "".join(emojis[:10]),
            "line": 1,
            "col": 1,
            "suggestion": f"Cắt giảm emoji xuống tối đa {max_e} điểm nhấn; bỏ icon đầu đề mục.",
        })

    return findings, {
        "em_dash_count": len(em_dashes),
        "emoji_count": len(emojis),
        "emoji_bullet_lines": bullet_emoji_lines,
        "bold_bullet_count": len(bold_bullets),
    }


def _compute_human_counterweight(
    text: str,
    rules_data: dict[str, Any],
    genre_cfg: dict[str, Any],
    lang: str,
) -> tuple[int, list[str]]:
    """Điểm thưởng cho tín hiệu giọng người thật (giá trị âm để trừ vào slop thô, tối đa -18)."""
    bonus = 0
    signals: list[str] = []
    low = text.lower()

    nums = NUMBER_UNIT_RE.findall(text)
    times = TIME_DATE_RE.findall(text)
    if nums or times:
        pts = min(8, (len(nums) + len(times)) * 2)
        bonus += pts
        signals.append(f"có {len(nums) + len(times)} số liệu/mốc thời gian cụ thể (-{pts})")

    quotes = QUOTE_RE.findall(text)
    if quotes:
        pts = min(4, len(quotes) * 2)
        bonus += pts
        signals.append(f"có trích dẫn trực tiếp (-{pts})")

    if lang == "vi" and genre_cfg.get("human_particle_bonus"):
        particles = rules_data.get("human_signals", {}).get("vi_final_particles", [])
        hit_p = [p for p in particles if re.search(rf"\b{re.escape(p)}\b", low)]
        if hit_p:
            pts = min(4, len(hit_p))
            bonus += pts
            signals.append(f"tiểu từ tự nhiên ({', '.join(hit_p[:4])}) (-{pts})")

        redups = rules_data.get("human_signals", {}).get("vi_reduplicatives", [])
        hit_r = [r for r in redups if r in low]
        if hit_r:
            pts = min(4, len(hit_r) * 2)
            bonus += pts
            signals.append(f"từ láy tiếng Việt ({', '.join(hit_r[:3])}) (-{pts})")

    return min(18, bonus), signals


def _infer_platform(findings: list[dict[str, Any]], rules_data: dict[str, Any]) -> dict[str, Any]:
    rule_ids = {f["rule_id"] for f in findings}
    scored: list[tuple[int, str, str, list[str]]] = []
    for code, info in rules_data.get("platform_signatures", {}).items():
        matched = [sig for sig in info.get("signals", []) if sig in rule_ids]
        if matched:
            scored.append((len(matched), code, info["name"], matched))
    scored.sort(reverse=True)
    if not scored:
        return {
            "leaning": None,
            "confidence": "none",
            "matched_signals": [],
            "disclaimer": "Không đủ căn cứ để đoán xu hướng kiểu nền tảng; đây chỉ là thống kê thói quen viết, không chứng minh tác giả.",
        }
    top_cnt, top_code, top_name, top_matched = scored[0]
    has_hard_tech = any(s.startswith(("H3_", "H6_")) for s in top_matched)
    if has_hard_tech and top_cnt >= 2:
        conf = "cao"
    elif top_cnt >= 3:
        conf = "vừa"
    else:
        conf = "thấp"
    return {
        "leaning": top_code,
        "name": top_name,
        "confidence": conf,
        "matched_signals": top_matched,
        "alternatives": [{"code": c, "name": n, "hits": cnt} for cnt, c, n, _ in scored[1:3]],
        "disclaimer": "Đây là ước lượng theo thói quen trình bày và cú pháp, không phải bằng chứng chứng minh công cụ hay người viết; không dùng để buộc tội.",
    }


def analyze_text(
    text: str,
    *,
    label: str = "<văn bản>",
    genre: str = "general",
    rules_data: dict[str, Any] | None = None,
    user_config: dict[str, Any] | None = None,
    voice_profile: dict[str, Any] | None = None,
    raw_html: str | None = None,
    fail_above: int = 40,
) -> dict[str, Any]:
    rules = rules_data or load_rules()
    cfg = user_config or {}
    vp = voice_profile or {}

    if genre not in rules["genres"]:
        raise ValueError(f"Thể loại không hợp lệ: {genre!r}. Chọn một trong: {', '.join(rules['genres'])}")

    normalized = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")
    genre_cfg = rules["genres"][genre]
    lang = "en" if genre == "english" else detect_language(normalized)
    words = WORD_RE.findall(normalized)
    paragraphs = split_paragraphs(normalized)
    sentences = split_sentences(normalized)

    allowlist = {w.lower() for w in cfg.get("allowlist", [])} | {w.lower() for w in vp.get("allowlist", [])}
    disabled = set(cfg.get("disable_rules", []))
    extra_rules = cfg.get("custom_rules", [])

    if not normalized.strip():
        return {
            "version": VERSION,
            "label": label,
            "genre": genre,
            "language": lang,
            "slop_score": 0,
            "humanity_score": 100,
            "band": "Trống",
            "passed": True,
            "fail_above": fail_above,
            "hard_errors": 0,
            "total_findings": 0,
            "dimensions": {d: 0 for d in ("artifacts", "lexical", "syntax", "cadence", "redundancy", "formatting", "human_counterweight")},
            "findings": [],
            "human_signals": [],
            "metrics": {"total_words": 0, "sentence_count": 0, "paragraph_count": 0},
            "platform_hint": _infer_platform([], rules),
        }

    findings: list[dict[str, Any]] = []
    findings.extend(_match_regex_rules(normalized, rules, genre, lang, allowlist, disabled, extra_rules))

    cad_findings, cad_stats = _analyze_cadence(normalized, paragraphs, sentences, genre_cfg, vp)
    findings.extend(cad_findings)

    red_findings, red_stats = _analyze_redundancy(normalized, words, genre_cfg)
    findings.extend(red_findings)

    fmt_findings, fmt_stats = _analyze_formatting(normalized, genre_cfg, vp, lang)
    findings.extend(fmt_findings)

    # Kiểm tra mở bài 3 giây cho social/sales
    if genre_cfg.get("check_hook_3s") and paragraphs:
        first_two = "\n".join(p["text"] for p in paragraphs[:2])
        if HOOK_BAD_RE.search(first_two):
            findings.append({
                "rule_id": "GATE_WEAK_HOOK_3S",
                "code": "G3-HOOK",
                "dimension": "lexical",
                "severity": "warn",
                "weight": 8,
                "label": "Mở bài 3 giây yếu (dọn họng / chào sáo ở 2 dòng đầu)",
                "snippet": paragraphs[0]["text"][:90],
                "line": paragraphs[0]["line"],
                "col": 1,
                "suggestion": "Cắt câu chào/dọn đường; mở thẳng bằng nghịch lý, con số thật hoặc nỗi đau cụ thể.",
            })

    # Kiểm tra kỹ thuật HTML nếu có raw_html
    html_checks: dict[str, Any] = {}
    if raw_html is not None:
        has_lang_vi = bool(re.search(r'<html[^>]+lang=["\']vi', raw_html, re.IGNORECASE))
        has_purple_grad = bool(re.search(r"linear-gradient\([^)]*(?:#6366f1|#7c3aed|#8b5cf6|purple|violet)", raw_html, re.IGNORECASE))
        html_checks = {"has_lang_vi": has_lang_vi, "has_purple_gradient": has_purple_grad}
        if has_purple_grad:
            findings.append({
                "rule_id": "HTML_PURPLE_GRADIENT",
                "code": "VIS1",
                "dimension": "formatting",
                "severity": "warn",
                "weight": 5,
                "label": "Phát hiện gradient tím khuôn AI trong HTML/CSS",
                "snippet": "linear-gradient(...purple/indigo...)",
                "line": 1,
                "col": 1,
                "suggestion": "Dùng bảng màu có chủ đích, nền sáng sạch hoặc tối rõ tương phản, bỏ gradient tím mặc định.",
            })

    # Tổng hợp điểm theo 7 chiều
    dim_raw: dict[str, int] = {
        "artifacts": 0,
        "lexical": 0,
        "syntax": 0,
        "cadence": 0,
        "redundancy": 0,
        "formatting": 0,
    }
    for f in findings:
        d = f["dimension"]
        if d in dim_raw:
            dim_raw[d] += int(f.get("weight", 5))

    human_bonus, human_signals = _compute_human_counterweight(normalized, rules, genre_cfg, lang)
    total_raw = sum(dim_raw.values())
    word_count = max(1, len(words))

    # Chuẩn hóa mật độ về khung 300 từ (bài ngắn < 100 từ không bị khuếch đại vô lý quá 1.5x)
    scale = min(1.5, 300.0 / max(100.0, float(word_count)))
    scaled_score = round(total_raw * scale) - human_bonus
    slop_score = max(0, min(100, int(scaled_score)))
    humanity_score = 100 - slop_score

    if slop_score <= 20:
        band = "Tự nhiên"
    elif slop_score <= 45:
        band = "Có vài dấu vết"
    elif slop_score <= 70:
        band = "Giọng máy rõ"
    else:
        band = "Nặng mùi máy"

    hard_errors = sum(1 for f in findings if f["severity"] == "error")
    passed = (slop_score <= fail_above) and (hard_errors == 0)

    # Sắp xếp findings: error -> warn -> info, rồi theo dòng
    sev_order = {"error": 0, "warn": 1, "info": 2}
    findings.sort(key=lambda f: (sev_order.get(f["severity"], 9), f["line"], f["col"]))

    metrics = {
        "total_words": len(words),
        "paragraph_count": len(paragraphs),
        **cad_stats,
        **red_stats,
        **fmt_stats,
        **html_checks,
    }
    dimensions = {**dim_raw, "human_counterweight": -human_bonus}

    return {
        "version": VERSION,
        "label": label,
        "genre": genre,
        "language": lang,
        "slop_score": slop_score,
        "humanity_score": humanity_score,
        "band": band,
        "passed": passed,
        "fail_above": fail_above,
        "hard_errors": hard_errors,
        "total_findings": len(findings),
        "dimensions": dimensions,
        "findings": findings,
        "human_signals": human_signals,
        "metrics": metrics,
        "platform_hint": _infer_platform(findings, rules),
    }


def run_publish_gate(
    text: str,
    *,
    label: str = "<văn bản>",
    genre: str = "social",
    raw_html: str | None = None,
    rules_data: dict[str, Any] | None = None,
    user_config: dict[str, Any] | None = None,
    voice_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Chạy 5 Cổng Xuất Bản + kiểm tra 3 Vùng Đỏ."""
    rules = rules_data or load_rules()
    normalized = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")
    fail_threshold = 25 if genre in {"social", "sales"} else 35
    report = analyze_text(
        normalized,
        label=label,
        genre=genre,
        rules_data=rules,
        user_config=user_config,
        voice_profile=voice_profile,
        raw_html=raw_html,
        fail_above=fail_threshold,
    )
    findings = report["findings"]
    paragraphs = split_paragraphs(normalized)

    # Cổng 1: Nguyên liệu thật (có số liệu/thời gian/trích dẫn và 0 placeholder H1)
    h1_hits = [f for f in findings if f["rule_id"] == "H1_PLACEHOLDER"]
    has_concrete = bool(NUMBER_UNIT_RE.search(normalized) or TIME_DATE_RE.search(normalized) or QUOTE_RE.search(normalized))
    gate1_ok = (len(h1_hits) == 0) and (has_concrete or genre in {"administrative", "academic"})
    gate1_reason = (
        "Đủ dữ kiện cụ thể và không còn chỗ trống [Tên...]."
        if gate1_ok
        else ("Còn chỗ trống chưa điền (H1)." if h1_hits else "Thiếu số liệu/mốc thời gian/chi tiết thật — cần bổ sung nguyên liệu thật hoặc đánh dấu [cần bổ sung: ...].")
    )

    # Cổng 2: Bộ lọc slop 7 chiều
    slop_hard = [f for f in findings if f["severity"] == "error" and f["dimension"] in {"lexical", "syntax", "artifacts"}]
    gate2_ok = (len(slop_hard) == 0) and (report["slop_score"] <= fail_threshold)
    gate2_reason = (
        f"SlopScore {report['slop_score']}/100 (≤ {fail_threshold}), 0 lỗi cứng."
        if gate2_ok
        else f"SlopScore {report['slop_score']}/100 (> {fail_threshold}) hoặc còn {len(slop_hard)} lỗi cứng."
    )

    # Cổng 3: Mở bài 3 giây
    hook_hits = [f for f in findings if f["rule_id"] == "GATE_WEAK_HOOK_3S"]
    first_line = paragraphs[0]["text"][:80] if paragraphs else ""
    if genre in {"social", "sales"}:
        gate3_ok = bool(first_line) and not hook_hits and not HOOK_BAD_RE.search(first_line)
        gate3_reason = f"Câu mở vào thẳng ý: {first_line!r}" if gate3_ok else f"Mở bài còn dọn họng/chào sáo: {first_line!r}"
    else:
        gate3_ok = True
        gate3_reason = f"Thể loại '{genre}' không áp hook 3 giây kiểu MXH."

    # Cổng 4: Kỹ thuật & Trình bày + Vùng Đỏ
    tech_issues = [
        f for f in findings
        if f["rule_id"] in {"H6_THINK_TAG", "H6_FOREIGN_SCRIPT_LEAK", "H3_TOOL_CITATION", "H4_ASSISTANT_OPENING", "H4_ASSISTANT_CLOSING", "HTML_PURPLE_GRADIENT", "RED3_SECRET_LEAK", "RED1_UNVERIFIED_MONEY_CLAIM"}
    ]
    gate4_ok = len(tech_issues) == 0
    gate4_reason = (
        "Sạch rác kỹ thuật, sạch định dạng và không chạm cảnh báo Vùng Đỏ."
        if gate4_ok
        else "; ".join(f"{t['code']}: {t['label']}" for t in tech_issues[:4])
    )

    # Cổng 5: Phán quyết
    passed_count = sum([gate1_ok, gate2_ok, gate3_ok, gate4_ok])
    gate5_ok = passed_count == 4
    verdict = "XUẤT BẢN (PASS 5/5)" if gate5_ok else f"SỬA TIẾP (ĐẠT {passed_count}/4 CỔNG TRƯỚC PHÁN QUYẾT)"

    return {
        "label": label,
        "genre": genre,
        "passed": gate5_ok,
        "verdict": verdict,
        "slop_score": report["slop_score"],
        "humanity_score": report["humanity_score"],
        "gates": [
            {"gate": 1, "name": "Nguyên liệu thật", "passed": gate1_ok, "detail": gate1_reason},
            {"gate": 2, "name": "Bộ lọc slop 7 chiều", "passed": gate2_ok, "detail": gate2_reason},
            {"gate": 3, "name": "Mở bài 3 giây", "passed": gate3_ok, "detail": gate3_reason},
            {"gate": 4, "name": "Kỹ thuật, thị giác & 3 Vùng Đỏ", "passed": gate4_ok, "detail": gate4_reason},
            {"gate": 5, "name": "Phán quyết xuất bản", "passed": gate5_ok, "detail": verdict},
        ],
        "report": report,
    }


def clean_safe_artifacts(text: str) -> tuple[str, list[str]]:
    """Dọn tự động chỉ các rác kỹ thuật chắc chắn an toàn (H3, H4 mở/kết, H6 <think>), không làm đổi nghĩa."""
    changes: list[str] = []
    out = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")

    # 1. Xóa khối <think>...</think>
    new_out, n = re.subn(r"<think(?:ing)?>[\s\S]*?</think(?:ing)?>\s*", "", out, flags=re.IGNORECASE)
    if n:
        changes.append(f"Đã xóa {n} khối thẻ <think>...</think> (H6).")
        out = new_out

    # 2. Xóa ký hiệu trích nguồn công cụ AI
    new_out, n = re.subn(r"\s*(?:【[^】]{1,40}】|:contentReference\[[^\]]*\]|\bciteturn\d+[a-z0-9_]+\b|oaicite:\d+)", "", out)
    if n:
        changes.append(f"Đã xóa {n} ký hiệu trích nguồn kỹ thuật (H3).")
        out = new_out

    # 3. Xóa dòng mở đầu của trợ lý AI ở đầu văn bản
    open_rx = re.compile(
        r"^\s*(?:(?:Chắc chắn rồi|Tuyệt vời|Câu hỏi rất hay)!\s*)?(?:Dưới đây là[^\n:]{0,80}:|Here is (?:a |the )?[^\n:]{0,80}:|Sure!\s*Here(?:'s| is)[^\n:]{0,80}:)\s*\n+",
        re.IGNORECASE,
    )
    new_out, n = open_rx.subn("", out)
    if n:
        changes.append("Đã cắt lời mở đầu của trợ lý AI (H4).")
        out = new_out

    # 4. Xóa đoạn kết mời gọi của trợ lý AI ở cuối văn bản
    close_rx = re.compile(
        r"\n+\s*(?:Hy vọng (?:bài viết|mẫu|nội dung|thông tin) này[^\n]{0,120}|Nếu bạn (?:muốn|cần)[^\n]{0,140}|Bạn có muốn (?:mình|tôi)[^\n]{0,140}|I hope this helps[^\n]{0,120}|Let me know if you[^\n]{0,140})\s*$",
        re.IGNORECASE,
    )
    new_out, n = close_rx.subn("", out)
    if n:
        changes.append("Đã cắt lời mời gọi cuối bài của trợ lý AI (H4).")
        out = new_out

    # 5. Chỉ dọn khoảng trắng thừa khi đã dọn rác hoặc phát hiện dòng trống thừa liên tiếp
    if changes or re.search(r"[ \t]+\n|\n{3,}", out):
        cleaned_ws = re.sub(r"[ \t]+\n", "\n", out)
        cleaned_ws = re.sub(r"\n{3,}", "\n\n", cleaned_ws).strip() + ("\n" if text.endswith("\n") else "")
        if not changes and cleaned_ws != out:
            changes.append("Đã dọn khoảng trắng thừa cuối dòng và dòng trống liên tiếp.")
        out = cleaned_ws
    return out, changes


def extract_voice_fingerprint(samples: list[str], name: str = "custom-voice") -> dict[str, Any]:
    """Trích xuất Hồ Sơ Giọng (Style Fingerprint) định lượng từ 1..N bài mẫu người viết."""
    combined = unicodedata.normalize("NFC", "\n\n".join(s.strip() for s in samples if s.strip()))
    sentences = split_sentences(combined)
    words = WORD_RE.findall(combined)
    lengths = [s["word_count"] for s in sentences]
    mean_len = statistics.mean(lengths) if lengths else 0.0
    sd_len = statistics.pstdev(lengths) if len(lengths) >= 2 else 0.0
    cv = (sd_len / mean_len) if mean_len > 0 else 0.0

    low = combined.lower()
    pronoun_candidates = ["tôi", "mình", "em", "anh", "chị", "tui", "chúng tôi", "chúng ta", "bạn", "quý khách", "mọi người"]
    pronoun_counts = {
        p: len(re.findall(rf"\b{re.escape(p)}\b", low))
        for p in pronoun_candidates
    }
    top_pronouns = [p for p, c in sorted(pronoun_counts.items(), key=lambda x: -x[1]) if c > 0][:5]

    em_dash_count = combined.count("—")
    excl_count = combined.count("!")
    ellipsis_count = combined.count("...") + combined.count("…")
    emoji_count = len(EMOJI_RE.findall(combined))

    rules = load_rules()
    particles = [
        p for p in rules["human_signals"]["vi_final_particles"]
        if re.search(rf"\b{re.escape(p)}\b", low)
    ]

    return {
        "schema_version": VERSION,
        "name": name,
        "sample_count": len(samples),
        "total_words": len(words),
        "sentence_count": len(lengths),
        "avg_sentence_words": round(mean_len, 2),
        "sd_sentence_words": round(sd_len, 2),
        "cv_sentence_words": round(cv, 3),
        "min_cv_cadence": round(max(0.15, cv * 0.7), 3) if cv > 0 else 0.22,
        "uses_em_dash": em_dash_count >= 2,
        "uses_exclamation": excl_count >= 2,
        "uses_ellipsis": ellipsis_count >= 2,
        "max_emoji_total": max(2, round(emoji_count / max(1, len(samples))) + 1),
        "preferred_pronouns": top_pronouns,
        "natural_particles": particles[:8],
        "allowlist": [],
        "notes": "Hồ sơ giọng định lượng trích từ bài viết mẫu thật. Truyền qua --voice <file.json> để linter tôn trọng phong cách riêng.",
    }


def list_voices() -> list[dict[str, str]]:
    """Đọc danh mục tất cả mã giọng từ references/giong-viet.md."""
    if not VOICES_INDEX_PATH.exists():
        return []
    text = VOICES_INDEX_PATH.read_text(encoding="utf-8")
    voices: list[dict[str, str]] = []
    current_group = ""
    current_file = ""
    for line in text.splitlines():
        h = re.match(r"^##\s+([A-Z]+)\s+–\s+([^·]+)(?:·\s*`([^`]+)`)?", line)
        if h:
            current_group = h.group(2).strip()
            current_file = (h.group(3) or "").strip()
            continue
        row = re.match(r"^\|\s*([A-Z]{2}-\d{2})\s*\|\s*(.+?)\s*\|$", line)
        if row:
            voices.append({
                "code": row.group(1),
                "name": row.group(2).strip(),
                "group": current_group,
                "reference": f"references/{current_file}" if current_file else "",
            })
    return voices


def find_voice(query: str) -> list[dict[str, str]]:
    q = query.strip().lower()
    voices = list_voices()
    exact = [v for v in voices if v["code"].lower() == q]
    if exact:
        return exact
    return [v for v in voices if q in v["code"].lower() or q in v["name"].lower() or q in v["group"].lower()]


def build_rewrite_prompt(
    text: str,
    report: dict[str, Any],
    *,
    mode: str = "sua",
    voice_code: str | None = None,
    voice_profile: dict[str, Any] | None = None,
) -> str:
    """Tạo prompt biên tập 2 lượt (Two-Pass Rewrite) có bằng chứng từng dòng."""
    lines = [
        f"Bạn là biên tập viên tiếng Việt thực chiến. Hãy viết lại văn bản bên dưới theo quy trình 2 lượt (chế độ: {mode}, thể loại: {report['genre']}).",
        "Nguyên tắc bất biến: đổi cách nói, KHÔNG đổi sự kiện, số liệu, tên riêng, căn cứ hay ý chính; thiếu dữ kiện thật thì đánh dấu [cần bổ sung: ...], tuyệt đối không tự bịa; không thay từ quen bằng từ đồng nghĩa lạ tai.",
        "",
    ]
    if voice_code:
        lines.append(f"- Giọng mục tiêu: mã `{voice_code}` (tra `references/giong-viet.md`).")
    if voice_profile:
        lines.append(
            f"- Hồ sơ giọng riêng `{voice_profile.get('name', 'custom')}`: độ dài câu TB ~{voice_profile.get('avg_sentence_words')} từ (CV ~{voice_profile.get('cv_sentence_words')}), xưng hô ưu tiên: {', '.join(voice_profile.get('preferred_pronouns', [])) or 'giữ theo gốc'}."
        )

    lines.append("")
    lines.append(f"## LƯỢT 1 — CẮT SẠCH DẤU VẾT MÁY (SlopScore hiện tại: {report['slop_score']}/100)")
    if report["findings"]:
        for idx, f in enumerate(report["findings"][:25], 1):
            lines.append(
                f"{idx}. [Dòng {f['line']} · {f['code']}/{f['dimension']}] `{f['snippet']}` → {f['suggestion']}"
            )
    else:
        lines.append("Không có lỗi cứng từ linter; chỉ gọt nhịp câu cho tự nhiên nếu đọc thành tiếng thấy gượng.")

    lines.extend([
        "",
        "## LƯỢT 2 — THỔI GIỌNG NGƯỜI & TỰ KIỂM",
        "1. Đảm bảo câu dài (20–30 từ) xen câu ngắn (4–7 từ), không để 3 câu liền nhau cùng khuôn hoặc cùng từ mở đầu.",
        "2. Giữ các chi tiết riêng, con số cụ thể, cảm xúc thật; đọc nhẩm thành tiếng để chắc người thật ngoài đời nói đúng như vậy.",
        "3. Trả về: bản cuối trọn vẹn trước, sau đó 3–5 dòng liệt kê các thay đổi chính và mục [cần bổ sung] (nếu có).",
        "",
        "--- VĂN BẢN GỐC ---",
        text.strip(),
    ])
    return "\n".join(lines)


def format_report_text(report: dict[str, Any]) -> str:
    icon = "✅" if report["passed"] else "❌"
    lines = [
        f"{icon} {report['label']} | SlopScore: {report['slop_score']}/100 ({report['band']}) | Humanity: {report['humanity_score']}/100 | Thể loại: {report['genre']} | Ngôn ngữ: {report['language']}",
    ]
    dims = report["dimensions"]
    dim_str = " · ".join(f"{k}={v}" for k, v in dims.items())
    lines.append(f"   7 chiều: {dim_str}")
    m = report["metrics"]
    if m.get("total_words"):
        lines.append(
            f"   Thống kê: {m['total_words']} từ · {m.get('sentence_count', 0)} câu (TB {m.get('mean_sentence_words', 0)} từ, SD {m.get('sd_sentence_words', 0)}, CV {m.get('cv_sentence_words', 0)}) · Root-TTR {m.get('root_ttr', 0)} · nén zlib {m.get('compression_ratio', 1)}"
        )
    if report["human_signals"]:
        lines.append(f"   Tín hiệu người thật: {'; '.join(report['human_signals'])}")
    if not report["findings"]:
        lines.append("   Không phát hiện dấu hiệu slop.")
    else:
        lines.append(f"   Phát hiện ({len(report['findings'])} mục, {report['hard_errors']} lỗi cứng):")
        sev_badge = {"error": "❌", "warn": "⚠️", "info": "ℹ️"}
        for f in report["findings"]:
            b = sev_badge.get(f["severity"], "•")
            lines.append(f"   {b} L{f['line']}:{f['col']} [{f['code']}/{f['dimension']}] {f['label']} — {f['snippet']!r}")
            if f.get("suggestion"):
                lines.append(f"      ↳ {f['suggestion']}")
    return "\n".join(lines)


def format_report_markdown(report: dict[str, Any]) -> str:
    status = "PASS" if report["passed"] else "FAIL"
    lines = [
        f"## Báo cáo `unslop-text` — `{report['label']}` ({status})",
        "",
        f"- **SlopScore:** `{report['slop_score']}/100` ({report['band']}) · **HumanityScore:** `{report['humanity_score']}/100`",
        f"- **Thể loại:** `{report['genre']}` · **Ngôn ngữ:** `{report['language']}` · **Lỗi cứng:** `{report['hard_errors']}`",
        "",
        "| Chiều | Điểm thô |",
        "|---|---:|",
    ]
    for k, v in report["dimensions"].items():
        lines.append(f"| `{k}` | {v} |")
    if report["findings"]:
        lines.extend(["", "| Vị trí | Mã | Mức | Phát hiện | Gợi ý sửa |", "|---|---|---|---|---|"])
        for f in report["findings"]:
            snip = f["snippet"].replace("|", "\\|")
            sug = f["suggestion"].replace("|", "\\|")
            lines.append(f"| L{f['line']}:{f['col']} | `{f['code']}` | `{f['severity']}` | {f['label']} (`{snip}`) | {sug} |")
    return "\n".join(lines)


def format_reports_sarif(reports: list[dict[str, Any]]) -> dict[str, Any]:
    """Xuất SARIF 2.1.0 chuẩn cho GitHub Code Scanning / CI."""
    rules_seen: dict[str, dict[str, Any]] = {}
    results: list[dict[str, Any]] = []
    level_map = {"error": "error", "warn": "warning", "info": "note"}

    for rep in reports:
        uri = rep["label"]
        for f in rep["findings"]:
            rid = f["rule_id"]
            if rid not in rules_seen:
                rules_seen[rid] = {
                    "id": rid,
                    "shortDescription": {"text": f["label"]},
                    "help": {"text": f.get("suggestion", "")},
                    "properties": {"tags": [f["dimension"], f["code"]]},
                }
            results.append({
                "ruleId": rid,
                "level": level_map.get(f["severity"], "warning"),
                "message": {"text": f"{f['label']} ({f['snippet']}) — {f.get('suggestion', '')}"},
                "locations": [{
                    "physicalLocation": {
                        "artifactLocation": {"uri": uri},
                        "region": {"startLine": max(1, int(f["line"])), "startColumn": max(1, int(f["col"]))},
                    }
                }],
            })

    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {
                "driver": {
                    "name": "unslop-text",
                    "version": VERSION,
                    "rules": list(rules_seen.values()),
                }
            },
            "results": results,
        }],
    }
