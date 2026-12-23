import sys
import unittest
from pathlib import Path

import numpy as np
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from adac_lloyd_refit import fit
from adac_week1_refit import index_hash, scale_training


class LloydTests(unittest.TestCase):
    def test_identical_sample_seed_reconstructs_ordered_indices(self):
        pool = np.arange(500, dtype=int)
        first = np.random.default_rng(80492).choice(pool, 100, replace=False)
        second = np.random.default_rng(80492).choice(pool, 100, replace=False)
        self.assertEqual(index_hash(first), index_hash(second))

    def test_holdout_does_not_change_training_or_scaler(self):
        x = np.random.default_rng(2).normal(size=(100, 4))
        training, evaluation = np.arange(80), np.arange(80, 100)
        scaler, train, _ = scale_training(x, training, evaluation)
        x[evaluation] += 1e6
        changed, train2, _ = scale_training(x, training, evaluation)
        np.testing.assert_allclose(scaler.center_, changed.center_)
        np.testing.assert_allclose(train, train2)

    def test_lloyd_model_repeats_for_same_seed(self):
        x = np.random.default_rng(4).normal(size=(100, 4))
        with threadpool_limits(limits=1):
            a, b = fit(x, 492), fit(x, 492)
        self.assertEqual(a.algorithm, 'lloyd')
        self.assertGreaterEqual(a.n_init, 10)
        self.assertEqual(adjusted_rand_score(a.labels_, b.labels_), 1)


if __name__ == '__main__':
    unittest.main()
