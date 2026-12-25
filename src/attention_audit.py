"""Recompute the final Songletter Attention diagnostic tables on official splits."""
import csv
import json
import numpy as np
from sklearn.metrics import multilabel_confusion_matrix
from sklearn.preprocessing import MultiLabelBinarizer
from src.augment import generate
from src.data_loader import ROOT, LABELS, load_go_emotions, rows_to_xy
from src.evaluate import metrics
from src.recommender import MOODS
from src.thresholds import classify
from src.context_eval import predict

OUT = ROOT / 'results' / 'analisis'


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    data = load_go_emotions()
    enc = MultiLabelBinarizer(classes=LABELS).fit([LABELS])
    splits = {k: enc.transform(rows_to_xy(v)[1]) for k, v in data.items()}
    splits['total'] = np.vstack(list(splits.values()))
    splits['extra'] = enc.transform([tags for _, tags in generate(data)])
    y = splits['test']
    report = {'labels': LABELS, 'data': {k: dict(n=len(a), multi=int((a.sum(1)>1).sum()),
              counts=a.sum(0).tolist()) for k,a in splits.items()}}
    texts = rows_to_xy(data['test'])[0]
    columns = [[row['id'] for row in data['test']], y]
    active = [label for label in LABELS if label in MOODS]
    indices = [LABELS.index(label) for label in active]
    target = y[:, indices]
    report["active"] = dict(labels=active, empty=int((target.sum(1)==0).sum()))
    header = ['id','actual']
    exact = []
    for name in ['bilstm','gru']:
        ref = json.loads((ROOT / f'results/{name}.json').read_text())
        assert ref['attention_heads'] == 4 and ref['synthetic_count'] == len(splits['extra'])
        pred, scores = predict(ROOT / 'models', name, texts)
        assert np.isfinite(scores).all()
        stats = metrics(y, pred)
        assert all(np.isclose(v,ref[k]) for k,v in stats.items()), stats
        # Filter BEFORE the fallback, just like the automatic mode in room.py.
        limited = classify(scores[:, indices], [ref["thresholds"][l] for l in active])
        report["active"][name] = dict(**metrics(target, limited, active),
            matrix=multilabel_confusion_matrix(target, limited).tolist())
        matrix = multilabel_confusion_matrix(y,pred)
        assert np.all(matrix.sum((1,2)) == len(y))
        with (ROOT / f'models/{name}_history.csv').open() as f:
            history = [[float(r['loss']),float(r['val_loss'])] for r in csv.DictReader(f)]
        assert np.argmin(np.array(history)[:,1])+1 == ref['best_epoch']
        ok = (y==pred).all(1)
        exact.append(ok)
        multi = y.sum(1)>1
        report[name] = dict(**stats, history=history, matrix=matrix.tolist(),
            exact=int(ok.sum()), multi_exact=int(ok[multi].sum()),
            fallback=int((scores < [ref['thresholds'][l] for l in LABELS]).all(1).sum()),
            misses_only=int(((pred<=y).all(1)&~ok).sum()),
            extras_only=int(((pred>=y).all(1)&~ok).sum()))
        columns.append(pred)
        header.append(name)
    report['both_correct'] = int((exact[0]&exact[1]).sum())
    report['both_wrong'] = int((~exact[0]&~exact[1]).sum())
    (OUT/'stats.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    with (OUT/'predictions.csv').open('w',newline='',encoding='utf8') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for uid,*flags in zip(*columns):
            writer.writerow([uid]+[' '.join(np.array(LABELS)[a.astype(bool)]) for a in flags])
    print('Metrics match both saved evaluations.')


if __name__ == '__main__':
    main()
