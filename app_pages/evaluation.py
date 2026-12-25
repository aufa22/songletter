"""Read the saved eight- and six-label Attention audit without running inference."""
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
active = stats["active"]
translations = {**COPY["Indonesia"]["emotions"], "surprise": "Terkejut", "disgust": "Jijik"}


def emotion_detail(data, key):
    options = [translations[label] if idn else label.title() for label in data["labels"]]
    choice = st.selectbox(t("Pilih emosi", "Choose an emotion"), options, key=key)
    index = options.index(choice)
    matrices = [data[m]["matrix"][index] for m in models]
    scores = []
    for (tn, fp), (fn, tp) in matrices:
        scores.append([pct(2*tp/(2*tp+fp+fn)), pct(tp/(tp+fp)), pct(tp/(tp+fn)),
                       num(tp), num(fp), num(fn), num(tn)])
    fields = ["F1", t("Presisi", "Precision"), "Recall", "TP", "FP", "FN", "TN"]
    comparison(zip(fields, *scores), choice)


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
        full_label = t("8 emosi", "8 emotions")
        panels.append(f'<div class="metric {model}"><b>{name}</b><strong>{pct(score)}</strong>'
                      f'<span>Micro-F1 · {full_label}</span><div><i style="width:{score:.4%}"></i></div>'
                      '</div>')
    st.html('<div class="pair">' + "".join(panels) + '</div>')
    overall, emotion, training = st.tabs([t("Ringkasan", "Overview"), t("Per emosi", "By emotion"),
                                         t("Pelatihan", "Training")])
    with overall:
        metrics = [("Micro-F1", "micro_f1"), ("Macro-F1", "macro_f1"),
                   (t("Presisi mikro", "Micro precision"), "precision"),
                   (t("Recall mikro", "Micro recall"), "recall"), ("Exact match", "exact_match"),
                   ("Hamming loss", "hamming_loss")]
        comparison([(name, *(pct(stats[m][key]) for m in models)) for name, key in metrics],
                   t("Metrik", "Metric"))
    with emotion:
        emotion_detail(stats, "emotion_detail")
    with training:
        st.html('<div class="curve-key"><b>━ '+t("Latih","Training")+'</b> &nbsp; <em>━ '+t("Validasi","Validation")+
                '</em></div><div class="pair">' + "".join(
                    f'<div class="metric"><b>{n}</b>{curve(m)}<span>Epoch</span></div>'
                    for m,n in zip(models,names)) + '</div>')
        comparison([(str(i+1), *(num(stats[m]["history"][i][1], 4) for m in models))
                    for i in range(len(stats["gru"]["history"]))], t("Loss validasi / epoch","Validation loss / epoch"))
    with st.expander(t("Analisis tambahan · 6 emosi aktif", "Additional analysis · 6 active emotions"),
                     expanded=False):
        st.caption(t("Ambang otomatis", "Automatic thresholds"))
        comparison([(name, *(pct(active[m][key]) for m in models)) for name, key in metrics],
                   t("Metrik", "Metric"))
        st.caption(t(f"Teks uji tanpa label aktif · {num(active['empty'])}",
                     f"Test texts without active labels · {num(active['empty'])}"))
        emotion_detail(active, "active_detail")
