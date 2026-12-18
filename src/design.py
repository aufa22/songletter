"""Display the Songletter stationery and recommendation cards."""
import base64
from html import escape
from pathlib import Path

import streamlit as st

from src.copytext import COPY

ASSETS = Path(__file__).resolve().parents[1] / "assets"


@st.cache_data
def stylesheet(css):
    for path in ASSETS.iterdir():
        if path.suffix in (".woff2", ".webp"):
            mime = "font/woff2" if path.suffix == ".woff2" else "image/webp"
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            css = css.replace(f"url({path.name})", f"url(data:{mime};base64,{encoded})")
    return f"<style>{css}</style>"


def compose():
    st.html(stylesheet((ASSETS / "style.css").read_text(encoding="utf8")))
    with st.container(key="desk", gap=None):
        st.html('<div class="brand">Songletter</div>')
        ui = COPY[st.session_state.get("language", "Indonesia")]
        language = st.selectbox(ui["language"], list(COPY),
                                label_visibility="collapsed", key="language")
        ui = COPY[language]
        question = ui["question"]
        first_line, second_line = question.rsplit(" ", 1)
        st.html(f'<h1 class="question">{first_line}<br>{second_line}</h1>')
        text = st.text_area(question, max_chars=800, height=90,
                            label_visibility="collapsed", key="letter",
                            placeholder=ui["placeholder"])
        submit = st.button(ui["send"], icon=":material/send:", icon_position="right",
                           type="primary", key="send", width="stretch")
        levels = ["auto"] + [n / 100 for n in range(10, 91, 5)]

        def format_level(value):
            if value == "auto":
                return ui["auto"]
            number = f"{value:.2f}"
            if language == "Indonesia":
                number = number.replace(".", ",")
            return f"{ui['threshold']}   {number}"

        selected = st.session_state.get("selected_level", "auto")
        threshold = st.selectbox(ui["threshold"], levels, index=levels.index(selected),
                                 key=f"threshold_{language}",
                                 format_func=format_level,
                                 label_visibility="collapsed")
        st.session_state.selected_level = threshold
    return language, text, threshold, submit


def score_row(label, score, ui):
    return (f'<div class="score {escape(label)}"><span>{escape(ui["emotions"].get(label, label.title()))}</span>'
            f'<div><i style="width:{score:.2%}"></i></div><span>{score:.0%}</span></div>')


def result_card(name, ranked, labels, songs, warning, ui):
    if not ranked:
        return f'<section class="note"><h2>{name}</h2>{ui["missing"]}</section>'
    values = dict(ranked)
    tags = []
    for label in labels:
        title = escape(ui["emotions"].get(label, label.title()))
        if label in values:
            title += f" {values[label]:.0%}"
        tags.append(f'<span class="{escape(label)}">{title}</span>')
    tags = "".join(tags)
    scores = "".join(score_row(*pair, ui) for pair in ranked if pair[0] in labels)
    rest = "".join(score_row(*pair, ui) for pair in ranked if pair[0] not in labels)
    if rest:
        summary = ui["more"]
        rest = f"<details><summary>{summary}</summary>{rest}</details>"
    tracks = []
    for i, song in enumerate(songs):
        title = escape(song["title"])
        artist = escape(song["artist"])
        photo = i + (5 if name == "GRU" else 0)
        artwork = f"url('{escape(song['cover'])}'), " if song.get("cover") else ""
        link = ui["link"].format(title=title, artist=artist)
        mood = escape(ui["moods"].get(song["mood"], song["mood"]))
        tracks.append(f"""
            <a class="track" href="{escape(song['url'])}" target="_blank" rel="noopener noreferrer"
               aria-label="{link}" title="{ui['open']} · {mood}">
              <span class="photo" style="background-image:{artwork}var(--photos);background-position:{'center, ' if artwork else ''}{photo / 9:.5%} center"></span>
              <span class="artist"><b>{title}</b>{artist}</span><span class="arrow">↗</span>
            </a>""")
    return f"""<section class="note"><h2>{name}</h2><div class="tags">{tags}</div>
        {scores}{rest}
        <img class="spotify-logo" alt="Spotify" src="https://developer-assets.spotifycdn.com/images/guidelines/design/full-logo-framed.svg">
        {ui.get(warning, "")}{''.join(tracks)}</section>"""
