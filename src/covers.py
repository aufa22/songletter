"""Resolve only the recommended tracks via Spotify oEmbed."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
from time import monotonic
from urllib.parse import quote, urlsplit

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


@st.cache_resource
def _artwork_pool():
    return ThreadPoolExecutor(max_workers=4, thread_name_prefix="spotify-art")


@st.fragment(parallel=True)
def show_artwork(items):
    """Reveal artwork as it arrives without rebuilding cards or delaying scores."""
    if not items:
        return
    slot = st.empty()
    jobs = {_artwork_pool().submit(_lookup, song["url"]): (index, song)
            for index, song in items if "cover" not in song}
    styles = []
    for future in as_completed(jobs):
        index, song = jobs[future]
        song["cover"] = url = future.result()
        if url:
            # Only approved Spotify image hosts reach this point.
            safe = quote(url, safe=":/?&=%_-.")
            styles.append(f'.photo[data-cover="{index}"]::after{{background-image:url("{safe}")}}')
            # Pure style tags go to Streamlit's global event container, which a
            # parallel fragment cannot write to. Keep this update local.
            slot.html("<span hidden></span><style>" + "".join(styles) + "</style>")
