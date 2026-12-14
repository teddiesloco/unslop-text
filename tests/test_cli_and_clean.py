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
        self.assertGreaterEqual(ev["total"], 30)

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
        self.assertEqual(len(json.loads(r_alist.stdout)), 8)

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


if __name__ == "__main__":
    unittest.main()
