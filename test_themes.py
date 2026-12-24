import unittest
from pathlib import Path

from src.themes import DEFAULT, PALETTES, dominant_mood, theme_rules
from src.recommender import MOODS


def result(ranked, labels):
    return ("model", list(ranked.items()), labels, [], "")


class ThemeTest(unittest.TestCase):
    def test_every_mood(self):
        self.assertEqual(set(PALETTES) | {DEFAULT}, set(MOODS))
        for label in MOODS:
            choice = dominant_mood([result({label: .8}, [label])])
            self.assertEqual(choice, label)
            if choice != DEFAULT:
                for suffix in [label, "cat-" + label]:
                    self.assertIn(suffix + ".webp", theme_rules(label))
                    self.assertTrue(Path("assets", suffix + ".webp").is_file())

    def test_disagreement(self):
        a = result({"love": .99, "fear": .8}, ["love"])
        b = result({"love": .1, "fear": .82}, ["fear"])
        self.assertEqual(dominant_mood([a, b]), "fear")
        self.assertEqual(dominant_mood([b, a]), "fear")

    def test_hidden_and_missing(self):
        self.assertEqual(dominant_mood([]), "sadness")
        self.assertEqual(dominant_mood([result({}, []),
            result({"neutral": .75, "joy": .69}, ["joy"])]), "joy")

    def test_tie(self):
        self.assertEqual(dominant_mood([result({"love": .6, "sadness": .6},
                                               ["love", "sadness"])]), "sadness")
