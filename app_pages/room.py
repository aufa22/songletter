from concurrent.futures import ThreadPoolExecutor
import json
import os
import streamlit as st
import csv
from src.recommender import MOODS, recommend

from src.thresholds import select_emotions
from src.copytext import COPY
from src.covers import show_artwork
from src.studio import compose, result_card
from src.kitty_post import mood_preview
from src.themes import dominant_mood, room_state

language, text_input, threshold, submit, preview = compose()
ui = COPY[language]
# Keep the room independent of the recommendation cards and input reruns.
room = st.empty()
room.html(room_state(st.session_state.get("room_mood", "morning")))


@st.cache_resource(show_spinner=False)
def load_artifacts(choice, modified):
    import tensorflow as tf
    from tensorflow.keras.preprocessing.text import tokenizer_from_json

    model_path = f"models/{choice}.keras"
    tokenizer_path = f"models/{choice}_tokenizer.json"
    metadata_path = f"models/{choice}_metadata.json"
    if not all(os.path.exists(p) for p in [model_path, tokenizer_path, metadata_path]):
        return None
    model = tf.keras.models.load_model(model_path, compile=False)
    with open(tokenizer_path, encoding="utf-8") as f:
        tokenizer = tokenizer_from_json(f.read())
    with open(metadata_path, encoding="utf-8") as f:
        meta = json.load(f)
    return model, tokenizer, meta

@st.cache_resource(show_spinner=False)
def load_translator(modified):
    from src.translation import IndonesianTranslator

    return IndonesianTranslator()


def predict(artifacts, text):
    from src.preprocessing import prepare_texts
    model, tokenizer, meta = artifacts
    x, _ = prepare_texts([text], max_len=meta["max_len"], tokenizer=tokenizer)
    scores = model(x, training=False).numpy()[0]
    return sorted(zip(meta["labels"], scores), key=lambda item: item[1], reverse=True)


def prepare_result(name, ranked, threshold, exclude=()):
    ranked = [(label, score) for label, score in ranked if label in MOODS]
    emotions = select_emotions(ranked, threshold)
    try:
        songs = recommend(emotions, exclude=exclude) if emotions else []
    except (OSError, UnicodeError, csv.Error):
        return name, ranked, emotions, [], "catalog_error"
    warning = "" if songs else "no_songs"
    return name, ranked, emotions, songs, warning


@st.cache_resource
def language_detector():
    from langdetect.detector_factory import DetectorFactory, PROFILES_DIRECTORY

    factory = DetectorFactory()
    factory.seed = 0
    factory.load_profile(PROFILES_DIRECTORY)
    return factory


def likely_indonesian(text):
    from langdetect.lang_detect_exception import LangDetectException

    detector = language_detector().create()
    detector.append(text.lower())
    try:
        return any(item.lang == "id" and item.prob >= 0.90
                   for item in detector.get_probabilities())
    except LangDetectException:
        return False


def render_music(rows):
    cards = [result_card(*result, ui) for result in rows]
    st.html('<div class="letters">' + "".join(cards) + '</div>')
    st.html(f'<div class="foot">{ui["footer"]}</div>')
    show_artwork([(i + (5 if name == "GRU" else 0), song)
                  for name, _, _, songs, _ in rows for i, song in enumerate(songs)])


def show_previous():
    previous = st.session_state.get("last_recommendations")
    if previous and preview is not None:
        title = ("Rekomendasi lagu dari surat sebelumnya" if language == "Indonesia"
                 else "Song recommendations from your previous letter")
        st.html(f'<div class="previous-songs" role="heading" aria-level="2">{title}</div>')
        render_music(previous)


if submit or st.session_state.get("six_emotion_result_input") != (text_input, threshold):
    st.session_state.pop("results", None)

if submit:
    translation = None
    model_text = text_input.strip()
    if not model_text:
        st.warning(ui["empty"])
        show_previous()
        st.stop()
    if not any(c.isalpha() for c in model_text):
        st.warning(ui["words"])
        show_previous()
        st.stop()
    if language == "Indonesia" or likely_indonesian(model_text):
        try:
            with st.spinner("Menerjemahkan curhatan..." if language == "Indonesia" else "Translating Indonesian..."):
                modified = os.stat("src/translation.py").st_mtime_ns
                model_text = load_translator(modified).translate(model_text)
        except ValueError as exc:
            st.warning(str(exc))
            show_previous()
            st.stop()
        except (ImportError, RuntimeError, OSError):
            st.error("Penerjemah belum bisa dijalankan. Coba lagi sebentar.")
            show_previous()
            st.stop()
        translation = model_text

    with st.spinner(ui["loading"]):
        models = {}
        for name in ("BiLSTM", "GRU"):
            path = f"models/{name.lower()}.keras"
            modified = os.stat(path).st_mtime_ns if os.path.isfile(path) else None
            try:
                models[name] = load_artifacts(name.lower(), modified)
            except (OSError, ValueError, TypeError, KeyError):
                models[name] = None
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = {name: pool.submit(predict, model, model_text)
                    for name, model in models.items() if model}

    from src.preprocessing import clean_text
    truncated = [meta["max_len"] for _, tokenizer, meta in filter(None, models.values())
                 if len(tokenizer.texts_to_sequences([clean_text(model_text)])[0]) > meta["max_len"]]
    st.session_state.truncation_limit = min(truncated, default=None)
    results = []
    for name, artifacts in models.items():
        ranked = jobs[name].result() if name in jobs else []
        level = threshold
        if threshold == "auto":
            metadata = artifacts[2] if artifacts else {}
            level = metadata.get("thresholds", metadata.get("threshold", 0.30))
        used = {song["url"] for _, _, _, tracks, _ in results for song in tracks}
        results.append(prepare_result(name, ranked, level, exclude=used))
    if any(ranked for _, ranked, *_ in results):
        st.session_state.room_mood = dominant_mood(results)
        room.html(room_state(st.session_state.room_mood))
    st.session_state.six_emotion_result_input = (text_input, threshold)
    st.session_state.results = (translation, results)

if "results" in st.session_state:
    translation, results = st.session_state.results
    preview.html(mood_preview(results, ui))
    st.html('<div id="songs"></div>')
    if st.session_state.get("truncation_limit"):
        st.info(ui["truncated"].format(n=st.session_state.truncation_limit))
    if translation:
        with st.expander(ui["translation"]):
            st.text(translation)
    if any(songs for _, _, _, songs, _ in results):
        # Keep one snapshot of the exact tracks; never retain the previous letter text.
        st.session_state.last_recommendations = results
        render_music(results)
    else:
        render_music(results)
        show_previous()
else:
    show_previous()
