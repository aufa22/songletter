"""Paired English augmentations and a margin loss on multilabel scores."""
from itertools import product
import random
import numpy as np
import tensorflow as tf
from src.augment import normalized

MARGIN = 0.5
STRENGTH = 0.35


def candidates():
    for subject, pronoun in [('my husband','he'), ('my wife','she'), ('my fiance','he'),
                             ('my partner','they'), ('her','she'), ('him','he')]:
        for start, join, verb in product(
                ['I love', 'I really love', 'I still love', 'I adore'],
                [', ', ' and '], ['betrayed me', 'lied to me', 'cheated on me',
                                  'let me down', 'hurt me', 'broke my heart']):
            stem = f'{start} {subject}{join}{pronoun}'
            yield (f'{stem} {verb}', ['love','sadness']), (f'{stem} never {verb}', ['love'])
    for subject, action, ending in product(
            ['He', 'She', 'My best friend', 'My mother', 'My sister', 'My dad'],
            ['supported me', 'listened to me', 'believed in me', 'was there for me',
             'made me feel loved', 'cared about me', 'helped me'],
            ['when I needed help', 'during my exams', 'when I was alone', 'when it mattered']):
        yield (f'{subject} always {action} {ending}', ['joy']), (
            f'{subject} never {action} {ending}', ['sadness'])
    for scene, word, neg in product(
            ['about the trip', 'at school', 'around them', 'at home', 'before my exams',
             'when I speak', 'on the train', 'about tomorrow', 'these days'],
            ['afraid', 'scared', 'nervous', 'worried', 'angry', 'upset', 'sad', 'lonely',
             'happy', 'excited', 'disappointed', 'anxious'], ['not', 'no longer', 'never']):
        label = ('fear' if word in ['afraid','scared','nervous','worried','anxious'] else
                 'anger' if word == 'angry' else 'joy' if word in ['happy','excited'] else 'sadness')
        stem = {'not':'I am', 'no longer':'I feel', 'never':'I was'}[neg]
        yield (f'{stem} {word} {scene}', [label]), (
            f'{stem} {neg} {word} {scene}', ['sadness' if label == 'joy' else 'neutral'])
    for item, verb, adj in product(
            ['test score','final grade','exam result','work','presentation','report','performance',
             'math grade','interview','project','assignment','essay','score','progress'],
            ['is','was'], ['satisfactory','good enough','great','satisfying','impressive']):
        stem = f'My {item} {verb}'
        yield (f'{stem} {adj}', ['joy']), (f'{stem} not {adj}', ['sadness'])
    for scene, word in product(
            ['my friends','my classmates','my team','everyone','my colleagues','this place'],
            ['graduating','moving away','leaving school','starting college','my new job']):
        stem = f'I am happy about {word} but'
        yield (f'{stem} sad to leave {scene}', ['joy','sadness']), (
            f'{stem} not sad to leave {scene}', ['joy'])


def make_pairs(dataset, extra):
    seen = {normalized(r['text']) for split in dataset.values() for r in split}
    seen.update(normalized(text) for text, _ in extra)
    pairs = list(candidates())
    random.Random(42).shuffle(pairs)
    kept = []
    for pair in pairs:
        keys = {normalized(t) for t, _ in pair}
        if len(keys) == 2 and not seen.intersection(keys):
            kept.append(pair)
            seen.update(keys)
    return kept


def batches(x, y, pair_count):
    # Matched pairs come first. Shuffle blocks, never their individual members.
    flags = (np.arange(len(x)) < 2 * pair_count).astype('float32')
    targets = np.column_stack((y, flags))
    ds = tf.data.Dataset.from_tensor_slices((x, targets))
    end = len(x) - len(x) % 2
    blocks = ds.take(end).batch(2).shuffle(end // 2, seed=42)
    return blocks.unbatch().concatenate(ds.skip(end)).batch(256).prefetch(1)


def pair_penalty(actual, predicted, flags):
    # Penalize reversed or insufficient separation only on changed labels.
    # For shared positive emotions enforce consistency, with BCE anchoring both.
    n = tf.shape(actual)[0] // 2 * 2
    delta = actual[:n:2] - actual[1:n:2]
    gap = predicted[:n:2] - predicted[1:n:2]
    rank = tf.abs(delta) * tf.square(tf.nn.relu(MARGIN - delta * gap))
    shared = actual[:n:2] * actual[1:n:2] * tf.square(gap)
    return tf.reduce_sum(rank + shared, axis=1) * flags[:n:2]


def contrastive_loss(bce):
    def objective(target, predicted):
        actual = target[:, :-1]
        penalty = pair_penalty(actual, predicted, target[:, -1])
        cost = tf.repeat(penalty, 2)
        return bce(actual, predicted) + STRENGTH * tf.pad(cost, [[0, tf.size(actual[:, 0])-tf.size(cost)]])
    return objective
