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
    label = data["labels"][options.index(choice)]
    if label not in active["labels"]:
        st.info(t("Model belajar mengenali emosi ini, tapi Songletter tidak memakainya untuk memilih lagu.",
                  "Only evaluated with 8 emotions. This mood is excluded from song selection."))
    index = data["labels"].index(label)
    matrices = [data[m]["matrix"][index] for m in models]
    scores = []
    for (tn, fp), (fn, tp) in matrices:
        scores.append([pct(2*tp/(2*tp+fp+fn)), pct(tp/(tp+fp)), pct(tp/(tp+fn)),
                       num(tp), num(fp), num(fn), num(tn)])
    fields = ["F1", t("Presisi", "Precision"), "Recall", t("Tepat", "Detected") + " (TP)",
              t("Berlebih", "Extra") + " (FP)", t("Terlewat", "Missed") + " (FN)",
              t("Sama-sama tidak mendeteksi", "Correct negative") + " (TN)"]
    comparison(zip(fields, *scores), choice)
    (_, _), (missed, found) = matrices[0]
    count = num(missed + found)
    st.write(t(f"Di data uji, **{count} teks** ditandai dengan emosi **{choice}**. "
               "Begini cara membaca angka di tabel untuk masing-masing model.",
               f"In the test data, **{count} texts** carry the **{choice}** label. "
               "Here is how each model did on those texts."))
    for name, ((tn, fp), (fn, tp)) in zip(names, matrices):
        st.write(t(f"**{name}** menemukan {num(tp)} dari {count} teks tadi (TP) dan melewatkan "
                   f"{num(fn)} lainnya (FN). Model juga mendeteksi {choice} pada {num(fp)} teks lain "
                   "yang tidak ditandai dengan emosi itu (FP).",
                   f"**{name}** found {num(tp)} of those {count} texts (TP) and missed {num(fn)} (FN). "
                   f"It also predicted {choice} for {num(fp)} other texts without that label (FP)."))
    st.caption(t(f"TN berarti model dan penilai sama-sama tidak menemukan emosi {choice} dalam teks.",
                 f"TN counts texts where neither the model nor the reviewers identified {choice}."))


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
    b, g = (stats[m]["multi_exact"] for m in models)
    total = test["multi"]
    st.write(t("**Bagaimana kita tahu prediksinya tepat?** Orang yang membaca teks di GoEmotions sudah "
               "menandai perasaan yang mereka tangkap. Tanda ini disebut *label emosi*. "
               "Kita membandingkan prediksi setiap model dengan label pada teks yang sama.",
               "**How do we check a prediction?** People who read the GoEmotions texts marked the feelings "
               "they noticed. We compare each model's predictions with those emotion labels."))
    st.write(t(f"GRU sedikit unggul dalam Micro-F1. Dari {total} teks dengan beberapa label emosi, "
               f"prediksi GRU cocok sepenuhnya pada {g} teks dan BiLSTM pada {b} teks.",
               f"GRU has a slightly higher Micro-F1. Of {total} texts with multiple labels, GRU matched "
               f"the full set on {g} texts and BiLSTM on {b}."))
    overall, emotion, training = st.tabs([t("Ringkasan", "Overview"), t("Per emosi", "By emotion"),
                                         t("Pelatihan", "Training")])
    with overall:
        metrics = [("Micro-F1", "micro_f1"), ("Macro-F1", "macro_f1"),
                   (t("Presisi mikro", "Micro precision"), "precision"),
                   (t("Recall mikro", "Micro recall"), "recall"), ("Exact match", "exact_match"),
                   ("Hamming loss ↓", "hamming_loss")]
        st.write(t("Kita menilai semua 8 emosi yang dipelajari kedua model, termasuk Jijik dan Terkejut.",
                   "We evaluate all 8 emotions both models learned, including Disgust and Surprise."))
        comparison([(name, *(pct(stats[m][key]) for m in models)) for name, key in metrics],
                   t("Metrik", "Metric"))
        st.write(t("**Cara membaca tabel**\n\n"
                   "Bayangkan seseorang menulis *Aku senang bisa lulus, tapi sedih harus berpisah dengan teman.* "
                   "Misalnya, penilai menandai Senang dan Sedih, sedangkan model hanya menangkap Senang.\n\n"
                   "- **Presisi** melihat seberapa sering tebakan model tepat. Di contoh ini, satu-satunya tebakan "
                   "model benar, jadi presisinya 100%.\n"
                   "- **Recall** melihat berapa banyak emosi yang berhasil ditemukan. Model menemukan satu dari dua "
                   "emosi, jadi recall-nya 50%.\n"
                   "- **Exact match** meminta semua emosi cocok. Karena Sedih terlewat, prediksinya belum lengkap.\n"
                   "- **Hamming loss** menghitung bagian yang salah. Di sini hanya satu dari delapan emosi yang "
                   "keliru, jadi nilainya 12,5%. Makin kecil, makin baik.\n\n"
                   "**F1** menyeimbangkan presisi dan recall. Untuk seluruh data uji, **Micro-F1** menghitung "
                   "semua tebakan sekaligus. **Macro-F1** menghitung F1 setiap emosi dulu, lalu mengambil "
                   "rata-ratanya. Dengan begitu, emosi yang jarang muncul punya bobot yang sama.",
                   "**Reading the table**\n\n"
                   "Imagine a letter saying *I'm happy to graduate but sad to leave my friends.* "
                   "Suppose reviewers marked Joy and Sadness, while the model only picked Joy.\n\n"
                   "- **Precision** asks how often guesses are right. The only guess was right, so precision is 100%.\n"
                   "- **Recall** asks how many marked emotions the model found. One out of two gives 50% recall.\n"
                   "- **Exact match** requires the whole set. Missing Sadness makes this an incomplete match.\n"
                   "- **Hamming loss** counts incorrect decisions. One mistake across eight emotions gives 12.5%. "
                   "Lower is better.\n\n"
                   "**F1** balances precision and recall. **Micro-F1** pools decisions across the test set. "
                   "**Macro-F1** averages the F1 scores of individual emotions so rare emotions get equal weight."))
        st.write(t("**Apa gunanya Attention?** Coba bandingkan *aku senang* dan *aku tidak senang*. "
                   "Satu kata bisa mengubah makna kalimat. Dengan empat *attention heads*, model bisa belajar "
                   "memperhatikan beberapa bagian kalimat sekaligus, termasuk kata *tidak*.",
                   "**How does Attention help?** Compare *I am happy* with *I am not happy*. One word changes "
                   "the meaning. Four attention heads let the model learn to focus on different parts of the "
                   "sentence, including the word *not*."))
    with emotion:
        emotion_detail(stats, "emotion_detail")
    with training:
        st.html('<div class="curve-key"><b>━ '+t("Latih","Training")+'</b> &nbsp; <em>━ '+t("Validasi","Validation")+
                '</em></div><div class="pair">' + "".join(
                    f'<div class="metric"><b>{n}</b>{curve(m)}<span>Epoch</span></div>'
                    for m,n in zip(models,names)) + '</div>')
        st.write(t("**Kenapa memilih putaran ketiga?** Setiap kali model selesai membaca seluruh contoh latihan, "
                   "kita menyebutnya satu *epoch*. Untuk melihat perkembangannya, kita juga menguji model "
                   "dengan teks terpisah yang disebut data validasi. Garis validasi kedua model mencapai titik "
                   "terendah pada putaran ketiga. Setelah itu, kesalahan saat latihan terus berkurang, tapi "
                   "kesalahan pada teks validasi justru bertambah. Ini tanda awal *overfitting*.",
                   "An *epoch* is one pass through the training data. Lower loss means smaller errors. Both "
                   "models did best on the validation texts in round three. After that, training loss kept "
                   "falling while validation loss rose. This is an early sign of *overfitting*."))
        comparison([(str(i+1), *(num(stats[m]["history"][i][1], 4) for m in models))
                    for i in range(len(stats["gru"]["history"]))], t("Loss validasi / epoch","Validation loss / epoch"))
    st.caption(t("Kami menguji cara model membaca emosi dalam teks bahasa Inggris. Skor ini belum menunjukkan seberapa baik terjemahan atau seberapa cocok lagu yang dipilih.",
                 "Scores cover English text classification. Translation quality and song relevance are untested."))
    st.download_button(t("Unduh laporan 8 emosi (PDF)", "Download 8-emotion report (PDF, Indonesian)"),
                       (folder / "Songletter.pdf").read_bytes(), file_name="Songletter.pdf",
                       mime="application/pdf", on_click="ignore", icon=":material/download:")
    with st.expander(t("Analisis tambahan · 6 emosi aktif", "Additional analysis · 6 active emotions"),
                     expanded=False):
        st.write(t("Di sini kita melihat seberapa baik kedua model mengenali 6 mood yang dipakai "
                   "Songletter untuk memilih lagu saat ambang otomatis aktif.",
                   "Here we measure how well both models identify the 6 moods Songletter uses "
                   "to pick songs with automatic thresholds."))
        comparison([(name, *(pct(active[m][key]) for m in models)) for name, key in metrics],
                   t("Metrik", "Metric"))
        empty = num(active["empty"])
        st.info(t(f"**Kenapa ada teks yang sulit dinilai?** Ada {empty} teks yang hanya ditandai dengan "
                  "Jijik, Terkejut, atau keduanya. Kedua emosi ini tidak dipakai untuk memilih lagu. "
                  "Jadi, untuk teks tersebut, tidak ada mood yang cocok dengan label di data uji. "
                  "Karena Songletter tetap memilih minimal satu mood, prediksinya tidak bisa cocok sepenuhnya "
                  "dalam perhitungan *exact match*.",
                  f"**Why are some texts hard to score?** Reviewers marked {empty} texts with only Disgust, "
                  "Surprise, or both. Neither is used to pick songs. Songletter always chooses at least one "
                  "mood, so these predictions cannot match the remaining labels exactly."))
        st.write(t("**Rincian 6 emosi aktif**", "**Breakdown by active emotion**"))
        emotion_detail(active, "active_detail")
