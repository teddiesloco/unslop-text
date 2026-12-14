#!/usr/bin/env python3
"""
unslop_cli.py — Giao diện dòng lệnh đầy đủ cho unslop-text v5.0.0.

Các lệnh chính (10 lệnh):
  lint       Chấm SlopScore 0–100 trên 7 chiều (tệp, thư mục, HTML, DOCX, stdin)
  gate       Chạy 5 Cổng Xuất Bản + kiểm tra 3 Vùng Đỏ
  clean      Dọn rác kỹ thuật an toàn (H3 trích nguồn, H4 lời trợ lý, H6 <think>)
  voice      Trích xuất hồ sơ giọng (--out) hoặc tra cứu 82 mã giọng (list/show)
  archetype  Tra cứu & đối chiếu 8 khuôn viết, spacing và hình ảnh (AR-01..AR-08)
  platform   Ước lượng xu hướng nền tảng N1–N10 (kèm cảnh báo bắt buộc)
  prompt     Sinh prompt biên tập 2 lượt (Two-Pass Rewrite) có bằng chứng từng dòng
  rules      Liệt kê toàn bộ luật từ rules/rules.json
  eval       Chạy bộ kiểm định tự động trên evals/evals.json
  doctor     Tự kiểm toàn vẹn gói, rules, giọng văn, khuôn viết và ký tự ngoài Latin/Việt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from typing import Any

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import unslop_core as core  # noqa: E402

DEMO_TEXT = """Chắc chắn rồi! Dưới đây là bài viết dành cho bạn:

Trong kỷ nguyên số phát triển như vũ bão, việc tối ưu hóa toàn diện quy trình là chìa khóa vàng giúp doanh nghiệp nâng tầm vị thế. Giải pháp này không chỉ tiết kiệm thời gian mà còn mở khóa tiềm năng của cả đội ngũ, tạo ra trải nghiệm liền mạch và mang lại bước nhảy vọt mang tính cách mạng.

🚀 Nhanh chóng, chính xác và hiệu quả!
🔥 Hãy bắt đầu hành trình ngay hôm nay để vươn tới thành công rực rỡ!

