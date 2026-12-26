"""Render only the result panel. Scores remain live, selectable text."""
from base64 import b64encode
from html import escape

import streamlit as st

from src.studio import ASSETS, stylesheet


@st.cache_data(show_spinner=False)
def post_style(css, version):
    image = b64encode((ASSETS / "kitty-post.png").read_bytes()).decode("ascii")
    return stylesheet(css.replace("url(kitty-post.png)", f"url(data:image/png;base64,{image})"))


def mood_preview(results, ui):
    rows = []
    for name, ranked, labels, *_ in results:
        scores = [f"<span>{escape(ui['emotions'].get(key, key.title()))} {score:.0%}</span>"
                  for key, score in ranked if key in labels]
        summary = "".join(scores) or escape(ui["missing"])
        rows.append(f'<div data-count="{len(scores)}"><b>{escape(name)}</b>'
                    f'<section>{summary}</section></div>')
    css = (ASSETS / "kitty-post.css").read_text(encoding="utf8")
    styles = post_style(css, (ASSETS / "kitty-post.png").stat().st_mtime_ns)
    return styles + '<div class="preview kitty-post" aria-live="polite">' + "".join(rows) + '</div>'
