import json
import unittest
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "public" / "data"


class ProblemCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.problems = json.loads((DATA / "problems.json").read_text(encoding="utf-8"))
        cls.bands = json.loads((DATA / "bands.json").read_text(encoding="utf-8"))

    def test_catalog_contains_all_problem_ids_in_order(self):
        self.assertEqual(len(self.problems), 20_000)
        self.assertEqual([problem["id"] for problem in self.problems], list(range(1, 20_001)))

    def test_each_problem_has_the_fields_needed_by_the_app(self):
        required = {"id", "band", "title", "system", "category", "description", "page"}
        for problem in self.problems:
            with self.subTest(problem_id=problem["id"]):
                self.assertTrue(required.issubset(problem))
                for field in required - {"id", "band", "page"}:
                    self.assertIsInstance(problem[field], str)
                    self.assertTrue(problem[field].strip())
                self.assertGreaterEqual(problem["page"], 4)
                self.assertIn("Write automated tests", problem["description"])

    def test_all_bands_cover_exactly_one_thousand_problems(self):
        self.assertEqual(len(self.bands), 20)
        self.assertEqual([band["id"] for band in self.bands], list(range(1, 21)))
        counts = Counter(problem["band"] for problem in self.problems)
        for band in self.bands:
            with self.subTest(band=band["id"]):
                self.assertEqual(counts[band["id"]], 1_000)
                self.assertEqual(band["firstId"], (band["id"] - 1) * 1_000 + 1)
                self.assertEqual(band["lastId"], band["id"] * 1_000)
                self.assertTrue(band["name"])
                self.assertTrue(band["description"])

    def test_categories_are_real_labels_not_wrapped_band_copy(self):
        categories = {problem["category"] for problem in self.problems}
        self.assertGreaterEqual(len(categories), 20)
        self.assertTrue(all(not category.endswith(".") for category in categories))
        self.assertTrue(all(problem["band"] == (problem["id"] - 1) // 1_000 + 1 for problem in self.problems))

    def test_source_examples_and_page_boundaries_were_preserved(self):
        first = self.problems[0]
        last = self.problems[-1]
        self.assertEqual((first["title"], first["page"]), ("Diversity constraint", 4))
        self.assertEqual((last["title"], last["page"]), ("Backup and restore", 1402))
        # This record is immediately before a new PDF band begins on the next page.
        self.assertEqual(self.problems[999]["category"], "Networking and communication protocols")
        self.assertNotIn("Band 02", self.problems[999]["description"])


if __name__ == "__main__":
    unittest.main()
