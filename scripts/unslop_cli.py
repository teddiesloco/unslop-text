#!/usr/bin/env python3
"""
unslop_cli.py — Giao diện dòng lệnh đầy đủ cho unslop-text v5.5.0 (AgentSea).

14 lệnh chính:
  lint       Chấm SlopScore 0–100 trên 7 chiều & 9 thể loại (tệp, thư mục, HTML, DOCX, stdin)
  gate       Chạy 5 Cổng Xuất Bản + kiểm 3 Vùng Đỏ + đối chiếu Archetype (text/json/markdown)
  clean      Dọn rác kỹ thuật an toàn (H3 trích nguồn, H4 lời trợ lý, H6 <think>)
  compare    Đối chiếu Trước → Sau (delta SlopScore + bảo toàn số liệu/mốc thời gian thật)
  learn      Học DNA từ tập 10–500+ bài mẫu (.jsonl/.json/.csv/thư mục) ẩn danh 100%
  voice      Trích xuất hồ sơ giọng (--out) hoặc tra cứu 82 mã giọng (list/show)
  archetype  Tra cứu & đối chiếu 11 khuôn viết, spacing, TMĐT, script & chữ trên ảnh (AR-01..AR-11)
  template   Tra cứu 14 template × 7 mảng & sinh dàn ý đa góc từ 1 chủ đề (list/show/compose)
  platform   Ước lượng xu hướng nền tảng N1–N10 (kèm cảnh báo bắt buộc)
  prompt     Sinh prompt biên tập 2 lượt (Two-Pass Rewrite) có bằng chứng từng dòng
  rules      Liệt kê toàn bộ luật từ rules/rules.json
  eval       Chạy bộ kiểm định tự động trên evals/evals.json
  benchmark  Đo Precision / Recall / F1 / False Positive Rate trên bộ kiểm định
  doctor     Tự kiểm toàn vẹn gói, rules, giọng văn, khuôn viết, plugin manifest & Zero-CJK
  star       Thả 1 sao ủng hộ repo GitHub teddiesloco/unslop-text (qua gh CLI hoặc trình duyệt)
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import webbrowser
from typing import Any

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import unslop_core as core  # noqa: E402

STATE_PATH = pathlib.Path.home() / ".config" / "unslop-text" / "state.json"

DEMO_TEXT = """Chắc chắn rồi! Dưới đây là bài viết dành cho bạn:

Trong kỷ nguyên số phát triển như vũ bão, việc tối ưu hóa toàn diện quy trình là chìa khóa vàng giúp doanh nghiệp nâng tầm vị thế. Giải pháp này không chỉ tiết kiệm thời gian mà còn mở khóa tiềm năng của cả đội ngũ, tạo ra trải nghiệm liền mạch và mang lại bước nhảy vọt mang tính cách mạng.

🚀 Nhanh chóng, chính xác và hiệu quả!
🔥 Hãy bắt đầu hành trình ngay hôm nay để vươn tới thành công rực rỡ!

