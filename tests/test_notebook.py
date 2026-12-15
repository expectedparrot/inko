"""Notebook geometry, incremental uploads, explicit requests and resumable image jobs."""
from contextlib import redirect_stdout
import csv
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pymupdf

from inko import cli, humanize, notebook
from inko.envelope import InkoError
from inko.project import Project


def pair(instruction="AI: Translate to French", context="Our seminar notes", y=0.1):
    return dict(instruction=instruction, context=context, instruction_box=[.1, y, .8, y+.08],
                context_box=[.1, y+.08, .8, y+.3], issue="")


def extraction(*blocks):
    return dict(notes="Our seminar notes", issues=[], blocks=list(blocks))


class NotebookTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.pr = Project(self.root / "create")

    def command(self, *args, code=0):
        output = StringIO()
        with redirect_stdout(output):
            actual = cli.main([*map(str, args), "--project", str(self.pr.root)])
        self.assertEqual(actual, code, output.getvalue())
        self.assertNotIn("token=", output.getvalue())
        return json.loads(output.getvalue()).get("data")

    def build(self, pages=2, style="lined", duplex=False):
        args = ["create", "--title", "Seminar notebook", "--owner", "Private notes", "--pages", str(pages),
                "--style", style]
        return self.command(*args, *(["--duplex"] if duplex else []))

    def final_pdf(self, name="input.pdf"):
        path = self.root / name
        notebook.print_pdf(self.pr.layout(), path, {"owner": "https://example.com/upload"})
        return path

    def test_print_styles_and_identifiers(self):
        from edsl import Survey
        from inko import reader
        import numpy as np
        for style in ("lined", "gridded", "blank"):
            self.pr = Project(self.root / style)
            result = self.build(3, style, duplex=True)
            self.assertFalse(result["print_ready"])
            self.assertEqual(len(Survey.load(str(self.pr.path("survey.ep"))).questions), 3)
            upload = Survey.load(str(self.pr.path("upload", "upload_survey.ep")))
            self.assertEqual([q.question_name for q in upload.questions], ["page_1"])
            with pymupdf.open(result["pdf"]) as pdf:
                self.assertEqual(len(pdf), 4)
                self.assertTrue(all("DRAFT" in p.get_text() for p in pdf))
                self.assertIn("AI: Critique this", pdf[0].get_text())
                self.assertIn("Input / context", pdf[0].get_text())
                self.assertNotIn("answer sheet", pdf[0].get_text())
            with pymupdf.open(self.final_pdf()) as pdf:
                self.assertTrue(all("DRAFT" not in p.get_text() for p in pdf))
                for i, page in enumerate(list(pdf)[:3], 1):
                    self.assertIn(f"Page {i} of 3", page.get_text())
                    self.assertIn("expectedparrot.com", page.get_text())
                    self.assertIn("Do not scan", page.get_text())
                    self.assertLess(page.get_links()[0]["from"].x1, self.pr.layout()["qr_mm"][0]*72/25.4-200)
                    pixels = page.get_pixmap(dpi=200, colorspace=pymupdf.csGRAY)
                    gray = np.frombuffer(pixels.samples, np.uint8).reshape(pixels.height, pixels.width)
                    aligned, why = reader.straighten(gray, self.pr.layout())
                    self.assertIsNone(why)
                    self.assertEqual(reader.read_qr(aligned, self.pr.layout()),
                                     f"BS1|{self.pr.layout()['survey_id']}|owner|{i}")

    def test_deploy_reusable_link_and_resume(self):
        self.build()

        def export(uuid, path):
            with path.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["student_id", "student_name", "url"])
                writer.writeheader()
                writer.writerow(dict(student_id="owner", student_name="Private notes",
                                     url=f"https://www.expectedparrot.com/respond/human-surveys/{uuid}?token=private"))
            return str(path)

        with patch.object(humanize, "deploy", return_value=("demo", {})) as deploy, \
                patch.object(humanize, "enable_resubmission", side_effect=InkoError("REMOTE_ERROR", "offline", exit_code=6)):
            self.command("deploy", code=6)
            self.assertEqual(deploy.call_count, 1)
        self.assertEqual(self.pr.meta["humanize"]["uuid"], "demo")
        self.assertFalse(self.pr.path("sheets", "notebook-submit.pdf").exists())
        with patch.object(humanize, "deploy") as deploy, \
                patch.object(humanize, "enable_resubmission") as repeat, \
                patch.object(humanize, "export_links", side_effect=export):
            result = self.command("deploy", "--uuid", "demo")
            deploy.assert_not_called()
            repeat.assert_called_once_with("demo")
        self.assertTrue(result["printable"]["print_ready"])
        self.assertTrue(self.command("status")["print_ready"])
        self.assertTrue(self.command("print")["print_ready"])
        self.command("create", code=5)
        self.command("read", code=2)

    def test_enable_resubmit_checks_server_response(self):
        with patch("edsl.coop.Coop.patch_human_survey_agent_list", return_value={"allow_resubmit": True}) as update:
            humanize.enable_resubmission("demo")
            update.assert_called_once_with("demo", allow_resubmit=True)
        with patch("edsl.coop.Coop.patch_human_survey_agent_list", return_value={"allow_resubmit": False}):
            with self.assertRaises(InkoError):
                humanize.enable_resubmission("demo")

    def test_standalone_cli_and_local_render(self):
        commands = {item["name"] for item in self.command("commands")["commands"]}
        self.assertEqual(commands, {"create", "deploy", "print", "fetch", "process", "respond", "render", "status", "guide", "commands"})
        guide = self.command("guide")["instructions"]
        self.assertIn("inko create", guide)
        self.assertNotIn("inko guide --written", guide)
        self.assertNotIn("notebook-process", guide)
        self.build(1)
        with patch("inko.writing.ask") as ask:
            rendered = self.command("render")
            ask.assert_not_called()
        for kind in ("html", "pdf", "markdown"):
            self.assertTrue(Path(rendered[kind]).is_file())

    def test_vision_processing_and_cache(self):
        self.build()
        scan = self.final_pdf()
        seen_images = []

        def model_call(model, task, payload, image):
            self.assertTrue(image.is_file())
            seen_images.append(image)
            if task == notebook.EXTRACT:
                return extraction(pair())
            self.assertIn("Translate to French", task)
            self.assertEqual(payload["context"], "Our seminar notes")
            return {"text": "Nos notes de séminaire."}

        with patch("inko.writing.ask", side_effect=model_call) as ask:
            result = self.command("process", scan, "--model", "vision")
            self.assertEqual(result["requests_completed"], 2)
            self.assertEqual(result["new_model_calls"], 4)
            self.assertEqual(result["rejected_inputs"], [])
            repeated = self.command("process", scan, "--model", "vision")
            self.assertEqual(repeated["new_model_calls"], 0)
            self.assertEqual(ask.call_count, 4)
        self.assertEqual(self.command("status")["pages_digitized"], [1, 2])
        markdown = Path(result["files"]["markdown"]).read_text()
        self.assertIn("Nos notes de séminaire.", markdown)
        self.assertIn("AI: Translate to French", markdown)
        with pymupdf.open(result["files"]["pdf"]) as pdf:
            text = "\n".join(page.get_text() for page in pdf)
            self.assertIn("Nos notes de séminaire.", text)
            self.assertTrue(all("expectedparrot.com" in p.get_text() for p in pdf))

    def test_margin_capture_extract_only_and_agent_response(self):
        import numpy as np
        from PIL import Image
        self.build(1)
        original = self.final_pdf()
        scan = self.root / "margin.pdf"
        with pymupdf.open(original) as pdf:
            width = pdf[0].rect.width
            pdf[0].draw_rect(pymupdf.Rect(width-34, 300, width-20, 320), color=(0, 0, 0), fill=(0, 0, 0))
            pdf.save(scan)

        def model_call(model, task, payload, image):
            self.assertEqual(task, notebook.EXTRACT)
            pixels = np.asarray(Image.open(image))
            self.assertTrue((pixels[:, -120:] < 50).any(), "Margin handwriting was clipped")
            return extraction(pair("AI: Make a map", context=""))

        with patch("inko.writing.ask", side_effect=model_call) as ask:
            result = self.command("process", scan, "--model", "vision", "--extract-only")
            self.assertEqual(ask.call_count, 1)
        self.assertEqual(result["requests_completed"], 0)
        self.assertFalse(result["requests"][0]["completed"])
        response = self.root / "response.md"
        response.write_text("A sourced map response.")
        illustration = self.root / "map.png"
        Image.new("RGB", (40, 30), "blue").save(illustration)
        result = self.command("respond", "--page", "1", "--request", "1",
                              "--text-file", response, "--image", illustration, "--note", "Sources checked")
        markdown = Path(result["files"]["markdown"]).read_text()
        self.assertIn("Illustration for the AI response", markdown)
        self.assertIn("### Your notes\n\n> Our seminar notes", markdown)
        self.assertIn("### AI response\n\nA sourced map response.", markdown)
        html = Path(result["files"]["html"]).read_text()
        self.assertIn('<section class="answer">', html)
        self.assertIn('<details class="scan">', html)
        self.assertIn('src="data:image/png;base64,', html)
        self.assertNotIn("Sources checked", html)
        from inko.notebook_html import inline
        escaped = inline('<script>alert(1)</script> [bad](javascript:alert(1)) [good](https://example.com/?a=1&b=2)')
        self.assertNotIn('<script>', escaped)
        self.assertNotIn('href="javascript:', escaped)
        self.assertIn('href="https://example.com/?a=1&amp;b=2"', escaped)
        with pymupdf.open(result["files"]["pdf"]) as pdf:
            rendered = "\n".join(p.get_text() for p in pdf)
            self.assertIn("You asked", rendered)
            self.assertIn("AI response", rendered)
            self.assertIn("Original scan", rendered)
            self.assertNotIn("Sources checked", rendered)
            self.assertNotIn("Transcription model:", rendered)
        with patch("inko.writing.ask") as ask:
            result = self.command("process", scan, "--model", "vision")
            ask.assert_not_called()
        self.assertEqual(result["requests_completed"], 1)
        record = self.pr.load(self.pr.load("notebook", "index.json")["1"])
        self.assertEqual(record["response_sources"]["1"]["note"], "Sources checked")

    def test_unclear_unmarked_and_overlapping_requests_are_not_executed(self):
        self.build(1)
        blocks = [pair("Translate to French"), pair("AI: [illegible]", y=.5)]
        with patch("inko.writing.ask", return_value=extraction(*blocks)) as ask:
            result = self.command("process", self.final_pdf(), "--model", "vision")
            self.assertEqual(ask.call_count, 1)
            self.assertEqual(result["requests_completed"], 0)
            self.assertEqual(result["needs_review"], 2)
        checked = notebook.validate(extraction(pair(), pair()))
        self.assertTrue(all(b["issue"] for b in checked["blocks"]))
        bad_pair = pair()
        bad_pair["context_box"] = [.1, .01, .8, .05]
        self.assertTrue(notebook.validate(extraction(bad_pair))["blocks"][0]["issue"])

    def test_foreign_notebook_rejected_before_model(self):
        self.build(1)
        altered = dict(self.pr.layout(), survey_id="other")
        scan = self.root / "other.pdf"
        notebook.print_pdf(altered, scan, {"owner": "https://example.com/upload"})
        with patch("inko.writing.ask") as ask:
            result = self.command("process", scan, "--model", "vision")
            ask.assert_not_called()
        self.assertEqual(len(result["rejected_inputs"]), 1)
        self.assertEqual(result["pages_digitized"], [])

    def test_resumes_partial_requests_and_preserves_revisions(self):
        self.build(1)
        scan = self.final_pdf()
        blocks = extraction(pair(), pair("AI: Critique this", y=.5))
        with patch("inko.writing.ask", side_effect=[blocks, {"text": "Bonjour"}, InkoError("MODEL_ERROR", "offline", exit_code=6)]):
            self.command("process", scan, "--model", "vision", code=6)
        with patch("inko.writing.ask", return_value={"text": "A useful idea."}) as ask:
            result = self.command("process", scan, "--model", "vision")
            self.assertEqual(ask.call_count, 1)
        self.assertEqual(result["requests_completed"], 2)
        old = dict(self.pr.load("notebook", "index.json"))
        changed = self.root / "changed.pdf"
        with pymupdf.open(scan) as pdf:
            pdf[0].insert_text((100, 350), "New notes", fontsize=12)
            pdf.save(changed)
        with patch("inko.writing.ask", return_value=extraction()) as ask:
            result = self.command("process", changed, "--model", "vision")
            self.assertEqual(ask.call_count, 1)
        self.assertEqual(result["requests_completed"], 0)
        self.assertNotEqual(self.pr.load("notebook", "index.json"), old)
        self.assertTrue(self.pr.path(old["1"]).is_file())
        self.assertNotIn("Bonjour", Path(result["files"]["markdown"]).read_text())

    def test_fetch_preserves_earlier_batches(self):
        from edsl import FileStore
        self.build(1)
        self.pr.update_meta(humanize={"uuid": "demo", "form_id": self.pr.layout()["survey_id"]})
        first = self.final_pdf()
        second = self.root / "second.pdf"
        with pymupdf.open(first) as pdf:
            pdf[0].insert_text((100, 350), "More notes", fontsize=12)
            pdf.save(second)
        for source, count in [(first, 1), (second, 2), (second, 2)]:
            rows = [{"agent": {"traits": {"student_id": "owner"}}, "answer": {"page_1": FileStore(path=str(source))}}]
            with patch.object(humanize, "fetch", return_value=rows):
                result = self.command("fetch")
            self.assertEqual(result["saved_uploads"], count)
            self.assertEqual(len(list(self.pr.path("uploads").glob("*.pdf"))), count)


if __name__ == "__main__":
    unittest.main()
