"""Offline checks for the deployable song catalog."""
import csv
import itertools
import unittest
from unittest.mock import patch

from src.recommender import ROOT, CATALOGS, MOODS, load_catalog, recommend


class CatalogTest(unittest.TestCase):
    @patch("src.recommender.extra_catalog", return_value=None)
    def test_rows_and_ids(self, _):
        raw = 0
        for filename in CATALOGS:
            with (ROOT / "config" / filename).open(encoding="utf-8-sig", newline="") as f:
                raw += sum(1 for _ in csv.DictReader(f))
        groups = load_catalog()
        self.assertEqual(set(groups), {m for moods in MOODS.values() for m in moods})
        self.assertEqual(raw, len({s["url"] for g in groups.values() for s in g}))
        for group in groups.values():
            self.assertGreaterEqual(len({s["artist"].casefold() for s in group}), 5)

    def test_playlist_moods(self):
        groups = load_catalog()
        with (ROOT / "config/playlists.csv").open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                url = "https://open.spotify.com/track/" + row["id"]
                self.assertEqual(url, row["Link Spotify"])
                actual = {m for m, tracks in groups.items() if any(t["url"] == url for t in tracks)}
                self.assertEqual(actual, set(row["mood"].split(";")))

    def test_recommendations(self):
        for n in range(len(MOODS) + 1):
            for emotions in itertools.combinations(MOODS, n):
                songs = recommend(emotions)
                self.assertEqual(len(songs), 5)
                self.assertEqual(len({s["artist"].casefold() for s in songs}), 5)
                urls = {s["url"] for s in songs}
                other = recommend(emotions, exclude=urls)
                self.assertEqual(len(other), 5)
                for batch in (songs, other):
                    self.assertEqual([s["playlist"] for s in batch], [True]*4 + [False])
                    self.assertEqual(len({s["artist"].casefold() for s in batch}), 5)
                self.assertFalse(urls.intersection(s["url"] for s in other))
                for song in songs:
                    self.assertIn(song["matched_emotion"], emotions or ("neutral",))
                    self.assertIn(song["mood"], MOODS[song["matched_emotion"]])
                    self.assertRegex(song["url"], r"^https://open\.spotify\.com/track/[A-Za-z0-9]{22}$")

    def test_playlist_exhausted(self):
        excluded = {s["url"] for g in load_catalog().values() for s in g if s["playlist"]}
        tracks = recommend(["sadness"], exclude=excluded)
        self.assertEqual(len(tracks), 5)
        self.assertTrue(all(not s["playlist"] for s in tracks))
