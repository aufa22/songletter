import json
import os
import streamlit as st
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.text import tokenizer_from_json
from src.preprocessing import prepare_texts
from src.recommender import recommend

st.set_page_config(page_title="Emotion-to-Music", page_icon="🎧", layout="centered")
st.title("🎧 Emotion-to-Music")
st.write("Tulis apa yang sedang kamu rasakan. Model akan memperkirakan beberapa emosi dan memberi rekomendasi musik.")
st.caption("Demo penelitian — GoEmotions berbahasa Inggris. Hasil prediksi bukan diagnosis psikologis.")

model_choice = st.selectbox("Pilih model", ["bilstm", "gru"])
text_input = st.text_area("Your text", placeholder="I feel excited but also a little nervous about tomorrow...")
threshold = st.slider("Ambang prediksi emosi", 0.10, 0.90, 0.30, 0.05)

@st.cache_resource
def load_artifacts(choice):
    model_path = f"models/{choice}.keras"
    tokenizer_path = f"models/{choice}_tokenizer.json"
    metadata_path = f"models/{choice}_metadata.json"
    if not all(os.path.exists(p) for p in [model_path, tokenizer_path, metadata_path]):
        return None
    model = tf.keras.models.load_model(model_path)
    with open(tokenizer_path, encoding="utf-8") as f:
        tokenizer = tokenizer_from_json(f.read())
    with open(metadata_path, encoding="utf-8") as f:
        meta = json.load(f)
    return model, tokenizer, meta

if st.button("Analisis emosi & rekomendasikan musik", type="primary"):
    if not text_input.strip():
        st.warning("Masukkan teks terlebih dahulu.")
    else:
        artifacts = load_artifacts(model_choice)
        if artifacts is None:
            st.error(f"Checkpoint {model_choice.upper()} belum ditemukan. Jalankan training sesuai petunjuk README.")
        else:
            model, tokenizer, meta = artifacts
            x, _ = prepare_texts([text_input], max_len=meta["max_len"], tokenizer=tokenizer)
            probabilities = model.predict(x, verbose=0)[0]
            ranked = sorted(zip(meta["labels"], probabilities), key=lambda item: item[1], reverse=True)
            emotions = [label for label, score in ranked if score >= threshold]
            if not emotions:
                emotions = [ranked[0][0]]
            st.subheader("Emosi yang terdeteksi")
            st.write(", ".join(emotions))
            st.bar_chart({label: float(score) for label, score in ranked[:8]})
            st.subheader("Rekomendasi musik")
            for song in recommend(emotions):
                st.markdown(f"**{song['title']}** — {song['artist']}  \n<small>Mood: {song['mood']} · cocok dengan: {song['matched_emotion']}</small>", unsafe_allow_html=True)
