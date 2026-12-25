"""Display the Songletter animated desk and recommendation cards."""
import base64
from html import escape
from pathlib import Path

import streamlit as st

from src.copytext import COPY
from src.themes import SCENES, scenery, theme_rules

ASSETS = Path(__file__).resolve().parents[1] / "assets"


@st.cache_data
def stylesheet(css):
    types = {".png": "image/png", ".webp": "image/webp", ".svg": "image/svg+xml", ".ttf": "font/ttf"}
    for path in ASSETS.iterdir():
        if path.suffix in types and f"url({path.name})" in css:
            mime = types[path.suffix]
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            css = css.replace(f"url({path.name})", f"url(data:{mime};base64,{encoded})")
    return f"<style>{css}</style>"


def open_letter():
    st.session_state.reopening = "results" in st.session_state
    st.session_state.writing = True
    st.session_state.pop("results", None)
    st.session_state.letter = ""


def welcome(language, ui):
    idn = language == "Indonesia"
    cat = "Bangunkan kucing" if idn else "Wake the cat"
    radio = "Pilih lagu" if idn else "Pick music"
    change = "Ganti lagu" if idn else "Change song"
    css = (ASSETS / "landing.css").read_text(encoding="utf8")
    st.html(stylesheet(css))
    st.html(f"""
        <div class="landing" data-lang="{language}">
          <div class="lakeside" role="img" aria-label="Songletter"></div>
          <span class="sunbeam"></span><span class="ripples"></span>
          <span class="sleep-letters" aria-hidden="true"></span>
          <div class="kitten-head" aria-hidden="true">
            <i class="kitten-eye left"></i><i class="kitten-eye right"></i><i class="mew-mouth"></i>
          </div>
          <button type="button" class="pet-kitten" aria-label="{cat}" title="{cat}"></button>
          <button type="button" class="tune-radio" title="{radio}">
             <span class="speech">{radio}</span><i></i>
          </button>
          <button type="button" class="change-track" hidden>{change}</button>
          <span class="radio-status" role="status"></span>
        </div>""")
    st.button(ui["start"], key="start", on_click=open_letter, width="stretch")
    script = (ASSETS / "landing.js").read_text(encoding="utf8")
    sound = base64.b64encode((ASSETS / "meow.wav").read_bytes()).decode("ascii")
    st.html("<script>" + script.replace("__MEOW__", sound) + "</script>",
            unsafe_allow_javascript=True)


def compose():
    css = "\n".join((ASSETS / file).read_text(encoding="utf8") for file in ("style.css", "moods.css", "morning.css", "studio.css", "pocket.css"))
    css += "".join(theme_rules(name) for name in SCENES)
    st.html(stylesheet(css))
    with st.container(key="desk", gap=None):
        language = st.session_state.language
        ui = COPY[language]
        if not st.session_state.get("writing"):
            welcome(language, ui)
            return language, "", "auto", False, None
        st.html(scenery())
        st.html('<div class="title-art"><div class="postmark"></div>'
                '<div role="img" aria-label="Songletter" class="wordmark"></div>'
                '<div class="motto">Every feeling deserves a song.</div></div>')
        with st.container(key="stationery", gap=None):
            question = ui["question"]
            st.html(f'<h1 class="question">{question}</h1>')
            text = st.text_area(question, max_chars=800, height=120,
                                label_visibility="collapsed", key="letter", persist_state="session",
                                placeholder=ui["placeholder"])
            submit = st.button(ui["send"],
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
            st.html('<div class="pocket" aria-hidden="true"><i class="flap"></i>'
                    '<i class="seal"></i><span class="waiting"><i></i><i></i><i></i></span></div>')
        st.button(ui["again"],
                  key="start", on_click=open_letter, width="stretch")
        caption = "Lihat rekomendasi" if language == "Indonesia" else "See recommendations"
        st.html(f'<a class="jump" href="#songs">{caption} <span aria-hidden="true">&#8595;</span></a>')
        phase = "reopen" if st.session_state.reopening else "intro"
        st.html(f'<span class="opened {phase}" hidden></span>')
        preview = st.empty()
        # Trusted, static click listener only. Never interpolate letter text into JS.
        motion = (ASSETS / "pocket.js").read_text(encoding="utf8")
        st.html(f"<script>{motion}</script>", unsafe_allow_javascript=True)
    return language, text, threshold, submit, preview


def mood_preview(results, ui):
    rows = []
    for name, ranked, labels, *_ in results:
        summary = " · ".join(f"{ui['emotions'].get(key, key.title())} {score:.0%}"
                             for key, score in ranked if key in labels)
        rows.append(f'<div><b>{name}</b> {summary or ui["missing"]}</div>')
    return '<div class="preview" aria-live="polite">' + "".join(rows) + '</div>'


def score_row(label, score, ui):
    return (f'<div class="score {escape(label)}"><span>{escape(ui["emotions"].get(label, label.title()))}</span>'
            f'<div><i style="width:{score:.2%}"></i></div><span>{score:.0%}</span></div>')


def result_card(name, ranked, labels, songs, warning, ui):
    if not ranked:
        return f'<section class="note"><h2>{name}</h2>{ui["missing"]}</section>'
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
              <span class="photo" data-cover="{photo}" style="background-image:{artwork}var(--photos);background-position:{'center, ' if artwork else ''}{photo / 9:.5%} center"></span>
              <span class="artist"><b>{title}</b>{artist}</span><span class="listen" aria-hidden="true"></span>
            </a>""")
    return f"""<section class="note"><h2>{name}</h2>
        {scores}{rest}
        <img class="spotify-logo" alt="Spotify" src="https://developer-assets.spotifycdn.com/images/guidelines/design/full-logo-framed.svg">
        {ui.get(warning, "")}{''.join(tracks)}</section>"""
