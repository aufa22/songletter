"""Resolve only the recommended tracks via Spotify oEmbed."""
from concurrent.futures import ThreadPoolExecutor
import re
from time import monotonic
from urllib.parse import urlsplit

import requests
import streamlit as st

_retry_at = 0


@st.cache_data(ttl=900, max_entries=128, show_spinner=False)
def cover_url(track):
    global _retry_at
    if not re.fullmatch(r"https://open\.spotify\.com/track/[A-Za-z0-9]{22}", track):
        return ""
    response = requests.get("https://open.spotify.com/oembed", params={"url": track},
                            timeout=(2, 3))
    if response.status_code == 429:
        retry = response.headers.get("Retry-After", "")
        _retry_at = monotonic() + (int(retry) if retry.isdecimal() else 60)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict) or not isinstance(data.get("thumbnail_url"), str):
        return ""
    url = data["thumbnail_url"]
    parsed = urlsplit(url)
    host = parsed.hostname or ""
    if data.get("title") and parsed.scheme == "https" and (
        host == "i.scdn.co" or host.endswith(".spotifycdn.com")
    ):
        return url
    return ""


def _lookup(track):
    if monotonic() < _retry_at:
        return ""
    try:
        return cover_url(track)
    except (requests.RequestException, ValueError):
        return ""


def attach_covers(songs):
    tracks = list(dict.fromkeys(song["url"] for song in songs))
    with ThreadPoolExecutor(max_workers=4) as pool:
        urls = dict(zip(tracks, pool.map(_lookup, tracks)))
    for song in songs:
        song["cover"] = urls[song["url"]]
