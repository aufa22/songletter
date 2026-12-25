"""Interactive welcome screen. Keep both scenes mounted for smooth transitions."""
import base64

import streamlit as st

from src.studio import ASSETS, stylesheet


def welcome(language):
    idn = language == "Indonesia"
    cat = "Bangunkan kucing" if idn else "Wake the cat"
    radio = "Radio"
    back = "Kembali ke kamar" if idn else "Back to room"
    resume = "Buka surat" if idn else "Open letter"
    enter = "Masuk" if idn else "Enter"
    css = (ASSETS / "landing.css").read_text(encoding="utf8")
    picture = base64.b64encode((ASSETS / "landing.png").read_bytes()).decode("ascii")
    css = css.replace("url(landing.png)", f"url(data:image/png;base64,{picture})")
    st.html(stylesheet(css))
    st.html(f"""
        <div class="entry"><button type="button"><p>{enter}</p></button></div>""")
    st.html(f"""
        <button type="button" class="back-room">&#8592; {back}</button>""")
    st.html(f"""
        <div class="landing" data-lang="{language}">
          <div class="lakeside" role="img" aria-label="Songletter"></div>
          <span class="sunbeam"></span><span class="ripples"></span>
          <span class="sleep-letters" aria-hidden="true"></span>
          <div class="kitten-head" aria-hidden="true">
            <i class="kitten-eye left"></i><i class="kitten-eye right"></i><i class="mew-mouth"></i>
          </div>
          <button type="button" class="resume-letter"><span class="speech">{resume}</span></button>
          <button type="button" class="pet-kitten" aria-label="{cat}" title="{cat}"></button>
          <button type="button" class="tune-radio" title="{radio}">
             <span class="speech">{radio}</span><i></i>
          </button>
          <span class="radio-status" role="status"></span>
        </div>""")
    script = (ASSETS / "landing.js").read_text(encoding="utf8")
    sound = base64.b64encode((ASSETS / "meow.wav").read_bytes()).decode("ascii")
    st.html("<script>" + script.replace("__MEOW__", sound) + "</script>",
            unsafe_allow_javascript=True)
