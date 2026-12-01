"""Tests for the Excuse Selection Engine (main.py).

Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import contextlib
import io
import os
import sys
import tempfile
import unittest
from functools import cmp_to_key

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, REPO_ROOT)
import main as engine


def run_engine(output_path):
    """Run main.py once in-process, writing to the given path.

    Returns the entry file's bytes. The run's printed table is
    captured and discarded; only the written file is checked here.
    """
    old_value = os.environ.get("OUTPUT_PATH")
    os.environ["OUTPUT_PATH"] = output_path
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            engine.main()
    finally:
        if old_value is None:
            os.environ.pop("OUTPUT_PATH", None)
        else:
            os.environ["OUTPUT_PATH"] = old_value
    with open(output_path, "rb") as fh:
        return fh.read()


class TestGate(unittest.TestCase):
    def test_output_is_single_valid_line(self):
        """The gate: UTF-8, 1-200 chars, not only whitespace, one line."""
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "entry.txt")
            raw = run_engine(path)
            text = raw.decode("utf-8")  # raises if not valid UTF-8
            lines = text.split("\n")
            self.assertEqual(lines[-1], "", "file must end with one newline")
            self.assertEqual(len(lines), 2, "exactly one line plus newline")
            body = lines[0]
            self.assertTrue(1 <= len(body) <= 200, "1-200 characters")
            self.assertTrue(body.strip(), "not only whitespace")
            self.assertEqual(body, body.strip(), "no leading/trailing space")

    def test_output_matches_engine_winner(self):
        """What lands on disk must be exactly the engine's pick."""
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "entry.txt")
            raw = run_engine(path)
            winner = engine.pick_best(list(engine.LEXICON))["line"]
            self.assertEqual(raw.decode("utf-8"), winner + "\n")

    def test_validate_rejects_bad_lines(self):
        for bad in ("", "   ", "  padded", "padded  ", "two\nlines",
                    "x" * 201):
            with self.assertRaises(ValueError, msg=repr(bad)):
                engine.validate(bad)
        self.assertEqual(engine.validate("x"), 1)
        self.assertEqual(engine.validate("x" * 200), 200)


class TestComparison(unittest.TestCase):
    def test_first_differing_criterion_decides(self):
        """A higher score on criterion 2 beats a higher total."""
        a = {"line": "a", "scores": {"on_subject": 5, "surprise": 5,
                                     "plausible": 3, "specific": 3,
                                     "brevity": 3}}
        b = {"line": "b", "scores": {"on_subject": 5, "surprise": 4,
                                     "plausible": 5, "specific": 5,
                                     "brevity": 5}}
        self.assertLess(engine.compare(a, b), 0, "a wins on surprise first")

    def test_total_breaks_full_tie(self):
        a = {"line": "a", "scores": {"on_subject": 5, "surprise": 5,
                                     "plausible": 5, "specific": 5,
                                     "brevity": 4}}
        b = {"line": "b", "scores": {"on_subject": 5, "surprise": 5,
                                     "plausible": 5, "specific": 5,
                                     "brevity": 5}}
        self.assertGreater(engine.compare(a, b), 0, "b wins on total")

    def test_shorter_line_breaks_equal_total(self):
        a = {"line": "aa", "scores": {"on_subject": 5, "surprise": 5,
                                      "plausible": 5, "specific": 5,
                                      "brevity": 5}}
        b = {"line": "b", "scores": {"on_subject": 5, "surprise": 5,
                                     "plausible": 5, "specific": 5,
                                     "brevity": 5}}
        self.assertGreater(engine.compare(a, b), 0, "shorter line wins")

    def test_winner_is_unique(self):
        ranked = sorted(engine.LEXICON, key=cmp_to_key(engine.compare))
        winner, runner_up = ranked[0], ranked[1]
        self.assertNotEqual(winner["line"], runner_up["line"])
        self.assertLess(engine.compare(winner, runner_up), 0)


class TestLexicon(unittest.TestCase):
    def test_every_candidate_is_valid(self):
        """Every line in the pool must pass the gate on its own."""
        for cand in engine.LEXICON:
            with self.subTest(line=cand["line"]):
                self.assertEqual(engine.validate(cand["line"]),
                                 len(cand["line"]))

    def test_scores_cover_all_criteria(self):
        for cand in engine.LEXICON:
            with self.subTest(line=cand["line"]):
                self.assertEqual(set(cand["scores"]), set(engine.CRITERIA))
                self.assertEqual(set(cand["notes"]), set(engine.CRITERIA))
                for value in cand["scores"].values():
                    self.assertIn(value, range(0, 6))

    def test_no_duplicate_lines(self):
        lines = [cand["line"] for cand in engine.LEXICON]
        self.assertEqual(len(lines), len(set(lines)))

    def test_no_candidate_exceeds_aim(self):
        """The brief aims for under ~140 chars; every line is well inside."""
        for cand in engine.LEXICON:
            with self.subTest(line=cand["line"]):
                self.assertLessEqual(len(cand["line"]), 140)

    def test_winner_scores_perfect(self):
        winner = engine.pick_best(list(engine.LEXICON))
        self.assertEqual(winner["scores"],
                         {"on_subject": 5, "surprise": 5, "plausible": 5,
                          "specific": 5, "brevity": 5})

    def test_cliche_controls_lose(self):
        """The oldest gym cliches must rank at the bottom."""
        ranked = sorted(engine.LEXICON, key=cmp_to_key(engine.compare))
        bottom = [cand["line"] for cand in ranked[-5:]]
        self.assertIn("I'll start on Monday, I promise.", bottom)
        self.assertIn("I'm too tired today, I'll go tomorrow.", bottom)
        self.assertIn("My dog ate my gym bag.", bottom)


class TestDeterminism(unittest.TestCase):
    def test_two_runs_are_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = run_engine(os.path.join(tmp, "a.txt"))
            second = run_engine(os.path.join(tmp, "b.txt"))
            self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
