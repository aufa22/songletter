"""Read the saved eight-label Attention audit without running inference."""
from base64 import b64encode
import json
from pathlib import Path

import streamlit as st

from src.copytext import COPY
from src.studio import ASSETS, stylesheet

folder = Path(__file__).resolve().parents[1] / "results" / "analisis"
stats = json.loads((folder / "stats.json").read_text(encoding="utf8"))
models = ("bilstm", "gru")
names = ("BiLSTM Attention", "GRU Attention")
idn = st.session_state.language == "Indonesia"


def t(indonesian, english):
    return indonesian if idn else english


def num(value, places=0):
    value = f"{value:,.{places}f}"
    return value.translate(str.maketrans(".,", ",.")) if idn else value


def pct(value):
    return num(value * 100, 2) + "%"


def comparison(rows, heading):
    body = []
    for label, left, right in rows:
        body.append(f'<tr><th scope="row">{label}</th><td>{left}</td><td>{right}</td></tr>')
    st.html(f'<table class="metrics"><thead><tr><th>{heading}</th><th>BiLSTM</th>'
            f'<th>GRU</th></tr></thead><tbody>{"".join(body)}</tbody></table>')


def curve(model):
    history = stats[model]["history"]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 215" '
           'font-family="monospace" font-size="14" fill="#dbe9ed">']
    for i in range(2, 6):
        y = 185 - (i - 2) * 55
        svg.append(f'<text x="3" y="{y+4}">{num(i/10,1)}</text>'
                   f'<path stroke="#365162" d="M42 {y}H422"/>')
    for j in range(len(history)):
        x = 52 + 90*j
        svg.append(f'<text x="{x-4}" y="208">{j+1}</text>')
    for series, color in enumerate(("#95e5ce", "#ffd087")):
        coords = [(52 + 90*j, 185 - (pair[series]-.2)*550) for j, pair in enumerate(history)]
        points = " ".join(f"{x},{y}" for x, y in coords)
        svg.append(f'<polyline fill="none" stroke="{color}" stroke-width="3" points="{points}"/>')
        for x, y in coords:
            svg.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
    data = b64encode(("".join(svg) + "</svg>").encode()).decode()
    return f'<img alt="Loss · {model.upper()}" src="data:image/svg+xml;base64,{data}">'