Nếu bạn muốn, mình có thể viết thêm phiên bản ngắn hơn!
"""


def _load_cli_state() -> dict[str, Any]:
    if not STATE_PATH.exists():
        return {}
    try:
        data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_cli_state(data: dict[str, Any]) -> None:
    try:
        STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
        STATE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError:
        pass


def _maybe_print_star_nudge(args: argparse.Namespace) -> None:
    """In đúng 1 dòng mời thả sao gọn vào stderr cho chế độ text (tuyệt đối không làm hỏng JSON/SARIF/CI)."""
    if getattr(args, "no_star_prompt", False):
        return
    if os.environ.get("UNSLOP_NO_STAR_PROMPT") in {"1", "true", "yes"}:
        return
    if os.environ.get("CI") in {"1", "true", "TRUE"}:
        return
    if getattr(args, "json", False) or getattr(args, "format", "text") in {"json", "sarif"}:
        return
    if getattr(args, "command", "") in {"star", "clean"}:
        return
    state = _load_cli_state()
    if state.get("starred") or state.get("star_prompt_dismissed"):
        return
    print(
        f"\n★ Thấy hữu ích? Tặng 1 sao cho unslop-text ({core.BRAND_NAME}): {core.REPO_URL}  |  chạy: unslop star",
        file=sys.stderr,
    )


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
            if rep["genre"] == "script" and rep["metrics"].get("total_words"):
                print(f"   Thời lượng nói ước tính: ~{rep['metrics'].get('estimated_spoken_seconds', 0)} giây")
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
        target_archetype=args.archetype,
    )
    if args.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.format == "markdown":
        print(core.format_gate_markdown(res))
    else:
        print(f"=== 5 CỔNG XUẤT BẢN: {res['label']} (thể loại: {res['genre']}) ===")
        for g in res["gates"]:
            mark = "✅ ĐẠT " if g["passed"] else "❌ TRƯỢT"
            print(f"CỔNG {g['gate']} [{g['name']}]: {mark} — {g['detail']}")
        extra = f" | Thời lượng nói: ~{res['estimated_spoken_seconds']}s" if res["genre"] == "script" else ""
        print(f"SlopScore: {res['slop_score']}/100 | Humanity: {res['humanity_score']}/100{extra}")
        if "archetype_match" in res:
            sel = res["archetype_match"]["selected"]
            print(f"Khuôn {sel['id']} ({sel['name']}): độ khớp {sel['fit_score']}/100")
            for gap in sel["gaps"]:
                print(f"  - {gap}")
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


def cmd_compare(args: argparse.Namespace) -> int:
    vp = core.load_voice_profile(args.voice) if args.voice else {}
    before_plain, _, _ = _read_target(args.before)
    after_plain, _, _ = _read_target(args.after)
    res = core.compare_before_after(before_plain, after_plain, genre=args.genre, voice_profile=vp or None)
    if args.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.format == "markdown":
        print(core.format_compare_markdown(res))
    else:
        print(core.format_compare_text(res))
    return 0 if res["verdict"] in {"IMPROVED", "UNCHANGED"} and res["fact_preservation"]["safe"] else 1


def cmd_learn(args: argparse.Namespace) -> int:
    records = core.load_corpus_records(args.source)
    res = core.learn_from_corpus(
        records,
        name=args.name,
        archetype_id=args.archetype_id,
        max_sample_slop=args.max_sample_slop,
        genre=args.genre,
    )
    if args.out_voice:
        vp_path = pathlib.Path(args.out_voice)
        vp_path.parent.mkdir(parents=True, exist_ok=True)
        vp_path.write_text(json.dumps(res["voice_profile"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.out_archetype:
        ar_path = pathlib.Path(args.out_archetype)
        ar_path.parent.mkdir(parents=True, exist_ok=True)
        ar_path.write_text(json.dumps(res["archetype_candidate"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.merge_archetype:
        target_ar_file = pathlib.Path(args.merge_archetype) if args.merge_archetype != "default" else core.ARCHETYPES_PATH
        ar_doc = json.loads(target_ar_file.read_text(encoding="utf-8"))
        cand = res["archetype_candidate"]
        existing = ar_doc.get("archetypes", [])
        replaced = False
        for i, item in enumerate(existing):
            if item.get("id", "").lower() == cand["id"].lower():
                existing[i] = cand
                replaced = True
                break
        if not replaced:
            existing.append(cand)
        ar_doc["archetypes"] = existing
        target_ar_file.write_text(json.dumps(ar_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    cs = res["corpus_summary"]
    ov = res["overall_metrics"]
    ar = res["archetype_candidate"]
    print(f"=== HỌC CORPUS ẨN DANH: {res['name']} ===")
    print(f"Đầu vào: {cs['total_input']} bài · Hợp lệ: {cs['kept_clean']} · Lọc ngắn: {cs['skipped_short']} · Lọc slop>{cs['max_sample_slop']}: {cs['skipped_high_slop']}")
    print(f"Ẩn danh PII: đã gỡ {res['privacy']['pii_tokens_redacted']} URL/handle/email/SĐT · 0 câu nguyên văn lưu lại.")
    print(
        f"DNA tổng thể: trung vị {ov['median_words']} từ · đoạn TB {ov['avg_para_words']} từ (bSD {ov['block_sd']}) · "
        f"câu TB {ov['avg_sentence_words']} từ (CV {ov['cv']}) · dòng trống {int(round(ov['double_newline_ratio']*100))}% · "
        f"emoji TV {ov['emoji_median']} · SlopScore TB {ov['avg_slop_score']}/100"
    )
    if res["top_vs_bottom"]:
        tvb = res["top_vs_bottom"]
        t20 = tvb["top_20_pct"]
        b50 = tvb["bottom_50_pct"]
        print(
            f"Phân tầng TOP 20% vs BOTTOM 50% (gấp {tvb['engagement_multiplier']}x tương tác): "
            f"từ {t20['median_words']} vs {b50['median_words']} · CV {t20['cv']} vs {b50['cv']} · "
            f"ảnh {int(round(t20['image_ratio']*100))}% vs {int(round(b50['image_ratio']*100))}%"
        )
    print(f"Đề xuất Archetype: {ar['id']} — {ar['name']}")
    print(f"  Hook chủ đạo: {ar['hook_pattern']}")
    if args.out_voice:
        print(f"  Đã ghi Voice Profile → {args.out_voice}")
    if args.out_archetype:
        print(f"  Đã ghi Archetype JSON → {args.out_archetype}")
    if args.merge_archetype:
        print(f"  Đã nạp {ar['id']} vào tệp Archetypes.")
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
    print(f"Tổng số luật regex trong rules/rules.json: {len(rules)} (+ các bộ đo nhịp, nói, chữ ảnh, lặp, định dạng và giọng người)")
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
            print(f"{mark} {d['id']:36s} | genre={d['genre']:14s} | slop={d['slop_score']:3d}{extra}")
        print(f"\nKET LUAN EVAL: {passed}/{len(cases)} ca đạt")
    return 0 if passed == len(cases) else 1


def cmd_benchmark(args: argparse.Namespace) -> int:
    bm = core.run_benchmark()
    if args.json:
        print(json.dumps(bm, ensure_ascii=False, indent=2))
        return 0 if bm["passed"] else 1
    cm = bm["confusion_matrix"]
    print(f"=== BENCHMARK CHẤT LƯỢNG LINTER unslop-text v{bm['version']} ({bm['total_cases']} ca) ===")
    print(f"Ma trận nhầm lẫn : TP={cm['tp']} | TN={cm['tn']} | FP={cm['fp']} | FN={cm['fn']}")
    print(f"Precision        : {bm['precision']*100:.1f}%")
    print(f"Recall           : {bm['recall']*100:.1f}%")
    print(f"F1 Score         : {bm['f1']*100:.1f}%")
    print(f"False Positive   : {bm['false_positive_rate']*100:.1f}%")
    print(f"Tách biệt điểm   : Slop TB={bm['avg_slop_case_score']} vs Sạch TB={bm['avg_clean_case_score']} (khoảng cách +{bm['separation_gap']} điểm)")
    print("Phân bố theo 9 thể loại:")
    for g, st in sorted(bm["by_genre"].items()):
        print(f"  - {g:14s}: {st['correct']}/{st['cases']} đạt (slop={st['slop_cases']}, sạch={st['clean_cases']})")
    print(f"KET LUAN BENCHMARK: {'PASS' if bm['passed'] else 'FAIL'}")
    return 0 if bm["passed"] else 1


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


def cmd_template(args: argparse.Namespace) -> int:
    data = core.load_templates()
    tpls = data.get("templates", [])
    if args.tpl_cmd == "list":
        hits = core.list_templates(domain=args.domain)
        if args.json:
            print(json.dumps({"domains": data.get("domains", []), "count": len(hits), "templates": hits}, ensure_ascii=False, indent=2))
            return 0
        print(f"Kho Template thực chiến: {len(hits)} mẫu ({len(data.get('domains', []))} mảng)")
        for t in hits:
            lo, hi = t["target_words"]
            print(f"  {t['id']} | {t['domain']:22s} | {t['genre']:11s} | {t['archetype']} | {lo}–{hi} từ | {t['name']}")
        return 0

    if args.tpl_cmd == "show":
        q = args.query.strip().lower()
        hits = [t for t in tpls if q == t["id"].lower() or q in t["name"].lower() or q in t["domain"].lower()]
        if not hits:
            print(f"Không tìm thấy template khớp '{args.query}'.", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(hits, ensure_ascii=False, indent=2))
            return 0
        for t in hits:
            print(f"=== {t['id']} — {t['name']} ({t['domain']} · --genre {t['genre']} · {t['archetype']} · {t['voice_code']}) ===")
            print("  Khung nhịp:")
            for b in t["beats"]:
                print(f"    {b}")
            print(f"  Dữ kiện bắt buộc: {'; '.join(t['required_facts'])}")
            print(f"  Tránh tuyệt đối : {'; '.join(t['avoid'])}")
            print(f"  Ảnh / Hình đi kèm: {t['visual_pairing']}")
        return 0

    if args.tpl_cmd == "compose":
        tids = [x.strip() for x in args.templates.split(",")] if args.templates else None
        facts = [x.strip() for x in args.facts.split(";")] if args.facts else None
        brief = core.compose_multi_angle_brief(
            args.topic,
            domain=args.domain,
            template_ids=tids,
            facts=facts,
            icp=args.icp,
        )
        if args.json:
            print(json.dumps(brief, ensure_ascii=False, indent=2))
            return 0
        print(f"=== DÀN Ý ĐA GÓC TỪ 1 CHỦ ĐỀ: {brief['topic']} ({brief['angle_count']} góc) ===")
        print(f"ICP: {brief['icp']}")
        if brief["provided_facts"]:
            print(f"Dữ kiện thật: {'; '.join(brief['provided_facts'])}")
        for ang in brief["angles"]:
            lo, hi = ang["target_words"]
            print(f"\n[{ang['template_id']}] {ang['name']} (--genre {ang['genre']} · {ang['archetype']} · {lo}–{hi} từ)")
            for b in ang["beats"]:
                print(f"  {b}")
            print(f"  ↳ Kiểm định: {ang['verify_command']}")
        return 0
    return 2


def cmd_star(args: argparse.Namespace) -> int:
    """Nút thả sao 1 chạm cho repo GitHub teddiesloco/unslop-text."""
    state = _load_cli_state()
    if args.dismiss:
        state["star_prompt_dismissed"] = True
        _save_cli_state(state)
        if args.json:
            print(json.dumps({"dismissed": True, "repo": core.REPO_URL}, ensure_ascii=False))
        else:
            print("Đã tắt dòng nhắc thả sao trên máy này. Cảm ơn bạn đã dùng unslop-text!")
        return 0

    if args.status:
        info = {
            "repo": core.REPO_SLUG,
            "url": core.REPO_URL,
            "author": core.BRAND_NAME,
            "license": "MIT",
            "gh_available": bool(shutil.which("gh")),
            "local_state": state,
            "star_command": f"gh api -X PUT user/starred/{core.REPO_SLUG}",
        }
        if args.json:
            print(json.dumps(info, ensure_ascii=False, indent=2))
        else:
            print(f"Repo    : {core.REPO_URL}")
            print(f"Tác giả : {core.BRAND_NAME} (MIT License)")
            print(f"Trạng thái máy: starred={bool(state.get('starred'))} · dismissed={bool(state.get('star_prompt_dismissed'))}")
            print(f"Lệnh thả sao nhanh: gh api -X PUT user/starred/{core.REPO_SLUG}")
        return 0

    gh_bin = shutil.which("gh")
    if args.yes and gh_bin:
        proc = subprocess.run(
            [gh_bin, "api", "-X", "PUT", f"user/starred/{core.REPO_SLUG}"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        ok = proc.returncode == 0
        if ok:
            state["starred"] = True
            _save_cli_state(state)
        payload = {
            "starred": ok,
            "method": "gh-cli",
            "repo": core.REPO_URL,
            "author": core.BRAND_NAME,
            "error": "" if ok else (proc.stderr.strip() or proc.stdout.strip()),
        }
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        elif ok:
            print(f"⭐ Cảm ơn bạn đã thả sao cho {core.REPO_SLUG} ({core.BRAND_NAME})!")
        else:
            print(f"Chưa thả sao qua gh được ({payload['error']}). Mở trực tiếp: {core.REPO_URL}", file=sys.stderr)
        return 0 if ok else 1

    if args.open:
        opened = webbrowser.open(core.REPO_URL)
        if args.json:
            print(json.dumps({"opened_browser": opened, "repo": core.REPO_URL}, ensure_ascii=False))
        else:
            print(f"⭐ Đã mở trang GitHub: {core.REPO_URL} — bấm nút Star ở góc trên phải nhé!")
        return 0

    # Mặc định: in nút/hướng dẫn rõ ràng, không tự ý thực thi hành động mạng khi chưa có --yes hoặc --open
    if args.json:
        print(json.dumps({
            "repo": core.REPO_SLUG,
            "url": core.REPO_URL,
            "author": core.BRAND_NAME,
            "license": "MIT",
            "gh_available": bool(gh_bin),
            "actions": {
                "star_via_gh": "unslop star --yes",
                "open_in_browser": "unslop star --open",
                "dismiss_nudge": "unslop star --dismiss",
            },
        }, ensure_ascii=False, indent=2))
    else:
        print(f"⭐ Ủng hộ dự án nguồn mở unslop-text ({core.BRAND_NAME} · MIT License)")
        print(f"   Trang GitHub     : {core.REPO_URL}")
        if gh_bin:
            print("   Thả sao 1 lệnh   : unslop star --yes")
        print("   Mở trình duyệt   : unslop star --open")
        print("   Tắt dòng nhắc    : unslop star --dismiss")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    checks: list[tuple[str, bool, str]] = []
    # 1. Core files exist
    required = [
        "SKILL.md", "README.md", "LICENSE", "NOTICE", "CITATION.cff", "llms.txt", "pyproject.toml",
        "rules/rules.json", "rules/archetypes.json", "rules/templates.json",
        "scripts/unslop_core.py", "scripts/unslop_cli.py", "scripts/unslop_lint.py",
        "scripts/unslop_mcp.py", "scripts/unslop_bench.py", "scripts/build_full.py", "scripts/install_hosts.py",
        "evals/evals.json",
        "references/khuon-viet-va-spacing.md", "references/chuyen-doi-va-ke-chuyen.md",
        "references/kich-ban-va-chu-tren-anh.md", "references/templates-da-mang.md",
        "references/vi-du-1-chu-de-5-goc.md", "references/quy-trinh-deep-research-viral.md",
    ]
    missing = [r for r in required if not (core.ROOT / r).exists()]
    checks.append(("Tệp cốt lõi & branding/license", len(missing) == 0, "đủ" if not missing else f"thiếu: {', '.join(missing)}"))

    # 2. Multi-agent plugin manifests valid JSON
    plugin_files = [
        ".mcp.json",
        "gemini-extension.json",
        "opencode.json",
        ".claude-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        ".codex-plugin/plugin.json",
        ".cursor/mcp.json",
        ".vscode/mcp.json",
    ]
    bad_plugins: list[str] = []
    for pf in plugin_files:
        fp = core.ROOT / pf
        if not fp.exists():
            bad_plugins.append(f"thiếu {pf}")
            continue
        try:
            json.loads(fp.read_text(encoding="utf-8"))
        except Exception as e:
            bad_plugins.append(f"lỗi JSON {pf}: {e}")
    checks.append(("Plugin manifest đa agent coding", len(bad_plugins) == 0, f"{len(plugin_files)}/8 manifest hợp lệ" if not bad_plugins else "; ".join(bad_plugins)))

    # 3. Rules JSON valid & regex compilable
    try:
        rdata = core.load_rules()
        bad_rx = []
        for rule in rdata["rules"]:
            try:
                re.compile(rule["pattern"])
            except re.error as e:
                bad_rx.append(f"{rule['id']}: {e}")
        checks.append(("rules/rules.json hợp lệ", len(bad_rx) == 0 and len(rdata["genres"]) >= 9, f"{len(rdata['rules'])} luật, {len(rdata['genres'])} thể loại" if not bad_rx else "; ".join(bad_rx)))
    except Exception as e:
        checks.append(("rules/rules.json hợp lệ", False, str(e)))

    # 4. Voices & archetypes catalog count
    voices = core.list_voices()
    checks.append(("Danh mục giọng văn", len(voices) >= 80, f"{len(voices)} mã giọng"))
    ars = core.load_archetypes().get("archetypes", [])
    ar_range = f"{ars[0]['id']}..{ars[-1]['id']}" if ars else "0"
    checks.append(("Danh mục khuôn viết & spacing", len(ars) >= 11, f"{len(ars)} khuôn ({ar_range})"))

    # 5. Evals JSON valid
    try:
        ev = json.loads((core.ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))
        checks.append(("Bộ eval kiểm định", len(ev.get("cases", [])) >= 40, f"{len(ev.get('cases', []))} ca kiểm thử"))
    except Exception as e:
        checks.append(("Bộ eval kiểm định", False, str(e)))

    # 6. Zero CJK / Cyrillic leak in repo text files
    cjk_re = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf\u0400-\u04ff]")
    leaks: list[str] = []
    for p in core.ROOT.rglob("*"):
        if any(part in {".git", "__pycache__", "dist"} for part in p.parts):
            continue
        if p.is_file() and p.suffix.lower() in {".md", ".py", ".json", ".yml", ".yaml", ".txt", ".toml", ".cff", ".mdc"}:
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
    genres = list(core.load_rules()["genres"].keys())
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--no-star-prompt", action="store_true", default=argparse.SUPPRESS, help="Ẩn dòng gợi ý thả sao GitHub ở cuối output text")

    p = argparse.ArgumentParser(
        prog="unslop",
        parents=[common],
        description=f"UNSLOP-TEXT v{core.VERSION} ({core.BRAND_NAME}) — triệt tận gốc AI slop cho mọi text, script, caption, chữ trên ảnh, fanpage & salepage.",
    )
    p.add_argument("--version", action="version", version=f"unslop-text {core.VERSION} ({core.BRAND_NAME}) — {core.REPO_URL}")
    sub = p.add_subparsers(dest="command")

    # lint
    p_lint = sub.add_parser("lint", parents=[common], help="Chấm SlopScore 0–100 trên 7 chiều & 9 thể loại")
    p_lint.add_argument("targets", nargs="*", help="Tệp, thư mục hoặc '-' cho stdin")
    p_lint.add_argument("--demo", action="store_true", help="Chạy ví dụ mẫu")
    p_lint.add_argument("--genre", default=None, choices=genres, help="Hồ sơ thể loại (gồm script & visual_text)")
    p_lint.add_argument("--voice", default=None, help="Đường dẫn tệp JSON hồ sơ giọng")
    p_lint.add_argument("--config", default=None, help="Đường dẫn .unsloprc.json")
    p_lint.add_argument("--format", default="text", choices=["text", "json", "markdown", "sarif"], help="Định dạng đầu ra")
    p_lint.add_argument("--fail-above", type=int, default=None, help="Ngưỡng SlopScore trượt CI (mặc định 40)")
    p_lint.add_argument("--strict", action="store_true", help="Trả mã lỗi 1 nếu có bất kỳ cảnh báo nào")
    p_lint.add_argument("--prompt", action="store_true", help="Kèm prompt biên tập 2 lượt ở cuối")
    p_lint.set_defaults(func=cmd_lint)

    # gate
    p_gate = sub.add_parser("gate", parents=[common], help="Chạy 5 Cổng Xuất Bản + kiểm 3 Vùng Đỏ + đối chiếu Archetype")
    p_gate.add_argument("target", nargs="?", default="-", help="Tệp hoặc '-' cho stdin")
    p_gate.add_argument("--genre", default="social", choices=genres)
    p_gate.add_argument("--archetype", default=None, help="Đối chiếu thêm khuôn AR-01..AR-11")
    p_gate.add_argument("--voice", default=None)
    p_gate.add_argument("--config", default=None)
    p_gate.add_argument("--format", default="text", choices=["text", "json", "markdown"])
    p_gate.set_defaults(func=cmd_gate)

    # clean
    p_clean = sub.add_parser("clean", parents=[common], help="Dọn rác kỹ thuật an toàn (H3/H4/H6)")
    p_clean.add_argument("target", nargs="?", default="-", help="Tệp hoặc '-' cho stdin")
    p_clean.add_argument("--out", default=None, help="Ghi kết quả ra tệp mới")
    p_clean.add_argument("--in-place", action="store_true", help="Ghi đè tệp gốc")
    p_clean.add_argument("--dry-run", action="store_true", help="Chỉ báo các chỗ sẽ dọn, không ghi")
    p_clean.set_defaults(func=cmd_clean)

    # compare
    p_cmp = sub.add_parser("compare", parents=[common], help="Đối chiếu Trước → Sau (SlopScore delta + bảo toàn dữ kiện thật)")
    p_cmp.add_argument("before", help="Tệp bản gốc trước khi sửa")
    p_cmp.add_argument("after", help="Tệp bản mới sau khi sửa")
    p_cmp.add_argument("--genre", default="social", choices=genres)
    p_cmp.add_argument("--voice", default=None)
    p_cmp.add_argument("--format", default="text", choices=["text", "json", "markdown"])
    p_cmp.set_defaults(func=cmd_compare)

    # learn
    p_learn = sub.add_parser("learn", parents=[common], help="Học DNA ẩn danh từ tập 10–500+ bài mẫu (.jsonl/.json/.csv/thư mục)")
    p_learn.add_argument("source", help="Đường dẫn thư mục hoặc tệp .jsonl / .json / .csv / .md")
    p_learn.add_argument("--name", default="custom-style", help="Tên định danh ẩn danh cho bộ khuôn")
    p_learn.add_argument("--archetype-id", default=None, help="Mã khuôn tùy chọn (VD: AR-11)")
    p_learn.add_argument("--genre", default="social", choices=genres)
    p_learn.add_argument("--max-sample-slop", type=int, default=45, help="Tự loại bài mẫu dính SlopScore vượt ngưỡng này")
    p_learn.add_argument("--out-voice", default=None, help="Ghi Voice Profile JSON ra đường dẫn này")
    p_learn.add_argument("--out-archetype", default=None, help="Ghi Archetype Candidate JSON ra đường dẫn này")
    p_learn.add_argument("--merge-archetype", nargs="?", const="default", default=None, help="Nạp thẳng vào rules/archetypes.json (hoặc tệp JSON chỉ định)")
    p_learn.add_argument("--json", action="store_true")
    p_learn.set_defaults(func=cmd_learn)

    # voice
    p_voice = sub.add_parser("voice", parents=[common], help="Quản lý danh mục giọng & trích xuất hồ sơ giọng")
    vsub = p_voice.add_subparsers(dest="voice_cmd", required=True)
    v_list = vsub.add_parser("list", parents=[common], help="Liệt kê toàn bộ mã giọng")
    v_list.add_argument("--json", action="store_true")
    v_show = vsub.add_parser("show", parents=[common], help="Tìm giọng theo mã hoặc từ khóa")
    v_show.add_argument("query")
    v_show.add_argument("--json", action="store_true")
    v_ext = vsub.add_parser("extract", parents=[common], help="Trích xuất Style Fingerprint từ bài mẫu")
    v_ext.add_argument("files", nargs="+")
    v_ext.add_argument("--name", default="custom-voice")
    v_ext.add_argument("--out", default=None)
    p_voice.set_defaults(func=cmd_voice)

    # platform
    p_plat = sub.add_parser("platform", parents=[common], help="Ước lượng xu hướng nền tảng N1–N10")
    p_plat.add_argument("target", nargs="?", default="-")
    p_plat.add_argument("--genre", default="general", choices=genres)
    p_plat.add_argument("--json", action="store_true")
    p_plat.set_defaults(func=cmd_platform)

    # prompt
    p_pr = sub.add_parser("prompt", parents=[common], help="Sinh prompt biên tập 2 lượt có dẫn chứng")
    p_pr.add_argument("target", nargs="?", default="-")
    p_pr.add_argument("--mode", default="sua")
    p_pr.add_argument("--genre", default="general", choices=genres)
    p_pr.add_argument("--voice-code", default=None)
    p_pr.add_argument("--voice", default=None)
    p_pr.set_defaults(func=cmd_prompt)

    # rules
    p_rules = sub.add_parser("rules", parents=[common], help="Liệt kê toàn bộ luật kiểm định")
    p_rules.add_argument("--dimension", default=None)
    p_rules.add_argument("--json", action="store_true")
    p_rules.set_defaults(func=cmd_rules)

    # eval
    p_eval = sub.add_parser("eval", parents=[common], help="Chạy bộ kiểm định tự động (44+ ca)")
    p_eval.add_argument("--json", action="store_true")
    p_eval.set_defaults(func=cmd_eval)

    # benchmark
    p_bm = sub.add_parser("benchmark", parents=[common], help="Đo Precision / Recall / F1 / False Positive Rate trên bộ kiểm định")
    p_bm.add_argument("--json", action="store_true")
    p_bm.set_defaults(func=cmd_benchmark)

    # archetype
    p_ar = sub.add_parser("archetype", parents=[common], help="Tra cứu & đối chiếu 11 khuôn viết, spacing, TMĐT, script và chữ trên ảnh (AR-01..AR-11)")
    asub = p_ar.add_subparsers(dest="ar_cmd", required=True)
    a_list = asub.add_parser("list", parents=[common], help="Liệt kê 11 khuôn viết")
    a_list.add_argument("--json", action="store_true")
    a_show = asub.add_parser("show", parents=[common], help="Xem chi tiết 1 khuôn viết")
    a_show.add_argument("query")
    a_show.add_argument("--json", action="store_true")
    a_match = asub.add_parser("match", parents=[common], help="Đo độ khớp spacing/nhịp của văn bản với các khuôn viết")
    a_match.add_argument("target", nargs="?", default="-")
    a_match.add_argument("--target-id", default=None, help="Đối chiếu với mã cụ thể (VD: AR-03, AR-09, AR-10, AR-11)")
    a_match.add_argument("--json", action="store_true")
    p_ar.set_defaults(func=cmd_archetype)

    # template
    p_tpl = sub.add_parser("template", parents=[common], help="Kho 14 template × 7 mảng & sinh dàn ý đa góc từ 1 chủ đề")
    tsub = p_tpl.add_subparsers(dest="tpl_cmd", required=True)
    t_list = tsub.add_parser("list", parents=[common], help="Liệt kê 12 template thực chiến theo mảng")
    t_list.add_argument("--domain", default=None, help="Lọc theo mảng (tech-ai-builder, business-sme-ops, personal-brand-story, sales-offer-conversion, video-reels-script, visual-carousel-card)")
    t_list.add_argument("--json", action="store_true")
    t_show = tsub.add_parser("show", parents=[common], help="Xem chi tiết 1 template (VD: TPL-06)")
    t_show.add_argument("query")
    t_show.add_argument("--json", action="store_true")
    t_cmp = tsub.add_parser("compose", parents=[common], help="Từ 1 chủ đề sinh trọn bộ dàn ý đa góc cho nhiều kênh")
    t_cmp.add_argument("--topic", required=True, help="Chủ đề gốc cần triển khai đa góc")
    t_cmp.add_argument("--domain", default=None, help="Lọc theo 1 mảng cụ thể")
    t_cmp.add_argument("--templates", default=None, help="Danh sách mã cách nhau bằng dấu phẩy (VD: TPL-01,TPL-03,TPL-11,TPL-12)")
    t_cmp.add_argument("--facts", default=None, help="Các dữ kiện thật phân tách bằng dấu chấm phẩy ';'")
    t_cmp.add_argument("--icp", default=None, help="Chân dung 1 ICP duy nhất")
    t_cmp.add_argument("--json", action="store_true")
    p_tpl.set_defaults(func=cmd_template)

    # doctor
    p_doc = sub.add_parser("doctor", parents=[common], help="Tự kiểm tính toàn vẹn của gói & plugin manifests")
    p_doc.add_argument("--json", action="store_true")
    p_doc.set_defaults(func=cmd_doctor)

    # star
    p_star = sub.add_parser("star", parents=[common], help="⭐ Thả sao ủng hộ repo GitHub teddiesloco/unslop-text")
    p_star.add_argument("--yes", action="store_true", help="Thực thi thả sao ngay qua GitHub CLI (gh)")
    p_star.add_argument("--open", action="store_true", help="Mở trang GitHub trên trình duyệt để bấm Star")
    p_star.add_argument("--dismiss", action="store_true", help="Tắt dòng gợi ý thả sao ở cuối lệnh CLI")
    p_star.add_argument("--status", action="store_true", help="Xem thông tin repo & trạng thái thả sao")
    p_star.add_argument("--json", action="store_true")
    p_star.set_defaults(func=cmd_star)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help()
        return 0
    try:
        rc = int(args.func(args))
        _maybe_print_star_nudge(args)
        return rc
    except (FileNotFoundError, IsADirectoryError, ValueError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
