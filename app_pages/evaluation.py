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
labels = stats["labels"]
translations = {**COPY["Indonesia"]["emotions"], "surprise": "Terkejut", "disgust": "Jijik"}
label_names = [translations[label] if idn else label.title() for label in labels]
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
        six = pct(active[model]["micro_f1"])
        full_label = t("8 emosi", "8 emotions")
        active_label = t("6 emosi aktif", "6 active emotions")
        panels.append(f'<div class="metric {model}"><b>{name}</b><strong>{pct(score)}</strong>'
                      f'<span>Micro-F1 · {full_label}</span><div><i style="width:{score:.4%}"></i></div>'
                      f'<strong>{six}</strong><span>Micro-F1 &middot; {active_label}</span>'
                      f'<div><i style="width:{active[model]["micro_f1"]:.4%}"></i></div></div>')
    st.html('<div class="pair">' + "".join(panels) + '</div>')
    b, g = (stats[m]["multi_exact"] for m in models)
    total = test["multi"]
    st.write(t(f"GRU punya skor Micro-F1 lebih tinggi di kedua pengujian. Tapi bagaimana kalau satu surat "
               f"mengandung beberapa emosi? Dari {total} teks seperti ini pada uji 8 emosi, GRU berhasil "
               f"menebak semua emosi tanpa menambahkan yang lain pada {g} teks dan BiLSTM pada {b} teks.",
               f"GRU has the higher Micro-F1 in both tests. What happens when a letter expresses several feelings? "
               f"In the 8-emotion test, GRU got the full set right with no extra guesses on {g} of {total} "
               f"such texts. BiLSTM did so on {b}."))
    overall, emotion, training = st.tabs([t("Ringkasan", "Overview"), t("Per emosi", "By emotion"),
                                         t("Pelatihan", "Training")])
    with overall:
        metrics = [("Micro-F1", "micro_f1"), ("Macro-F1", "macro_f1"),
                   (t("Presisi mikro", "Micro precision"), "precision"),
                   (t("Recall mikro", "Micro recall"), "recall"), ("Exact match", "exact_match"),
                   ("Hamming loss ↓", "hamming_loss")]
        st.write(t("**Kenapa ada dua skor?** Kedua model belajar mengenali 8 emosi. Saat memilih lagu, "
                   "Songletter hanya memakai 6 karena belum ada playlist khusus untuk Jijik dan Terkejut. "
                   "Jadi kita menguji model yang sama dua kali, sekali untuk semua emosi dan sekali mengikuti "
                   "cara web memilih mood secara otomatis.",
                   "**Why two scores?** Both models learned 8 emotions. Songletter uses 6 to pick songs because "
                   "Disgust and Surprise have no dedicated playlists. We tested the same models twice, first "
                   "with all 8 emotions and then with the 6 used by the app in automatic mode."))
        st.write(t("**Cara kerja Attention** · Coba bandingkan ‘aku senang’ dan ‘aku pernah senang, tapi sekarang sedih’. "
                   "Kata ‘senang’ muncul di keduanya. Agar bisa menangkap konteksnya, model belajar memberi bobot "
                   "berbeda pada tiap kata. Ada empat kelompok bobot (*attention heads*), jadi model bisa memperhatikan beberapa bagian kalimat sekaligus. "
                   "Model menggabungkan hasilnya untuk memperkirakan emosi yang muncul.",
                   "**How Attention works** · Compare ‘I’m happy’ with ‘I used to be happy, but now I’m sad.’ "
                   "Both contain ‘happy’. To pick up context, four attention heads can each give different "
                   "weights to words in the sentence. The model combines their summaries to score each emotion."))
        comparison([(f"{name} · {count}", *(pct(data[m][key]) for m in models))
                    for name, key in metrics for count, data in [(8, stats), (6, active)]],
                   t("Metrik · emosi", "Metric · emotions"))
        empty = num(active["empty"])
        st.write(t("**Cara membaca tabel**\n\n"
                   "- **Presisi** menunjukkan seberapa sering tebakan model benar. **Recall** menunjukkan seberapa "
                   "banyak emosi dalam kunci jawaban yang berhasil ditemukan.\n"
                   "- **F1** menyeimbangkan keduanya. **Micro-F1** menghitung semua tebakan sekaligus. "
                   "**Macro-F1** menghitung F1 tiap emosi lalu mengambil rata-ratanya, jadi emosi yang jarang "
                   "muncul punya bobot yang sama.\n"
                   "- **Exact match** hanya menghitung teks yang semua emosinya ditebak dengan tepat, tanpa ada "
                   "yang terlewat atau berlebih. **Hamming loss** menghitung seberapa sering model salah "
                   "menentukan ada atau tidaknya tiap emosi. Makin kecil nilainya, makin baik.",
                   "**Reading the table**\n\n"
                   "- **Precision** asks how often the model’s guesses are right. **Recall** asks how many of "
                   "the emotions in the answer key it found.\n"
                   "- **F1** balances both. **Micro-F1** counts all decisions together. **Macro-F1** averages "
                   "each emotion’s F1, giving rare emotions equal weight.\n"
                   "- **Exact match** counts texts with no missed or extra emotions. **Hamming loss** tells us how "
                   "often the model is wrong about whether an emotion is present. Lower is better."))
        st.info(t(f"Mengapa exact match bisa turun? Dari teks uji yang sama, {empty} hanya berisi Jijik atau "
                  "Terkejut menurut kunci jawaban. Saat keduanya disisihkan, tidak ada lagi jawaban yang cocok "
                  "untuk teks itu. Karena Songletter selalu memilih setidaknya satu mood, semua teks tersebut "
                  "dihitung salah untuk exact match pada uji 6 emosi.",
                  f"Why can exact match drop? For {empty} texts, the answer key lists only Disgust or Surprise. "
                  "Removing those leaves no correct mood to pick. Songletter always picks at least one, so none "
                  "of these texts can count as an exact match in the 6-emotion test."))
    with emotion:
        choice = st.selectbox(t("Pilih emosi", "Choose an emotion"), label_names, key="emotion_detail")
        label = labels[label_names.index(choice)]
        data = stats
        if label in active["labels"]:
            scope = st.radio(t("Pilih hasil uji", "Evaluation scope"), [full_label, active_label],
                             horizontal=True, key="detail_scope")
            if scope == active_label:
                data = active
        else:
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
                  t("Benar tidak ada", "Correct negative") + " (TN)"]
        comparison(zip(fields, *scores), choice)
        st.write(t(f"Misalnya, model menebak {choice} padahal emosi itu tidak ada di kunci jawaban. "
                   f"Itu dihitung sebagai tebakan berlebih (FP). Kalau {choice} ada di kunci jawaban "
                   "tapi model tidak menemukannya, itu dihitung sebagai emosi yang terlewat (FN).",
                   f"If the model guesses {choice} when it isn’t in the answer key, that’s an extra guess (FP). "
                   f"If the answer key includes {choice} but the model misses it, that’s a missed emotion (FN)."))
    with training:
        st.html('<div class="curve-key"><b>━ '+t("Latih","Training")+'</b> &nbsp; <em>━ '+t("Validasi","Validation")+
                '</em></div><div class="pair">' + "".join(
                    f'<div class="metric"><b>{n}</b>{curve(m)}<span>Epoch</span></div>'
                    for m,n in zip(models,names)) + '</div>')
        st.write(t("Setiap kali model selesai mempelajari seluruh data latih, satu putaran atau *epoch* selesai. "
                   "Garis yang lebih rendah berarti kesalahan lebih kecil. Kedua model paling baik membaca teks "
                   "validasi pada putaran ketiga. Setelah itu, keduanya makin baik pada contoh latihan, tapi "
                   "kesalahannya membesar pada data validasi. Ini tanda awal *overfitting*.",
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