st.html(stylesheet((ASSETS / "report.css").read_text(encoding="utf8")))
test = stats["data"]["test"]
labels = stats["labels"]
translations = {**COPY["Indonesia"]["emotions"], "surprise": "Terkejut", "disgust": "Jijik"}
label_names = [translations[label] if idn else label.title() for label in labels]
delta = num(100 * (stats["gru"]["micro_f1"] - stats["bilstm"]["micro_f1"]), 2)
with st.container(key="report"):
    st.page_link("app_pages/room.py", label=t("Kembali ke Songletter", "Back to Songletter"),
                 icon=":material/arrow_back:")
    title = t("Evaluasi model", "Model evaluation")
    sample = t("teks uji", "test texts")
    st.html(f'<div class="report-cover"><small>GOEMOTIONS &nbsp; / &nbsp; {num(test["n"])} {sample}</small>'
            f'<h1>{title}</h1><p>BiLSTM Attention &amp; GRU Attention</p></div>')
    panels = []
    for model, name in zip(models, names):
        score = stats[model]["micro_f1"]
        panels.append(f'<div class="metric {model}"><b>{name}</b><strong>{pct(score)}</strong>'
                      f'<span>Micro-F1</span><div><i style="width:{score:.4%}"></i></div></div>')
    st.html('<div class="pair">' + "".join(panels) + '</div>')
    b, g = (stats[m]["multi_exact"] for m in models)
    total = test["multi"]
    st.write(t(f"Micro-F1 GRU lebih tinggi {delta} poin persentase. Pada teks dengan beberapa emosi, "
               f"GRU memprediksi seluruh label dengan tepat pada {g} dari {total} teks dan BiLSTM pada {b} teks.",
               f"GRU leads by {delta} percentage points in Micro-F1. On texts with multiple emotions, "
               f"GRU matched all labels on {g} of {total} texts, compared with {b} for BiLSTM."))
    overall, emotion, training = st.tabs([t("Ringkasan", "Overview"), t("Per emosi", "By emotion"),
                                         t("Pelatihan", "Training")])
    with overall:
        metrics = [("Micro-F1", "micro_f1"), ("Macro-F1", "macro_f1"),
                   (t("Presisi mikro", "Micro precision"), "precision"),
                   (t("Recall mikro", "Micro recall"), "recall"), ("Exact match", "exact_match"),
                   ("Hamming loss ↓", "hamming_loss")]
        comparison([(name, *(pct(stats[m][key]) for m in models)) for name, key in metrics],
                   t("Metrik", "Metric"))
        st.write(t("Micro-F1 menghitung semua keputusan label bersama-sama. Macro-F1 memberi bobot sama "
                   "pada tiap emosi. Exact match berarti semua label pada satu teks tepat. Hamming loss "
                   "mengukur proporsi keputusan label yang salah, jadi makin kecil makin baik.",
                   "Micro-F1 pools label decisions. Macro-F1 gives each emotion equal weight. Exact match "
                   "requires every label on a text to be correct. Lower Hamming loss means fewer incorrect label decisions."))
    with emotion:
        choice = st.selectbox(t("Pilih emosi", "Choose an emotion"), label_names, key="emotion_detail")
        index = label_names.index(choice)
        matrices = [stats[m]["matrix"][index] for m in models]
        scores = []
        for (tn, fp), (fn, tp) in matrices:
            scores.append([pct(2*tp/(2*tp+fp+fn)), pct(tp/(tp+fp)), pct(tp/(tp+fn)),
                           num(tp), num(fp), num(fn), num(tn)])
        fields = ["F1", t("Presisi", "Precision"), "Recall", t("Tepat", "Detected") + " (TP)",
                  t("Berlebih", "Extra") + " (FP)", t("Terlewat", "Missed") + " (FN)",
                  t("Negatif benar", "Correct negative") + " (TN)"]
        comparison(zip(fields, *scores), choice)
        st.write(t("Setiap emosi dinilai terpisah. Contohnya, FP berarti model memilih emosi yang tidak ada pada anotasi.",
                   "Each emotion is scored independently. An FP means the model added an emotion absent from the annotation."))
    with training:
        st.html('<div class="curve-key"><b>━ '+t("Latih","Training")+'</b> &nbsp; <em>━ '+t("Validasi","Validation")+
                '</em></div><div class="pair">' + "".join(
                    f'<div class="metric"><b>{n}</b>{curve(m)}<span>Epoch</span></div>'
                    for m,n in zip(models,names)) + '</div>')
        st.write(t("Loss validasi paling rendah pada epoch 3 untuk kedua model. Setelahnya loss latih terus turun "
                   "sementara loss validasi naik, tanda awal overfitting.",
                   "Both models reached their lowest validation loss at epoch 3. Training loss kept falling while "
                   "validation loss rose, an early sign of overfitting."))
        comparison([(str(i+1), *(num(stats[m]["history"][i][1], 4) for m in models))
                    for i in range(len(stats["gru"]["history"]))], t("Loss validasi / epoch","Validation loss / epoch"))
    st.info(t("Evaluasi memakai 8 label pada teks Inggris. Rekomendasi musik memakai 6 mood karena Terkejut dan Jijik "
              "disaring setelah prediksi. Skor ini tidak mengukur kualitas terjemahan atau kecocokan lagu.",
              "Evaluation uses 8 labels on English texts. Song recommendations use 6 moods because Surprise and Disgust "
              "are filtered after prediction. These scores do not measure translation quality or song relevance."))
    st.download_button(t("Unduh laporan evaluasi (PDF)", "Download report (PDF, Indonesian)"),
                       (folder / "Songletter.pdf").read_bytes(), file_name="Songletter.pdf",
                       mime="application/pdf", on_click="ignore", icon=":material/download:")
