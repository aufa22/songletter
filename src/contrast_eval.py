"""Evaluate the experimental checkpoints against the frozen Attention baseline."""
import json
import numpy as np
from sklearn.preprocessing import MultiLabelBinarizer
from src.augment import generate, normalized
from src.contrast import make_pairs
from src.context_eval import predict
from src.data_loader import LABELS, ROOT, load_go_emotions
from src.evaluate import evaluate, metrics
from src.translation import IndonesianTranslator


def main():
    dataset = load_go_emotions()
    extra = generate(dataset)
    pairs = make_pairs(dataset, extra)
    train = {normalized(r['text']) for r in dataset['train']}
    train.update(normalized(t) for t, _ in extra)
    train.update(normalized(t) for pair in pairs for t, _ in pair)
    translator = IndonesianTranslator()
    rows = []
    for filename in ['contrast_test', 'context_test']:
        for line in (ROOT / f'config/{filename}.tsv').read_text(encoding='utf-8-sig').splitlines():
            tags, text = line.split('\t')
            translation = translator.translate(text)
            rows.append(dict(text=text, expected=tags.split(), translation=translation,
                             seen=normalized(translation) in train))
    y = MultiLabelBinarizer(classes=LABELS).fit_transform([r['expected'] for r in rows])
    groups = dict(requested=slice(0,7), previous=slice(7,12), additional=slice(12,32),
                  context=slice(32,None))
    summary = {}
    for name in ['bilstm','gru']:
        evaluate(name, dataset, 'contrast')
        for version in ['attention','contrast']:
            key = f'{name}_{version}'
            folder = ROOT / 'models' / ('' if version == 'attention' else version)
            flags, scores = predict(folder, name, [r['translation'] for r in rows])
            assert np.isfinite(scores).all()
            for row, mask, values in zip(rows, flags, scores):
                row[key] = dict(labels=np.array(LABELS)[mask].tolist(),
                                scores=dict(zip(LABELS, map(float, values))))
            summary[key] = {}
            for group, section in groups.items():
                correct = (flags[section] == y[section]).all(axis=1)
                stats = dict(**metrics(y[section], flags[section]), exact=int(correct.sum()),
                             total=len(correct), seen=sum(r['seen'] for r in rows[section]))
                if group == 'additional':
                    stats['both_correct'] = int(correct.reshape(-1,2).all(axis=1).sum())
                summary[key][group] = stats
    (ROOT / 'results/contrast/context.json').write_text(json.dumps(
        dict(summary=summary, rows=rows), indent=2, ensure_ascii=False), encoding='utf8')


if __name__ == '__main__':
    main()
