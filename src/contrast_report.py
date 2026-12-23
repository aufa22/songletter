"""Render the recorded results without rerunning training or translation."""
from pathlib import Path
import json

RESULTS = Path(__file__).resolve().parents[1] / "results"
NAMES = dict(joy='Senang', sadness='Sedih', anger='Marah', fear='Takut',
             surprise='Terkejut', disgust='Jijik', neutral='Netral', love='Cinta')


def read(path):
    return json.loads((RESULTS / path).read_text(encoding='utf8'))


def labels(output):
    scores = output['scores']
    return ', '.join(f'{NAMES[k]} {scores[k]:.0%}' for k in
                     sorted(output['labels'], key=scores.get, reverse=True))


def main():
    d = read('contrast/context.json')
    lines = ['# Songletter | Attention dan pelatihan kontras',
             '', '## GoEmotions · 5.427 teks uji', '',
             '| Model | Versi | Micro F1 | Macro F1 | Semua label tepat | Presisi | Recall | Epoch terbaik |',
             '|---|---|---:|---:|---:|---:|---:|---:|']
    for name in ['bilstm', 'gru']:
        for path, version in [('', 'Attention'), ('contrast/', 'Kontras')]:
            r = read(path + name + '.json')
            values = ' | '.join(f'{r[k]:.2%}' for k in
                                ['micro_f1','macro_f1','exact_match','precision','recall'])
            lines.append(f"| {name} | {version} | {values} | {r['best_epoch']} |")
    lines += ['', '## Curhatan Indonesia', '',
              'Setiap hitungan mensyaratkan seluruh label tepat tanpa label tambahan. '
              'Satu pasangan berhasil bila kedua kalimatnya tepat.', '',
              '| Model | 7 utama | 5 variasi lama | 20 tambahan | Pasangan lengkap | 40 konteks lama | Micro F1 konteks lama |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for key, groups in d['summary'].items():
        a, b, c, e = groups.values()
        lines.append(f"| {key} | {a['exact']}/7 | {b['exact']}/5 | {c['exact']}/20 | "
                     f"{c['both_correct']}/10 | {e['exact']}/40 | {e['micro_f1']:.2%} |")
    lines += ['', '## Setelah mengeluarkan contoh yang pernah dilatih', '',
              'Dua terjemahan cocok dengan data latih. Seluruh pasangan yang memuat salah satu '
              'contoh tersebut dikeluarkan dari hitungan pasangan di bawah.', '',
              '| Model | Utama | Tambahan | Pasangan lengkap |',
              '|---|---:|---:|---:|']
    for key in d['summary']:
        def correct(row):
            return set(row[key]['labels']) == set(row['expected'])
        main_rows = [r for r in d['rows'][:7] if not r['seen']]
        extra = [r for r in d['rows'][12:32] if not r['seen']]
        pairs = [d['rows'][i:i+2] for i in range(12,32,2)]
        pairs = [pair for pair in pairs if not any(r['seen'] for r in pair)]
        lines.append(f"| {key} | {sum(map(correct,main_rows))}/{len(main_rows)} | "
                     f"{sum(map(correct,extra))}/{len(extra)} | "
                     f"{sum(all(map(correct,p)) for p in pairs)}/{len(pairs)} |")
    lines += ['', '## Metode dan batasan', '',
              'Kedua arsitektur tetap memakai empat kepala attention. Data awal berisi 43.410 teks '
              'GoEmotions dan 3.281 contoh sintetis. Eksperimen menambahkan 929 pasangan sintetis '
              '(1.858 teks) khusus data latih. Setiap pasangan tetap bersama saat pengacakan.',
              '', 'Loss utama memakai weighted binary cross-entropy. Untuk label berbeda, penalti '
              'kuadrat berlaku jika selisih skor ke arah target kurang dari 0,5. Untuk label positif '
              'bersama, penalti berupa kuadrat selisih skor. Bobot penalti 0,35. Validasi memakai '
              'loss utama saja. Ambang tiap label ditentukan melalui validasi, dengan cadangan '
              'skor tertinggi jika tidak ada yang lolos.',
              '', 'Satu seed (42). Augmentasi dan loss berubah bersamaan sehingga kontribusi masing-masing '
              'belum terpisah. Label curhatan adalah perkiraan untuk diagnosis. Pola kalimat bisa '
              'mirip data sintetis. Tanda * berarti terjemahan yang dinormalisasi ada di data latih.',
              '', 'Angka pada tabel berikut adalah skor sigmoid per label. Skor dapat berjumlah lebih dari 100%. '
              'Lihat [data lengkap](context.json) untuk seluruh skor dan terjemahan.']
    for title, rows in [('Tujuh contoh utama', d['rows'][:7]), ('Variasi lama', d['rows'][7:12]),
                        ('Sepuluh pasangan tambahan', d['rows'][12:32]), ('Konteks lama', d['rows'][32:])]:
        lines += ['', '## ' + title, '',
                  '| Curhatan | Target | BiLSTM awal | BiLSTM kontras | GRU awal | GRU kontras |',
                  '|---|---|---|---|---|---|']
        for row in rows:
            text = row['text'] + (' *' if row['seen'] else '')
            expected = ', '.join(NAMES[k] for k in row['expected'])
            cells = [text, expected] + [labels(row[key]) for key in d['summary']]
            lines.append('| ' + ' | '.join(cells) + ' |')
    (RESULTS / 'contrast/README.md').write_text('\n'.join(lines) + '\n', encoding='utf8')


if __name__ == '__main__':
    main()
