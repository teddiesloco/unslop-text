"""Kiểm thử toàn bộ lệnh CLI, bộ dọn rác an toàn và khả năng tương thích ngược."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLI = str(ROOT / "scripts" / "unslop_cli.py")
LINT = str(ROOT / "scripts" / "unslop_lint.py")


def run_py(script: str, args: list[str], stdin_text: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, script, *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        cwd=str(ROOT),
        timeout=30,
    )


class TestCLIAndClean(unittest.TestCase):
    def test_doctor_and_eval_pass(self) -> None:
        r_doc = run_py(CLI, ["doctor", "--json"])
        self.assertEqual(r_doc.returncode, 0, msg=r_doc.stdout + r_doc.stderr)
        d = json.loads(r_doc.stdout)
        self.assertTrue(d["passed"])

        r_eval = run_py(CLI, ["eval", "--json"])
        self.assertEqual(r_eval.returncode, 0, msg=r_eval.stdout + r_eval.stderr)
        ev = json.loads(r_eval.stdout)
        self.assertEqual(ev["passed"], ev["total"])
        self.assertGreaterEqual(ev["total"], 44)
        self.assertEqual(r_eval.stderr.strip(), "", msg="JSON mode phải không in dòng nhắc thả sao vào stderr")

        r_bm = run_py(CLI, ["benchmark", "--json"])
        self.assertEqual(r_bm.returncode, 0, msg=r_bm.stdout + r_bm.stderr)
        bm = json.loads(r_bm.stdout)
        self.assertTrue(bm["passed"])
        self.assertEqual(bm["f1"], 1.0)

    def test_lint_demo_json_sarif_and_stdin(self) -> None:
        r_demo = run_py(CLI, ["lint", "--demo", "--format", "json"])
        self.assertEqual(r_demo.returncode, 1)
        data = json.loads(r_demo.stdout)
        self.assertGreaterEqual(data["slop_score"], 60)

        r_sarif = run_py(CLI, ["lint", "--demo", "--format", "sarif"])
        self.assertEqual(r_sarif.returncode, 1)
        sarif = json.loads(r_sarif.stdout)
        self.assertEqual(sarif["version"], "2.1.0")

        clean_input = "Sáng nay 7h15 mình sửa xong lỗi bảng lương, tiết kiệm 35 phút nhập tay mỗi tuần đấy."
        r_stdin = run_py(CLI, ["lint", "-", "--genre", "social", "--format", "json"], stdin_text=clean_input)
        self.assertEqual(r_stdin.returncode, 0, msg=r_stdin.stdout)

    def test_clean_safe_artifacts(self) -> None:
        dirty = (
            "<think>Internal reasoning here.</think>\n"
            "Chắc chắn rồi! Dưới đây là bản tóm tắt dành cho bạn:\n\n"
            "Doanh thu tháng 11 đạt 420 triệu đồng 【2†source】, tăng 12% so với tháng 10 citeturn0search3.\n\n"
            "Nếu bạn muốn, mình có thể viết thêm bản ngắn hơn!"
        )
        r = run_py(CLI, ["clean", "-"], stdin_text=dirty)
        self.assertEqual(r.returncode, 0)
        self.assertNotIn("<think>", r.stdout)
        self.assertNotIn("Chắc chắn rồi!", r.stdout)
        self.assertNotIn("【2†source】", r.stdout)
        self.assertNotIn("citeturn0search3", r.stdout)
        self.assertNotIn("Nếu bạn muốn", r.stdout)
        self.assertIn("420 triệu đồng", r.stdout)
        self.assertIn("12%", r.stdout)

    def test_voice_archetype_platform_prompt_rules(self) -> None:
        r_vlist = run_py(CLI, ["voice", "list", "--json"])
        self.assertEqual(r_vlist.returncode, 0)
        self.assertGreaterEqual(len(json.loads(r_vlist.stdout)), 82)

        r_vshow = run_py(CLI, ["voice", "show", "CN-11", "--json"])
        self.assertEqual(r_vshow.returncode, 0)
        self.assertEqual(json.loads(r_vshow.stdout)[0]["code"], "CN-11")

        r_alist = run_py(CLI, ["archetype", "list", "--json"])
        self.assertEqual(r_alist.returncode, 0)
        self.assertEqual(len(json.loads(r_alist.stdout)), 14)

        r_amatch = run_py(CLI, ["archetype", "match", "-", "--target-id", "AR-01", "--json"], stdin_text="\"Cloudflare $5/tháng.\"\n\nTới lúc nhận bill $730 vì quên 1 cái index.")
        self.assertEqual(r_amatch.returncode, 0)
        self.assertEqual(json.loads(r_amatch.stdout)["selected"]["id"], "AR-01")

        r_plat = run_py(CLI, ["platform", "-", "--json"], stdin_text="Chắc chắn rồi! Dưới đây là bài viết không chỉ hay mà còn đẹp. Nếu bạn muốn, mình có thể sửa tiếp!")
        self.assertEqual(r_plat.returncode, 0)
        self.assertEqual(json.loads(r_plat.stdout)["platform_hint"]["leaning"], "N1")

        r_prompt = run_py(CLI, ["prompt", "-"], stdin_text="Trong kỷ nguyên số, đây là chìa khóa vàng.")
        self.assertEqual(r_prompt.returncode, 0)
        self.assertIn("LƯỢT 1", r_prompt.stdout)
        self.assertIn("LƯỢT 2", r_prompt.stdout)

        r_rules = run_py(CLI, ["rules", "--json"])
        self.assertEqual(r_rules.returncode, 0)
        self.assertGreaterEqual(len(json.loads(r_rules.stdout)), 45)

    def test_backward_compat_lint_and_voice_extract_file(self) -> None:
        r_compat = run_py(LINT, ["--demo"])
        self.assertEqual(r_compat.returncode, 1)
        self.assertIn("SlopScore", r_compat.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            sample = pathlib.Path(tmp) / "s1.txt"
            out_fp = pathlib.Path(tmp) / "voice.json"
            sample.write_text("Sáng nay mình ngồi sửa lại 3 bảng số liệu, gọn được nửa tiếng đấy.\n\nLàm gọn vậy thấy nhẹ đầu hơn hẳn.", encoding="utf-8")
            r_ext = run_py(CLI, ["voice", "extract", str(sample), "--name", "test-v", "--out", str(out_fp)])
            self.assertEqual(r_ext.returncode, 0)
            self.assertTrue(out_fp.exists())
            self.assertEqual(json.loads(out_fp.read_text(encoding="utf-8"))["name"], "test-v")

    def test_compare_learn_gate_markdown_and_star_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = pathlib.Path(tmp)
            b_file = tdir / "before.md"
            a_file = tdir / "after.md"
            b_file.write_text("Trong kỷ nguyên số, giải pháp toàn diện giảm lỗi từ 12% xuống 3% trong 2 tuần.", encoding="utf-8")
            a_file.write_text("Nhóm vận hành vừa giảm lỗi từ 12% xuống 3% trong 2 tuần nhờ bỏ 1 bước nhập tay.", encoding="utf-8")
            r_cmp = run_py(CLI, ["compare", str(b_file), str(a_file), "--genre", "social", "--format", "json"])
            self.assertEqual(r_cmp.returncode, 0, msg=r_cmp.stdout + r_cmp.stderr)
            self.assertEqual(json.loads(r_cmp.stdout)["verdict"], "IMPROVED")

            r_gmd = run_py(CLI, ["gate", str(a_file), "--genre", "social", "--archetype", "AR-01", "--format", "markdown", "--no-star-prompt"])
            self.assertEqual(r_gmd.returncode, 0, msg=r_gmd.stdout)
            self.assertIn("5 Cổng Xuất Bản", r_gmd.stdout)
            self.assertIn("AgentSea", r_gmd.stdout)

            corpus = tdir / "posts.jsonl"
            lines = [
                json.dumps({
                    "text": f"Sáng nay lúc 7h{10+i} mình dọn xong {i*5} đơn hàng và cắt được 20 phút nhập tay đấy.",
                    "reactions": 300 if i < 2 else 30,
                    "shares": 40 if i < 2 else 2,
                }, ensure_ascii=False)
                for i in range(8)
            ]
            corpus.write_text("\n".join(lines) + "\n", encoding="utf-8")
            out_v = tdir / "learned-voice.json"
            out_a = tdir / "learned-ar.json"
            r_learn = run_py(CLI, ["learn", str(corpus), "--name", "cli-test", "--out-voice", str(out_v), "--out-archetype", str(out_a), "--json"])
            self.assertEqual(r_learn.returncode, 0, msg=r_learn.stdout + r_learn.stderr)
            self.assertTrue(out_v.exists() and out_a.exists())

            r_star = run_py(CLI, ["star", "--status", "--json"])
            self.assertEqual(r_star.returncode, 0)
            st = json.loads(r_star.stdout)
            self.assertEqual(st["repo"], "teddiesloco/unslop-text")
            self.assertEqual(st["license"], "Apache-2.0")

            r_tlist = run_py(CLI, ["template", "list", "--json"])
            self.assertEqual(r_tlist.returncode, 0)
            self.assertEqual(json.loads(r_tlist.stdout)["count"], 27)

            r_tcmp = run_py(CLI, ["template", "compose", "--topic", "Kiểm sổ quỹ 18 phút", "--facts", "12 người;4 tiếng xuống 18 phút", "--json"])
            self.assertEqual(r_tcmp.returncode, 0)
            self.assertEqual(json.loads(r_tcmp.stdout)["angle_count"], 5)

            r_bm = run_py(CLI, ["benchmark"])
            self.assertEqual(r_bm.returncode, 0, msg=r_bm.stderr)
            self.assertIn("KET LUAN BENCHMARK: PASS", r_bm.stdout)


if __name__ == "__main__":
    unittest.main()
