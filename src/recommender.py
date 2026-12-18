"""Select songs from the local mood catalog after emotion classification."""
import csv
import random
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILENAME = "data_moods_spotify.csv"
MOODS = {
    "love": ("Romantic",),
    "joy": ("Happy", "Energetic"),
    "sadness": ("Sad", "Calm"),
    "anger": ("Energetic", "Calm"),
    "fear": ("Calm",),
    "surprise": ("Energetic", "Happy"),
    "disgust": ("Calm", "Energetic"),
    "neutral": ("Calm", "Happy"),
}


def load_catalog():
    path = ROOT / "data" / FILENAME
    if not path.is_file():
        path = ROOT.parent / FILENAME
    songs = defaultdict(list)
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            track_id = (row.get("id") or "").strip()
            url = (row.get("Link Spotify") or "").strip()
            title = (row.get("name") or "").strip()
            artist = (row.get("artist") or "").strip()
            mood = (row.get("mood") or "").strip()
            if not title or not artist or not mood or track_id in seen:
                continue
            if not re.fullmatch(r"[a-zA-Z0-9]{22}", track_id):
                continue
            if url != f"https://open.spotify.com/track/{track_id}":
                continue
            seen.add(track_id)
            songs[mood].append(dict(title=title, artist=artist, mood=mood, url=url))
    with (ROOT / "config" / "romance.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if re.fullmatch(r"[a-zA-Z0-9]{22}", row["id"]):
                url = "https://open.spotify.com/track/" + row["id"]
                songs[row["mood"]].append(dict(title=row["title"], artist=row["artist"],
                                                mood=row["mood"], url=url))
    return songs


def recommend(emotions, limit=5):
    songs = load_catalog()
    for group in songs.values():
        random.shuffle(group)

    # Give each detected emotion a turn before its secondary mood.
    labels = list(dict.fromkeys(e for e in emotions if e in MOODS)) or ["neutral"]
    turns = [(label, MOODS[label][i]) for i in range(2)
             for label in labels if i < len(MOODS[label])]
    results = []
    artists = set()
    while len(results) < limit:
        previous = len(results)
        for label, mood in turns:
            while songs[mood]:
                song = songs[mood].pop()
                artist = song["artist"].casefold()
                if artist not in artists:
                    artists.add(artist)
                    results.append({**song, "matched_emotion": label})
                    break
            if len(results) >= limit:
                break
        if len(results) == previous:
            break
    return results
