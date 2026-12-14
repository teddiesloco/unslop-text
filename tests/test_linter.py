"""Kiểm thử lõi phân tích 7 chiều, 7 thể loại, đa định dạng (HTML/DOCX/thư mục), SARIF và Archetype."""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import unslop_core as core  # noqa: E402
import unslop_lint as compat_lint  # noqa: E402


class TestUnslopCore(unittest.TestCase):
    def test_heavy_slop_scores_high_and_reports_evidence_spans(self) -> None:
        sample = (
            "Chắc chắn rồi! Dưới đây là bài viết dành cho bạn:\n\n"
            "Trong kỷ nguyên số phát triển như vũ bão, giải pháp toàn diện này không chỉ tiết kiệm thời gian "
            "mà còn mở khóa tiềm năng, mang lại trải nghiệm liền mạch và nâng tầm vị thế.\n"
            "Hãy bắt đầu hành trình ngay hôm nay để vươn tới thành công rực rỡ!\n"
            "Nếu bạn muốn, mình có thể viết thêm bản khác."
        )
        rep = core.analyze_text(sample, label="heavy.md", genre="sales")
        self.assertGreaterEqual(rep["slop_score"], 65)
        self.assertFalse(rep["passed"])
        self.assertGreater(rep["hard_errors"], 0)
        self.assertGreater(rep["dimensions"]["artifacts"], 0)
        self.assertGreater(rep["dimensions"]["lexical"], 0)
        self.assertGreater(rep["dimensions"]["syntax"], 0)
        for f in rep["findings"]:
            self.assertGreaterEqual(f["line"], 1)
            self.assertGreaterEqual(f["col"], 1)
            self.assertTrue(f["suggestion"])

    def test_natural_vietnamese_scores_low_with_human_counterweight(self) -> None:
        sample = (
            "Sáng nay lúc 6h45 xe chết máy giữa đường liên xã, mình dắt bộ gần 1 km mới tới tiệm sửa xe chú Bảy.\n\n"
            "Chú tháo bugi ra thấy đen sì, thay cái mới hết 50 nghìn. Tới trường trễ mất 15 phút tiết một, "
            "nhưng được cái về nhà kịp ăn cơm trưa đấy."
        )
        rep = core.analyze_text(sample, label="natural.md", genre="social")
        self.assertLessEqual(rep["slop_score"], 15)
        self.assertTrue(rep["passed"])
        self.assertLess(rep["dimensions"]["human_counterweight"], 0)
        self.assertTrue(rep["human_signals"])

    def test_administrative_genre_exempts_standard_formulas_and_catches_h7(self) -> None:
        good_doc = (
            "Giao Sở Nội vụ chủ trì, phối hợp với các sở, ngành và Ủy ban nhân dân các xã, phường tổ chức "
            "kiểm kê tài liệu lưu trữ giấy hoàn thành trong tháng 9/2027; theo dõi, đôn đốc, tổng hợp kết quả "
            "báo cáo Ủy ban nhân dân tỉnh trước ngày 15/12 hằng năm./.\n"
            "Yêu cầu việc triển khai bảo đảm thiết thực, tiết kiệm, hiệu quả."
        )
        rep_good = core.analyze_text(good_doc, genre="administrative")
        self.assertLessEqual(rep_good["slop_score"], 15)
        self.assertTrue(rep_good["passed"])

        outdated_doc = (
            "ỦY BAN NHÂN DÂN HUYỆN AN BÌNH ban hành công văn căn cứ Hướng dẫn số 36-HD/VPTW."
        )
        rep_old = core.analyze_text(outdated_doc, genre="administrative")
        rule_ids = {f["rule_id"] for f in rep_old["findings"]}
        self.assertIn("H7_OUTDATED_DISTRICT", rule_ids)
        self.assertIn("H7_OUTDATED_36HD", rule_ids)

    def test_technical_genre_exempts_switching_steps_and_catches_secret_leak(self) -> None:
        steps = "Cắt máy cắt 471 lúc 08h15. Kiểm tra không còn điện. Đóng tiếp địa 471-76. Treo biển cấm đóng điện."
        rep = core.analyze_text(steps, genre="technical")
        self.assertLessEqual(rep["slop_score"], 10)
        rule_ids = {f["rule_id"] for f in rep["findings"]}
        self.assertNotIn("CAD_BRO_POETRY", rule_ids)

        secret_doc = "Dán khóa sk-EXAMPLE00000000000000000000 vào môi trường chạy."
        rep_sec = core.analyze_text(secret_doc, genre="technical")
        self.assertIn("RED3_SECRET_LEAK", {f["rule_id"] for f in rep_sec["findings"]})
        self.assertFalse(rep_sec["passed"])

    def test_english_genre_and_2026_tells(self) -> None:
        slop_en = (
            "In today's fast-paced world, we must delve into this tapestry of seamless solutions. "
            "It's not just a tool, it's a game-changer — elevating every workflow — let that sink in."
        )
        rep = core.analyze_text(slop_en, genre="english")
        self.assertGreaterEqual(rep["slop_score"], 50)
        codes = {f["code"] for f in rep["findings"]}
        self.assertTrue({"EN1", "EN2", "EN3"}.issubset(codes))

    def test_html_and_docx_readers_and_directory_scan(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = pathlib.Path(tmp)
            html_file = tdir / "page.html"
            html_file.write_text(
                "<!doctype html><html lang='vi'><head><style>.hero{background:linear-gradient(90deg,#6366f1,#8b5cf6);}</style></head>"
                "<body><h1>Trong kỷ nguyên số</h1><p>Giải pháp toàn diện mang lại trải nghiệm liền mạch.</p></body></html>",
                encoding="utf-8",
            )
            plain, raw, is_html = core.read_document(html_file)
            self.assertTrue(is_html)
            self.assertIn("Trong kỷ nguyên số", plain)
            rep_html = core.analyze_text(plain, label=str(html_file), genre="sales", raw_html=raw)
            self.assertIn("HTML_PURPLE_GRADIENT", {f["rule_id"] for f in rep_html["findings"]})

            # Create minimal valid .docx in memory
            docx_file = tdir / "memo.docx"
            doc_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:body><w:p><w:r><w:t>Trong kỷ nguyên số, đây là chìa khóa vàng.</w:t></w:r></w:p></w:body>'
                '</w:document>'
            )
            with zipfile.ZipFile(docx_file, "w") as zf:
                zf.writestr("word/document.xml", doc_xml)
            plain_docx, _, is_html_docx = core.read_document(docx_file)
            self.assertFalse(is_html_docx)
            self.assertIn("chìa khóa vàng", plain_docx)

            found = core.collect_target_files(tdir)
            self.assertEqual(len(found), 2)

    def test_voice_fingerprint_and_allowlist_override(self) -> None:
        samples = [
            "Tối qua mình thử sửa lại báo cáo — mất gần 2 tiếng đồng hồ — nhưng kết quả gọn hơn hẳn đấy!\n\nMình giữ lại 3 con số quan trọng nhất.",
            "Sáng nay anh em họp 20 phút — chốt xong lịch giao hàng thứ Năm — không kéo dài lan man như tuần trước!",
        ]
        fp = core.extract_voice_fingerprint(samples, name="founder-a")
        self.assertTrue(fp["uses_em_dash"])
        self.assertIn("mình", fp["preferred_pronouns"])

        text_with_dashes = "Mình thử hai cách — cách đầu mất 15 phút — cách sau mất 3 phút."
        rep_default = core.analyze_text(text_with_dashes, genre="general")
        rep_voiced = core.analyze_text(text_with_dashes, genre="general", voice_profile=fp)
        self.assertIn("FMT_EM_DASH", {f["rule_id"] for f in rep_default["findings"]})
        self.assertNotIn("FMT_EM_DASH", {f["rule_id"] for f in rep_voiced["findings"]})

    def test_publish_gate_pass_and_fail(self) -> None:
        bad = "Chào các bạn, hôm nay mình muốn chia sẻ giải pháp toàn diện [Tên sản phẩm]."
        g_bad = core.run_publish_gate(bad, genre="sales")
        self.assertFalse(g_bad["passed"])
        self.assertFalse(g_bad["gates"][0]["passed"])
        self.assertFalse(g_bad["gates"][2]["passed"])

        good = (
            "Tuần trước mình rút ngắn thời gian đối chiếu sổ quỹ của xưởng từ 4 tiếng xuống còn 18 phút.\n\n"
            "Mình bỏ 3 cột trùng lặp trong bảng Excel cũ và tách riêng mục hoàn tiền theo từng mã đơn hàng.\n\n"
            "Nếu xưởng bạn đang có 5 đến 20 người, cứ thử bỏ đúng 3 cột này trước khi mua thêm phần mềm mới."
        )
        g_good = core.run_publish_gate(good, genre="social")
        self.assertTrue(g_good["passed"], msg=json.dumps(g_good["gates"], ensure_ascii=False))

    def test_sarif_and_markdown_formatters_and_compat_check_slop(self) -> None:
        rep = core.analyze_text("Trong kỷ nguyên số, giải pháp toàn diện là chìa khóa vàng.", label="a.md")
        sarif = core.format_reports_sarif([rep])
        self.assertEqual(sarif["version"], "2.1.0")
        self.assertGreater(len(sarif["runs"][0]["results"]), 0)
        md = core.format_report_markdown(rep)
        self.assertIn("SlopScore", md)
        issues = compat_lint.check_slop("Trong kỷ nguyên số, đây là chìa khóa vàng.")
        self.assertGreaterEqual(len(issues), 2)

    def test_archetype_matching(self) -> None:
        ar03_sample = (
            "làm sao biết mình đang vững hơn?\n\n"
            "tối cuối tuần, bạn ngồi một mình ở quán quen gần 2 tiếng mà không thấy sốt ruột hay phải mở điện thoại liên tục để xem có ai nhắn không.\n"
            "bộ phim mình thích, tự mua một vé vào rạp.\n\n"
            "những hiểu lầm vụn vặt ngoài lề, bạn không còn vội nhắn tin thanh minh dài dòng cho những người vốn chẳng muốn nghe lời giải thích.\n"
            "một lời xin lỗi đáng lẽ nên nhận, không có cũng thôi.\n\n"
            "khi xung quanh ai cũng thấp thỏm chạy theo tiếng ồn, bạn chỉ lặng lẽ giữ phần việc của mình gọn gàng hơn mỗi sáng.\n\n"
            "ta nhờ chao đảo mà thêm vững vàng."
        )
        res = core.match_archetype(ar03_sample, target_id="AR-03")
        self.assertEqual(res["selected"]["id"], "AR-03")
        self.assertGreaterEqual(res["selected"]["fit_score"], 75)
        self.assertEqual(len(res["ranking"]), 8)


if __name__ == "__main__":
    unittest.main()
