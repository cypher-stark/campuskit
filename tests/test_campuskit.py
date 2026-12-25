"""Automated tests for CampusKit CLI, PDF tools, CGPA optimizer, VivaGrill, and InternShield."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "cli"))

import campuskit  # noqa: E402


class CampusKitTests(unittest.TestCase):
    def test_add_vote_and_export_problem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            prob_file = Path(tmp) / "problems.json"
            created = campuskit.add_problem(
                title="Need offline PDF compression under 200KB",
                category="PDF & Docs",
                platform="Mobile + CLI",
                urgency="High",
                description="Portal rejects larger scan PDFs.",
                author="Tester",
                problems_file=prob_file,
            )
            self.assertEqual(created["id"], "prob-101")
            self.assertEqual(created["votes"], 1)

            voted = campuskit.vote_problem("prob-101", problems_file=prob_file)
            self.assertEqual(voted["votes"], 2)

            prompt = campuskit.export_problem("prob-101", "skill-prompt", problems_file=prob_file)
            self.assertIn("skills/", prompt)
            issue = campuskit.export_problem("prob-101", "github-issue", problems_file=prob_file)
            self.assertIn("prob-101", issue)

    def test_images_to_pdf_and_inspect_under_target_kb(self) -> None:
        from PIL import Image, ImageDraw

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            img1 = tmp_dir / "board1.png"
            img2 = tmp_dir / "board2.png"
            for p in (img1, img2):
                im = Image.new("RGB", (1200, 900), color=(240, 240, 235))
                draw = ImageDraw.Draw(im)
                draw.rectangle([100, 100, 1100, 800], outline=(30, 30, 30), width=6)
                draw.text((160, 160), "CS301 Operating Systems Notes", fill=(20, 20, 20))
                im.save(p)

            out_pdf = tmp_dir / "notes.pdf"
            res = campuskit.images_to_pdf([img1, img2], out_pdf, max_kb=120, clean_board=True)
            self.assertTrue(out_pdf.exists())
            self.assertLessEqual(res["bytes"], 120 * 1024)
            self.assertTrue(res["under_limit"])

            info = campuskit.inspect_pdf(out_pdf)
            self.assertEqual(info["estimated_pages"], 2)
            self.assertTrue(info["contains_embedded_images"])

    def test_markdown_to_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            md_path = Path(tmp) / "lab.md"
            md_path.write_text("# Aim\nTest scheduling.\n\n```python\nprint('ok')\n```\n", encoding="utf-8")
            out_pdf = Path(tmp) / "lab.pdf"
            res = campuskit.markdown_to_pdf(md_path, out_pdf, title="Lab 1", author="Roll 42")
            self.assertTrue(out_pdf.exists())
            self.assertGreater(res["bytes"], 500)

    def test_cgpa_optimizer(self) -> None:
        courses = campuskit.parse_courses_spec("OS:4,DBMS:4,Lab:1")
        res = campuskit.optimize_cgpa(7.5, 90.0, 7.8, courses)
        self.assertEqual(res["status"], "MATHEMATICALLY_IMPOSSIBLE")
        res2 = campuskit.optimize_cgpa(7.5, 90.0, 7.7, courses)
        self.assertEqual(res2["status"], "STRETCH")
        self.assertEqual(res2["leverage_ranking"][0]["credits"], 4.0)

    def test_viva_scan(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "package.json").write_text(json.dumps({"dependencies": {"express": "^4.0.0"}}), encoding="utf-8")
            (repo / "server.js").write_text(
                "app.post('/api/login', (req, res) => { const sql = 'SELECT * FROM users'; });\n// TODO: rate limit\n",
                encoding="utf-8",
            )
            res = campuskit.scan_repo_for_viva(repo)
            self.assertIn("express", res["dependencies"])
            self.assertIn("/api/login", res["routes_detected"])
            self.assertTrue(any(q["category"] == "API Endpoints" for q in res["viva_questions"]))

    def test_scam_checker(self) -> None:
        jd = "Congratulations! No interview direct selection. Pay Rs 499 registration fee to hr@gmail.com."
        res = campuskit.check_internship_text(jd)
        self.assertEqual(res["verdict"], "HIGH_RISK")
        self.assertGreaterEqual(res["risk_score"], 45)

    def test_web_handler_routes_and_blueprint_pdf(self) -> None:
        import io

        class DummySocket:
            def __init__(self, raw_req: bytes) -> None:
                self._in = io.BytesIO(raw_req)
                self._out = io.BytesIO()

            def makefile(self, mode: str, *_args, **_kwargs):
                return self._in if "r" in mode else self._out

            def sendall(self, data: bytes) -> None:
                self._out.write(data)

        def call_handler(method: str, path: str, body: bytes = b"") -> tuple[str, bytes]:
            req = (
                f"{method} {path} HTTP/1.1\r\nHost: localhost\r\n"
                f"Content-Length: {len(body)}\r\n\r\n"
            ).encode("ascii") + body
            sock = DummySocket(req)
            campuskit.CampusKitHandler(sock, ("127.0.0.1", 0), None)
            raw = sock._out.getvalue()
            head, payload = raw.split(b"\r\n\r\n", 1)
            return head.decode("latin1"), payload

        head_home, html = call_handler("GET", "/")
        self.assertIn("200 OK", head_home)
        self.assertIn(b"Campus Problem Drop Window", html)

        head_prob, prob_raw = call_handler("GET", "/api/problems")
        self.assertIn("200 OK", head_prob)
        self.assertGreaterEqual(len(json.loads(prob_raw)["problems"]), 1)

        head_pdf, pdf_bytes = call_handler("GET", "/api/blueprint")
        self.assertIn("200 OK", head_pdf)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))

        head_direct_pdf, direct_pdf = call_handler("GET", "/CampusKit-Blueprint.pdf")
        self.assertIn("200 OK", head_direct_pdf)
        self.assertIn("Content-Type: application/pdf\r\n", head_direct_pdf)
        self.assertTrue(direct_pdf.startswith(b"%PDF-"))

        head_trav, _ = call_handler("GET", "/../data/problems.json")
        self.assertIn("404", head_trav)

        head_list, _ = call_handler("POST", "/api/problems", b'["not-an-object"]')
        self.assertIn("400", head_list)

        head_cgpa, cgpa_raw = call_handler(
            "POST",
            "/api/cgpa/optimize",
            json.dumps(
                {
                    "current_cgpa": 7.5,
                    "completed_credits": 90,
                    "target_cgpa": 7.7,
                    "courses": "OS:4,DBMS:4,Lab:1",
                }
            ).encode("utf-8"),
        )
        self.assertIn("200 OK", head_cgpa)
        self.assertEqual(json.loads(cgpa_raw)["status"], "STRETCH")

    def test_minimal_text_pdf_fallback_and_inspect_flags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "fallback.pdf"
            raw = campuskit._build_minimal_text_pdf("Test Lab", "Roll 99", "Line 1\nLine 2 (parens)")
            pdf_path.write_bytes(raw)
            info = campuskit.inspect_pdf(pdf_path)
            self.assertEqual(info["version"], "1.4")
            self.assertEqual(info["estimated_pages"], 1)
            self.assertFalse(info["encrypted"])

            enc_pdf = Path(tmp) / "encrypted.pdf"
            enc_pdf.write_bytes(b"%PDF-1.5\n1 0 obj << /Type /Catalog /Encrypt 2 0 R /ObjStm 3 0 R >> endobj\n%%EOF\n")
            enc_info = campuskit.inspect_pdf(enc_pdf)
            self.assertTrue(enc_info["encrypted"])
            self.assertTrue(enc_info["compressed_object_streams"])

    def test_web_dom_ids_and_scam_parity(self) -> None:
        html = (ROOT_DIR / "web" / "index.html").read_text(encoding="utf-8")
        js = (ROOT_DIR / "web" / "app.js").read_text(encoding="utf-8")
        for dom_id in (
            "problem-form",
            "prob-title",
            "prob-category",
            "prob-platform",
            "prob-urgency",
            "prob-author",
            "prob-desc",
            "prob-feedback",
            "prob-search",
            "prob-filters",
            "problem-list",
            "build-img-pdf-btn",
            "pdf-inspect-input",
            "print-lab-btn",
            "cgpa-run-btn",
            "viva-run-btn",
            "scam-run-btn",
            "modal-gh-link",
        ):
            self.assertIn(f'id="{dom_id}"', html, f"Missing DOM id in index.html: {dom_id}")
        self.assertIn("syncTabFromUrl", js)
        self.assertIn("bharat intern", js)
        for cat in ("Academics", "Other", "PDF & Docs", "Labs & Viva", "Placements & Scams", "Hostel & Network"):
            self.assertIn(f'data-cat="{cat}"', html)


if __name__ == "__main__":
    unittest.main()
