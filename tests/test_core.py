import csv
import tempfile
import unittest
from pathlib import Path

from agentic_workbench.core import (
    analyse_csv,
    build_prompt,
    check_for_change,
    execute_copies,
    notes_to_minutes,
    plan_folder_organisation,
    plan_photo_copies,
    summarise_text,
)


class WorkbenchTests(unittest.TestCase):
    def test_prompt_requires_and_combines_five_parts(self):
        prompt = build_prompt("Do task", "Use file", "As bullets", "Do not delete", "Show result")
        self.assertEqual(prompt, "Do task. Use file. As bullets. Do not delete. Show result.")
        with self.assertRaises(ValueError):
            build_prompt("Do task", "", "As bullets", "Safe", "Show result")

    def test_csv_analysis(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sales.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["month", "amount"])
                writer.writeheader()
                writer.writerows([{"month": "Jan", "amount": "10"}, {"month": "Feb", "amount": "30"}])
            result = analyse_csv(path, "amount")
            self.assertEqual(result["total"], 40)
            self.assertEqual(result["average"], 20)
            self.assertEqual(result["top_three"][0]["month"], "Feb")

    def test_folder_plan_does_not_move_files(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder / "photo.JPG"
            source.write_bytes(b"image")
            plan = plan_folder_organisation(folder)
            self.assertTrue(source.exists())
            self.assertEqual(plan[0].destination, folder / "Images" / "photo.JPG")

    def test_photo_workflow_copies_and_keeps_original(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "photos"
            destination = root / "copy"
            source.mkdir()
            original = source / "x.jpg"
            original.write_bytes(b"photo")
            plan = plan_photo_copies(source, destination, "Trip")
            self.assertEqual(execute_copies(plan), 1)
            self.assertTrue(original.exists())
            self.assertEqual((destination / "Trip-001.jpg").read_bytes(), b"photo")

    def test_minutes_sections(self):
        result = notes_to_minutes("Decision: use Python\nAction: Josh - add tests\nFollow-up: Friday")
        self.assertIn("- use Python", result)
        self.assertIn("- Josh - add tests", result)
        self.assertIn("- Friday", result)

    def test_summary_preserves_document_order(self):
        text = "Python makes useful tools for everyday work. Tests improve Python tools before release. Safety protects important user files from mistakes. Tests prove that software tools work as expected."
        result = summarise_text(text, 2)
        indices = [text.index(sentence) for sentence in result]
        self.assertEqual(indices, sorted(indices))

    def test_summary_ignores_repeated_publication_furniture(self):
        text = "Femi's Agentic AI  ·  Put AI to Work\n© 2026 Author\nAgents can safely organise files after showing a plan."
        self.assertEqual(summarise_text(text, 1), ["Agents can safely organise files after showing a plan."])

    def test_watcher_detects_a_change_after_first_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.txt"
            state = root / "state.json"
            target.write_text("one", encoding="utf-8")
            first = check_for_change(str(target), state)
            self.assertTrue(first["first_check"])
            target.write_text("two", encoding="utf-8")
            second = check_for_change(str(target), state)
            self.assertTrue(second["changed"])


if __name__ == "__main__":
    unittest.main()