Nếu bạn muốn, mình có thể viết thêm phiên bản ngắn hơn!
"""


def _read_target(target: str) -> tuple[str, str | None, str]:
    if target == "-":
        raw = sys.stdin.read()
        is_html = bool(re.search(r"<(?:html|body|section|main|div|h1|p)\b", raw, re.IGNORECASE))
        plain = core.extract_plain_text_from_html(raw) if is_html else raw
        return plain, (raw if is_html else None), "stdin"
    p = pathlib.Path(target)
    if not p.exists():
        raise FileNotFoundError(f"Không tìm thấy đường dẫn: {target}")
    plain, raw, is_html = core.read_document(p)
    return plain, (raw if is_html else None), str(p)


def cmd_lint(args: argparse.Namespace) -> int:
    rules = core.load_rules()
    cfg = core.load_user_config(args.config) if args.config else core.load_user_config(None)
    vp = core.load_voice_profile(args.voice) if args.voice else {}
    genre = args.genre or cfg.get("default_genre", "general")
    fail_above = args.fail_above if args.fail_above is not None else int(cfg.get("fail_above", 40))

    reports: list[dict[str, Any]] = []
    raw_texts: list[str] = []

    if args.demo:
        rep = core.analyze_text(
            DEMO_TEXT, label="demo", genre=genre, rules_data=rules,
            user_config=cfg, voice_profile=vp, fail_above=fail_above,
        )
        reports.append(rep)
        raw_texts.append(DEMO_TEXT)
    else:
        targets = args.targets or ["-"]
        for t in targets:
            if t == "-":
                plain, raw_html, label = _read_target("-")
                reports.append(core.analyze_text(
                    plain, label=label, genre=genre, rules_data=rules,
                    user_config=cfg, voice_profile=vp, raw_html=raw_html, fail_above=fail_above,
                ))
                raw_texts.append(plain)
                continue
            p = pathlib.Path(t)
            if not p.exists():
                print(f"Lỗi: không tìm thấy {t}", file=sys.stderr)
                return 2
            for fpath in core.collect_target_files(p):
                plain, raw, is_html = core.read_document(fpath)
                reports.append(core.analyze_text(
                    plain, label=str(fpath), genre=genre, rules_data=rules,
                    user_config=cfg, voice_profile=vp, raw_html=(raw if is_html else None), fail_above=fail_above,
                ))
                raw_texts.append(plain)

    if not reports:
        print("Không có tệp hợp lệ nào để kiểm tra.", file=sys.stderr)
        return 2

    if args.format == "json":
        payload: Any = reports[0] if len(reports) == 1 else {"version": core.VERSION, "count": len(reports), "reports": reports}
        if args.prompt and reports:
            prompt_text = core.build_rewrite_prompt(raw_texts[0], reports[0], voice_profile=vp or None)
            if isinstance(payload, dict):
                payload["rewrite_prompt"] = prompt_text
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif args.format == "sarif":
        print(json.dumps(core.format_reports_sarif(reports), ensure_ascii=False, indent=2))
        if args.prompt and reports:
            print(core.build_rewrite_prompt(raw_texts[0], reports[0], voice_profile=vp or None), file=sys.stderr)
    elif args.format == "markdown":
        print("\n\n---\n\n".join(core.format_report_markdown(r) for r in reports))
        if args.prompt and reports:
            print("\n\n---\n\n" + core.build_rewrite_prompt(raw_texts[0], reports[0], voice_profile=vp or None))
    else:
        for rep in reports:
            print(core.format_report_text(rep))
        if len(reports) > 1:
            failed = sum(1 for r in reports if not r["passed"])
            avg_score = sum(r["slop_score"] for r in reports) / len(reports)
            print(f"\nTổng kết: {len(reports) - failed}/{len(reports)} tệp đạt · SlopScore trung bình: {avg_score:.1f}/100")
        if args.prompt and reports:
            print("\n" + "=" * 60 + "\n")
            print(core.build_rewrite_prompt(raw_texts[0], reports[0], voice_profile=vp or None))

    if args.strict:
        return 1 if any(r["total_findings"] > 0 or not r["passed"] for r in reports) else 0
    return 1 if any(not r["passed"] for r in reports) else 0


def cmd_gate(args: argparse.Namespace) -> int:
    rules = core.load_rules()
    cfg = core.load_user_config(args.config) if args.config else core.load_user_config(None)
    vp = core.load_voice_profile(args.voice) if args.voice else {}
    plain, raw_html, label = _read_target(args.target)
    res = core.run_publish_gate(
        plain, label=label, genre=args.genre, raw_html=raw_html,
        rules_data=rules, user_config=cfg, voice_profile=vp,
    )
    if args.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"=== 5 CỔNG XUẤT BẢN: {res['label']} (thể loại: {res['genre']}) ===")
        for g in res["gates"]:
            mark = "✅ ĐẠT " if g["passed"] else "❌ TRƯỢT"
            print(f"CỔNG {g['gate']} [{g['name']}]: {mark} — {g['detail']}")
        print(f"SlopScore: {res['slop_score']}/100 | Humanity: {res['humanity_score']}/100")
    return 0 if res["passed"] else 1


def cmd_clean(args: argparse.Namespace) -> int:
    if args.target == "-":
        raw = sys.stdin.read()
        cleaned, changes = core.clean_safe_artifacts(raw)
        if args.dry_run:
            print(json.dumps({"changes": changes, "changed": cleaned != raw}, ensure_ascii=False, indent=2))
            return 0
        sys.stdout.write(cleaned)
        return 0

    p = pathlib.Path(args.target)
    if not p.exists():
        print(f"Lỗi: không tìm thấy {p}", file=sys.stderr)
        return 2
    if not p.is_file() or p.suffix.lower() == ".docx":
        print(f"Lỗi: clean chỉ hỗ trợ tệp văn bản thuần/Markdown/HTML, không hỗ trợ thư mục hoặc .docx: {p}", file=sys.stderr)
        return 2
    raw = p.read_text(encoding="utf-8")
    cleaned, changes = core.clean_safe_artifacts(raw)
    if args.dry_run:
        print(f"[DRY-RUN] {p}: {len(changes)} thay đổi")
        for c in changes:
            print(f"  - {c}")
        return 0
    if args.out:
        out_p = pathlib.Path(args.out)
        out_p.write_text(cleaned, encoding="utf-8")
        print(f"Đã ghi {out_p} ({len(changes)} thay đổi).")
    elif args.in_place:
        p.write_text(cleaned, encoding="utf-8")
        print(f"Đã cập nhật tại chỗ {p} ({len(changes)} thay đổi).")
    else:
        sys.stdout.write(cleaned)
    return 0


def cmd_voice(args: argparse.Namespace) -> int:
    if args.voice_cmd == "list":
        voices = core.list_voices()
        if args.json:
            print(json.dumps(voices, ensure_ascii=False, indent=2))
            return 0
        print(f"Tổng số giọng văn: {len(voices)}")
        for v in voices:
            print(f"  {v['code']:6s} | {v['name']} ({v['group']})")
        return 0

    if args.voice_cmd == "show":
        matches = core.find_voice(args.query)
        if not matches:
            print(f"Không tìm thấy giọng khớp '{args.query}'.", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(matches, ensure_ascii=False, indent=2))
            return 0
        for v in matches:
            print(f"{v['code']} — {v['name']} [{v['group']}] ({v['reference']})")
        return 0

    if args.voice_cmd == "extract":
        samples: list[str] = []
        for f in args.files:
            plain, _, _ = _read_target(f)
            if plain.strip():
                samples.append(plain)
        if not samples:
            print("Không có văn bản mẫu hợp lệ để trích xuất.", file=sys.stderr)
            return 2
        fp = core.extract_voice_fingerprint(samples, name=args.name)
        encoded = json.dumps(fp, ensure_ascii=False, indent=2)
        if args.out:
            pathlib.Path(args.out).write_text(encoded + "\n", encoding="utf-8")
            print(f"Đã lưu hồ sơ giọng vào {args.out}")
        else:
            print(encoded)
        return 0

    return 2


def cmd_platform(args: argparse.Namespace) -> int:
    plain, raw_html, label = _read_target(args.target)
    rep = core.analyze_text(plain, label=label, genre=args.genre, raw_html=raw_html)
    hint = rep["platform_hint"]
    if args.json:
        print(json.dumps({"label": label, "slop_score": rep["slop_score"], "platform_hint": hint}, ensure_ascii=False, indent=2))
        return 0
    print(f"Điểm giọng máy: {rep['slop_score']}/100 ({rep['band']})")
    if hint.get("leaning"):
        print(f"Nghiêng về: {hint['name']} ({hint['leaning']}) — độ tin cậy: {hint['confidence']}")
        print(f"Căn cứ: {', '.join(hint['matched_signals'])}")
    else:
        print("Kết luận: không đủ căn cứ để đoán nền tảng.")
    print(f"Lưu ý: {hint['disclaimer']}")
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    plain, raw_html, label = _read_target(args.target)
    vp = core.load_voice_profile(args.voice) if args.voice else {}
    rep = core.analyze_text(plain, label=label, genre=args.genre, voice_profile=vp, raw_html=raw_html)
    print(core.build_rewrite_prompt(plain, rep, mode=args.mode, voice_code=args.voice_code, voice_profile=vp or None))
    return 0


def cmd_rules(args: argparse.Namespace) -> int:
    data = core.load_rules()
    rules = data["rules"]
    if args.dimension:
        rules = [r for r in rules if r["dimension"] == args.dimension]
    if args.json:
        print(json.dumps(rules, ensure_ascii=False, indent=2))
        return 0
    print(f"Tổng số luật regex trong rules/rules.json: {len(rules)} (+ các bộ đo nhịp, lặp, định dạng và giọng người)")
    for r in rules:
        print(f"  {r['id']:30s} | {r['code']:6s} | {r['dimension']:10s} | {r['severity']:5s} | w={r['weight']:2d} | {r['label']}")
    return 0


def cmd_eval(args: argparse.Namespace) -> int:
    eval_path = core.ROOT / "evals" / "evals.json"
    data = json.loads(eval_path.read_text(encoding="utf-8"))
    cases = data.get("cases", [])
    rules = core.load_rules()
    passed = 0
    details: list[dict[str, Any]] = []

    for c in cases:
        genre = c.get("genre", "general")
        rep = core.analyze_text(c["input"], label=c["id"], genre=genre, rules_data=rules)
        ok = True
        reasons: list[str] = []
        if "min_score" in c and rep["slop_score"] < c["min_score"]:
            ok = False
            reasons.append(f"slop_score {rep['slop_score']} < min {c['min_score']}")
        if "max_score" in c and rep["slop_score"] > c["max_score"]:
            ok = False
            reasons.append(f"slop_score {rep['slop_score']} > max {c['max_score']}")
        found_codes = {f["code"] for f in rep["findings"]}
        found_ids = {f["rule_id"] for f in rep["findings"]}
        for req in c.get("expect_rules", []):
            if req not in found_codes and req not in found_ids:
                ok = False
                reasons.append(f"thiếu mã {req}")
        for forbid in c.get("forbid_rules", []):
            if forbid in found_codes or forbid in found_ids:
                ok = False
                reasons.append(f"bắt nhầm mã {forbid}")
        if ok:
            passed += 1
        details.append({"id": c["id"], "genre": genre, "slop_score": rep["slop_score"], "passed": ok, "reasons": reasons})

    if args.json:
        print(json.dumps({"total": len(cases), "passed": passed, "details": details}, ensure_ascii=False, indent=2))
    else:
        for d in details:
            mark = "✅" if d["passed"] else "❌"
            extra = f" — {'; '.join(d['reasons'])}" if d["reasons"] else ""
            print(f"{mark} {d['id']:32s} | genre={d['genre']:14s} | slop={d['slop_score']:3d}{extra}")
        print(f"\nKET LUAN EVAL: {passed}/{len(cases)} ca đạt")
    return 0 if passed == len(cases) else 1


def cmd_archetype(args: argparse.Namespace) -> int:
    data = core.load_archetypes()
    ars = data.get("archetypes", [])
    if args.ar_cmd == "list":
        if args.json:
            print(json.dumps(ars, ensure_ascii=False, indent=2))
            return 0
        print(f"Tổng số khuôn viết (Archetypes): {len(ars)}")
        for a in ars:
            mt = a["metrics_target"]
            print(f"  {a['id']} | {a['name']} (đoạn {mt['avg_para_words'][0]}–{mt['avg_para_words'][1]} từ · CV≥{mt['cv_min']} · emoji≤{mt['emoji_max']})")
        return 0

    if args.ar_cmd == "show":
        q = args.query.strip().lower()
        hits = [a for a in ars if q == a["id"].lower() or q in a["name"].lower() or any(q in u.lower() for u in a["use_cases"])]
        if not hits:
            print(f"Không tìm thấy Archetype khớp '{args.query}'.", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(hits, ensure_ascii=False, indent=2))
            return 0
        for a in hits:
            print(f"=== {a['id']} — {a['name']} ===")
            print(f"  Ứng dụng: {', '.join(a['use_cases'])}")
            print(f"  Spacing & bố cục: {a['spacing_and_layout']}")
            print(f"  Ngôn ngữ hình ảnh: {a['visual_language']}")
            print(f"  Kiểu mở bài: {a['hook_pattern']}")
            print(f"  Tâm lý phía sau: {a['psychology_insight']}")
        return 0

    if args.ar_cmd == "match":
        plain, _, _ = _read_target(args.target)
        res = core.match_archetype(plain, target_id=args.target_id)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0
        sel = res["selected"]
        m = res["measured"]
        print(f"Đo thực tế: {m['words']} từ · {m['paragraphs']} đoạn ({m['avg_para_words']} từ/đoạn) · câu TB {m['avg_sentence_words']} từ · CV {m['cv']} · SlopScore {m['slop_score']}/100")
        print(f"Khuôn đối chiếu: {sel['id']} — {sel['name']} (độ khớp: {sel['fit_score']}/100)")
        if sel["gaps"]:
            print("Điểm cần điều chỉnh cho đúng hơi thở & spacing:")
            for g in sel["gaps"]:
                print(f"  - {g}")
        else:
            print("✅ Đã khớp hoàn hảo thông số spacing và nhịp của khuôn viết này.")
        print(f"Gợi ý ảnh đi kèm: {sel['visual_language']}")
        return 0
    return 2


def cmd_doctor(args: argparse.Namespace) -> int:
    checks: list[tuple[str, bool, str]] = []
    # 1. Core files exist
    required = [
        "SKILL.md", "README.md", "LICENSE", "rules/rules.json", "rules/archetypes.json",
        "scripts/unslop_core.py", "scripts/unslop_cli.py", "scripts/unslop_lint.py",
        "scripts/unslop_mcp.py", "scripts/build_full.py", "evals/evals.json",
        "references/khuon-viet-va-spacing.md", "references/chuyen-doi-va-ke-chuyen.md",
    ]
    missing = [r for r in required if not (core.ROOT / r).exists()]
    checks.append(("Tệp cốt lõi của gói", len(missing) == 0, "đủ" if not missing else f"thiếu: {', '.join(missing)}"))

    # 2. Rules JSON valid & regex compilable
    try:
        rdata = core.load_rules()
        bad_rx = []
        for rule in rdata["rules"]:
            try:
                re.compile(rule["pattern"])
            except re.error as e:
                bad_rx.append(f"{rule['id']}: {e}")
        checks.append(("rules/rules.json hợp lệ", len(bad_rx) == 0, f"{len(rdata['rules'])} luật, {len(rdata['genres'])} thể loại" if not bad_rx else "; ".join(bad_rx)))
    except Exception as e:
        checks.append(("rules/rules.json hợp lệ", False, str(e)))

    # 3. Voices & archetypes catalog count
    voices = core.list_voices()
    checks.append(("Danh mục giọng văn", len(voices) >= 80, f"{len(voices)} mã giọng"))
    ars = core.load_archetypes().get("archetypes", [])
    checks.append(("Danh mục khuôn viết & spacing", len(ars) >= 8, f"{len(ars)} khuôn (AR-01..AR-08)"))

    # 4. Evals JSON valid
    try:
        ev = json.loads((core.ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))
        checks.append(("Bộ eval kiểm định", len(ev.get("cases", [])) >= 25, f"{len(ev.get('cases', []))} ca kiểm thử"))
    except Exception as e:
        checks.append(("Bộ eval kiểm định", False, str(e)))

    # 5. Zero CJK / Cyrillic leak in repo text files
    cjk_re = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf\u0400-\u04ff]")
    leaks: list[str] = []
    for p in core.ROOT.rglob("*"):
        if any(part in {".git", "__pycache__", "dist"} for part in p.parts):
            continue
        if p.is_file() and p.suffix.lower() in {".md", ".py", ".json", ".yml", ".yaml", ".txt"}:
            if p.name == "test_sanitize_and_integrity.py":
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if cjk_re.search(txt):
                leaks.append(p.relative_to(core.ROOT).as_posix())
    checks.append(("Sạch ký tự ngoài Latin/Việt", len(leaks) == 0, "0 tệp lẫn" if not leaks else f"lẫn ở: {', '.join(leaks)}"))

    ok_count = sum(1 for _, ok, _ in checks if ok)
    if args.json:
        print(json.dumps({"passed": ok_count == len(checks), "score": f"{ok_count}/{len(checks)}", "checks": [{"name": n, "ok": o, "detail": d} for n, o, d in checks]}, ensure_ascii=False, indent=2))
    else:
        for name, ok, detail in checks:
            print(f"{'✅' if ok else '❌'} {name}: {detail}")
        print(f"KET LUAN DOCTOR: {ok_count}/{len(checks)}")
    return 0 if ok_count == len(checks) else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="unslop", description="UNSLOP-TEXT v5.0.0 — bộ công cụ kiểm định và làm sạch văn phong AI tiếng Việt & tiếng Anh.")
    p.add_argument("--version", action="version", version=f"unslop-text {core.VERSION}")
    sub = p.add_subparsers(dest="command")

    # lint
    p_lint = sub.add_parser("lint", help="Chấm SlopScore 0–100 trên 7 chiều")
    p_lint.add_argument("targets", nargs="*", help="Tệp, thư mục hoặc '-' cho stdin")
    p_lint.add_argument("--demo", action="store_true", help="Chạy ví dụ mẫu")
    p_lint.add_argument("--genre", default=None, choices=list(core.load_rules()["genres"].keys()), help="Hồ sơ thể loại")
    p_lint.add_argument("--voice", default=None, help="Đường dẫn tệp JSON hồ sơ giọng")
    p_lint.add_argument("--config", default=None, help="Đường dẫn .unsloprc.json")
    p_lint.add_argument("--format", default="text", choices=["text", "json", "markdown", "sarif"], help="Định dạng đầu ra")
    p_lint.add_argument("--fail-above", type=int, default=None, help="Ngưỡng SlopScore trượt CI (mặc định 40)")
    p_lint.add_argument("--strict", action="store_true", help="Trả mã lỗi 1 nếu có bất kỳ cảnh báo nào")
    p_lint.add_argument("--prompt", action="store_true", help="Kèm prompt biên tập 2 lượt ở cuối")
    p_lint.set_defaults(func=cmd_lint)

    # gate
    p_gate = sub.add_parser("gate", help="Chạy 5 Cổng Xuất Bản + kiểm 3 Vùng Đỏ")
    p_gate.add_argument("target", nargs="?", default="-", help="Tệp hoặc '-' cho stdin")
    p_gate.add_argument("--genre", default="social", choices=list(core.load_rules()["genres"].keys()))
    p_gate.add_argument("--voice", default=None)
    p_gate.add_argument("--config", default=None)
    p_gate.add_argument("--format", default="text", choices=["text", "json"])
    p_gate.set_defaults(func=cmd_gate)

    # clean
    p_clean = sub.add_parser("clean", help="Dọn rác kỹ thuật an toàn (H3/H4/H6)")
    p_clean.add_argument("target", nargs="?", default="-", help="Tệp hoặc '-' cho stdin")
    p_clean.add_argument("--out", default=None, help="Ghi kết quả ra tệp mới")
    p_clean.add_argument("--in-place", action="store_true", help="Ghi đè tệp gốc")
    p_clean.add_argument("--dry-run", action="store_true", help="Chỉ báo các chỗ sẽ dọn, không ghi")
    p_clean.set_defaults(func=cmd_clean)

    # voice
    p_voice = sub.add_parser("voice", help="Quản lý danh mục giọng & trích xuất hồ sơ giọng")
    vsub = p_voice.add_subparsers(dest="voice_cmd", required=True)
    v_list = vsub.add_parser("list", help="Liệt kê toàn bộ mã giọng")
    v_list.add_argument("--json", action="store_true")
    v_show = vsub.add_parser("show", help="Tìm giọng theo mã hoặc từ khóa")
    v_show.add_argument("query")
    v_show.add_argument("--json", action="store_true")
    v_ext = vsub.add_parser("extract", help="Trích xuất Style Fingerprint từ bài mẫu")
    v_ext.add_argument("files", nargs="+")
    v_ext.add_argument("--name", default="custom-voice")
    v_ext.add_argument("--out", default=None)
    p_voice.set_defaults(func=cmd_voice)

    # platform
    p_plat = sub.add_parser("platform", help="Ước lượng xu hướng nền tảng N1–N10")
    p_plat.add_argument("target", nargs="?", default="-")
    p_plat.add_argument("--genre", default="general", choices=list(core.load_rules()["genres"].keys()))
    p_plat.add_argument("--json", action="store_true")
    p_plat.set_defaults(func=cmd_platform)

    # prompt
    p_pr = sub.add_parser("prompt", help="Sinh prompt biên tập 2 lượt có dẫn chứng")
    p_pr.add_argument("target", nargs="?", default="-")
    p_pr.add_argument("--mode", default="sua")
    p_pr.add_argument("--genre", default="general", choices=list(core.load_rules()["genres"].keys()))
    p_pr.add_argument("--voice-code", default=None)
    p_pr.add_argument("--voice", default=None)
    p_pr.set_defaults(func=cmd_prompt)

    # rules
    p_rules = sub.add_parser("rules", help="Liệt kê toàn bộ luật kiểm định")
    p_rules.add_argument("--dimension", default=None)
    p_rules.add_argument("--json", action="store_true")
    p_rules.set_defaults(func=cmd_rules)

    # eval
    p_eval = sub.add_parser("eval", help="Chạy bộ kiểm định tự động")
    p_eval.add_argument("--json", action="store_true")
    p_eval.set_defaults(func=cmd_eval)

    # archetype
    p_ar = sub.add_parser("archetype", help="Tra cứu & đối chiếu 8 khuôn viết, spacing và hình ảnh (AR-01..AR-08)")
    asub = p_ar.add_subparsers(dest="ar_cmd", required=True)
    a_list = asub.add_parser("list", help="Liệt kê 8 khuôn viết")
    a_list.add_argument("--json", action="store_true")
    a_show = asub.add_parser("show", help="Xem chi tiết 1 khuôn viết")
    a_show.add_argument("query")
    a_show.add_argument("--json", action="store_true")
    a_match = asub.add_parser("match", help="Đo độ khớp spacing/nhịp của văn bản với các khuôn viết")
    a_match.add_argument("target", nargs="?", default="-")
    a_match.add_argument("--target-id", default=None, help="Đối chiếu với mã cụ thể (VD: AR-03)")
    a_match.add_argument("--json", action="store_true")
    p_ar.set_defaults(func=cmd_archetype)

    # doctor
    p_doc = sub.add_parser("doctor", help="Tự kiểm tính toàn vẹn của gói")
    p_doc.add_argument("--json", action="store_true")
    p_doc.set_defaults(func=cmd_doctor)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help()
        return 0
    try:
        return int(args.func(args))
    except (FileNotFoundError, IsADirectoryError, ValueError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
