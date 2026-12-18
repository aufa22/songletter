from concurrent.futures import ThreadPoolExecutor
import json
import os
import streamlit as st
import tensorflow as tf
from tensorflow.keras.preprocessing.text import tokenizer_from_json
from src.preprocessing import prepare_texts
from src.recommender import recommend

from src.thresholds import select_emotions
from src.copytext import COPY
from src.covers import attach_covers
from src.design import compose, result_card

st.set_page_config(page_title="Songletter", page_icon="💌", layout="wide")
language, text_input, threshold, submit = compose()
ui = COPY[language]


@st.cache_resource(show_spinner=False)
def load_artifacts(choice, modified):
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
    model, tokenizer, meta = artifacts
    x, _ = prepare_texts([text], max_len=meta["max_len"], tokenizer=tokenizer)
    scores = model(x, training=False).numpy()[0]
    return sorted(zip(meta["labels"], scores), key=lambda item: item[1], reverse=True)


def prepare_result(name, ranked, threshold):
    emotions = select_emotions(ranked, threshold)
    try:
        songs = recommend(emotions) if emotions else []
    except (OSError, UnicodeError):
        return name, ranked, emotions, [], "catalog_error"
    warning = "" if songs else "no_songs"
    return name, ranked, emotions, songs, warning


if submit or st.session_state.get("augmented_result_input") != (text_input, threshold):
    st.session_state.pop("results", None)

if submit:
    translation = None
    model_text = text_input.strip()
    if not model_text:
        st.warning(ui["empty"])
        st.stop()
    if language == "Indonesia":
        try:
            with st.spinner("Menerjemahkan curhatan..."):
                modified = os.stat("src/translation.py").st_mtime_ns
                model_text = load_translator(modified).translate(model_text)
        except ValueError as exc:
            st.warning(str(exc))
            st.stop()
        except (ImportError, RuntimeError, OSError):
            st.error("Penerjemah belum bisa dijalankan. Coba lagi sebentar.")
            st.stop()
        translation = model_text

    with st.spinner(ui["loading"]):
        models = {}
        for name in ("BiLSTM", "GRU"):
            path = f"models/{name.lower()}.keras"
            modified = os.stat(path).st_mtime_ns if os.path.isfile(path) else None
            models[name] = load_artifacts(name.lower(), modified)
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = {name: pool.submit(predict, model, model_text)
                    for name, model in models.items() if model}

    results = []
    for name, artifacts in models.items():
        ranked = jobs[name].result() if name in jobs else []
        level = threshold
        if threshold == "auto":
            metadata = artifacts[2] if artifacts else {}
            level = metadata.get("thresholds", metadata.get("threshold", 0.30))
        results.append(prepare_result(name, ranked, level))
    with st.spinner(ui["covers"]):
        attach_covers([song for _, _, _, songs, _ in results for song in songs])
    st.session_state.augmented_result_input = (text_input, threshold)
    st.session_state.results = (translation, results)

if "results" in st.session_state:
    translation, results = st.session_state.results
    if translation:
        with st.expander(ui["translation"]):
            st.text(translation)
    cards = [result_card(*result, ui) for result in results]
    st.html('<div class="letters">' + "".join(cards) + '</div>')
    st.html(f'<div class="foot">{ui["footer"]}</div>')
