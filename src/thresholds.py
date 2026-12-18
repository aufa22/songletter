"""Validation threshold search and web emotion selection."""

import numpy as np


def classify(probs, thresholds):
    selected = probs >= thresholds
    empty = ~selected.any(axis=1)
    selected[empty, probs[empty].argmax(axis=1)] = True
    return selected


def tune_thresholds(actual, probs):
    # Search one label at a time, including the top-score fallback in macro-F1.
    levels = np.full(probs.shape[1], 0.30)
    support = actual.sum(axis=0)

    def objective():
        pred = classify(probs, levels)
        hits = (actual * pred).sum(axis=0)
        return np.mean(2 * hits / np.maximum(support + pred.sum(axis=0), 1))

    best = objective()
    for _ in range(3):
        previous = levels.copy()
        for i in range(len(levels)):
            chosen = levels[i]
            for step in range(5, 91):
                levels[i] = step / 100
                score = objective()
                if score > best:
                    best, chosen = score, levels[i]
            levels[i] = chosen
        if np.array_equal(levels, previous):
            break
    return levels


def select_emotions(ranked, threshold):
    if isinstance(threshold, dict):
        labels = [label for label, score in ranked if score >= threshold[label]]
    else:
        labels = [label for label, score in ranked if score >= threshold]
    return labels or [label for label, _ in ranked[:1]]
