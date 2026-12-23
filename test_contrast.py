import unittest
import numpy as np
import tensorflow as tf
from src.contrast import batches, contrastive_loss, pair_penalty, make_pairs
from src.augment import generate, normalized
from src.data_loader import load_go_emotions


class ContrastTest(unittest.TestCase):
    def test_loss(self):
        gold = tf.constant([[1., 1.], [1., 0.]])
        good = tf.constant([[.9, .9], [.9, .1]])
        bad = tf.reverse(good, axis=[0])
        flags = tf.ones(2)
        self.assertEqual(float(pair_penalty(gold, good, flags)[0]), 0.)
        self.assertGreater(float(pair_penalty(gold, bad, flags)[0]), 0.)
        self.assertGreater(float(pair_penalty(gold, tf.constant([[.1, .9], [.9, .1]]), flags)[0]), 0.)
        objective = contrastive_loss(lambda y, p: tf.zeros_like(y[:, 0]))
        # Validation and an odd-sized final batch cannot incur a pair penalty.
        np.testing.assert_array_equal(objective(tf.zeros((3,3)), tf.ones((3,2))), [0,0,0])

    def test_shuffle_preserves_pairs(self):
        data = batches(np.arange(513), np.zeros((513, 2), 'float32'), 120)
        for _ in range(2):
            found = []
            for x, y in data.as_numpy_iterator():
                np.testing.assert_array_equal(y[:, -1], x < 240)
                pairs = x[y[:, -1] == 1].reshape(-1, 2)
                np.testing.assert_array_equal(pairs[:, 1], pairs[:, 0] + 1)
                found.extend(x.tolist())
            self.assertEqual(sorted(found), list(range(513)))

    def test_unique(self):
        data = load_go_emotions()
        extra = generate(data)
        reserved = {normalized(r['text']) for split in data.values() for r in split}
        reserved.update(normalized(t) for t, _ in extra)
        pairs = make_pairs(data, extra)
        self.assertTrue(pairs)
        for a, b in pairs:
            self.assertNotEqual(set(a[1]), set(b[1]))
            for t, _ in (a, b):
                self.assertNotIn(normalized(t), reserved)
                reserved.add(normalized(t))
