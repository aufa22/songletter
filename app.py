"""Shared navigation for the listening room and evaluation report."""
import streamlit as st

from src.copytext import COPY
from src.studio import ASSETS, stylesheet

st.set_page_config(page_title="Songletter", page_icon="💌", layout="wide")
home = st.Page("app_pages/room.py", title="Songletter", default=True)
report = st.Page("app_pages/evaluation.py", title="Songletter · Evaluasi", url_path="evaluasi")
page = st.navigation([home, report], position="hidden")

st.html(stylesheet((ASSETS / "menu.css").read_text(encoding="utf8")))
with st.container(key="corner", gap=None):
    with st.popover("Menu", key=f"options_{page.url_path}", width="stretch"):
        with st.container(key="choices"):
            language = st.selectbox("Bahasa / Language", list(COPY), key="language")
            if page.url_path == home.url_path:
                st.page_link(report, icon=":material/monitoring:",
                             label="Evaluasi model" if language == "Indonesia" else "Model evaluation")
            else:
                st.page_link(home, icon=":material/mail:",
                             label="Kembali ke Songletter" if language == "Indonesia" else "Back to Songletter")
page.run()
