"""Select songs from the local mood catalog after emotion classification."""
import csv
import os
import random
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOGS = ("playlists.csv", "catalog.csv", "romance.csv")
MOODS = {
    "love": ("Romantic",),
    "joy": ("Happy", "Energetic"),
    "sadness": ("Sad", "Calm"),
    "anger": ("Energetic", "Calm"),
    "fear": ("Calm",),
    "neutral": ("Calm", "Happy"),
}


def extra_catalog():
    configured = os.getenv("SONGLETTER_CATALOG")
    if configured:
        return Path(configured)
    path = ROOT / "data" / "data_moods_spotify.csv"
    return path if path.is_file() else None


def load_catalog():
    """Use curated tracks first, then merge an optional external CSV by Spotify ID."""
    songs = defaultdict(list)
    seen = set()
    playlist_keys = set()
    allowed = {m for moods in MOODS.values() for m in moods}

    def add_file(path, playlist=False):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream, strict=True))
        for row in rows:
            track_id = (row.get("id") or "").strip()
            title = (row.get("title") or row.get("name") or "").strip()
            artist = (row.get("artist") or "").strip()
            moods = list(dict.fromkeys(m.strip() for m in (row.get("mood") or "").split(";")))
            key = (artist.casefold(), title.casefold())
            if not playlist and key in playlist_keys:
                continue
            if not title or not artist or not allowed.issuperset(moods) or track_id in seen:
                continue
            if not re.fullmatch(r"[a-zA-Z0-9]{22}", track_id):
                continue
            seen.add(track_id)
            if playlist:
                playlist_keys.add(key)
            for mood in moods:
                songs[mood].append(dict(title=title, artist=artist, mood=mood, playlist=playlist,
                                    url="https://open.spotify.com/track/" + track_id))

    for filename in CATALOGS:
        add_file(ROOT / "config" / filename, playlist=filename == "playlists.csv")
    extra = extra_catalog()
    if extra:
        try:
            add_file(extra)
        except (OSError, UnicodeError, csv.Error):
            import logging
            logging.getLogger(__name__).warning("External catalog unavailable, using bundled songs.")
    return songs


def recommend(emotions, limit=5, exclude=()):
    """Prefer personal tracks for four of five slots while rotating emotions."""
    if limit <= 0:
        return []
    labels = list(dict.fromkeys(e for e in emotions if e in MOODS)) or ["neutral"]
    excluded = set(exclude)
    artists = set()
    pools = defaultdict(list)
    for mood, group in load_catalog().items():
        for song in group:
            if song["url"] not in excluded:
                pools[mood, song["playlist"]].append(song)
    for pool in pools.values():
        random.shuffle(pool)

    results = []
    counts = defaultdict(int)
    quota = round(0.8 * limit)
    for slot in range(limit):
        start = slot % len(labels)
        order = labels[start:] + labels[:start]
        prefer_playlist = slot < quota
        # Keep an energetic option for joy/anger when the playlist has none.
        if not prefer_playlist and slot >= len(labels):
            order.sort(key=lambda label: "Energetic" not in MOODS[label])

        for label in order:
            moods = MOODS[label]
            if not prefer_playlist and "Energetic" in moods:
                moods = ("Energetic",) + tuple(m for m in moods if m != "Energetic")
            elif counts[label] % 2:
                moods = moods[::-1]
            picked = None
            for personal in (prefer_playlist, not prefer_playlist):
                for mood in moods:
                    pool = pools[mood, personal]
                    while pool:
                        song = pool.pop()
                        if song["artist"].casefold() not in artists and song["url"] not in excluded:
                            picked = song
                            break
                    if picked:
                        break
                if picked:
                    break
            if picked:
                artists.add(picked["artist"].casefold())
                excluded.add(picked["url"])
                counts[label] += 1
                results.append({**picked, "matched_emotion": label})
                break
        else:
            break
    return results
