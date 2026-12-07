import unittest

import numpy as np

from scripts.adac_leakage_free_refit import fit_predict


class LeakageFreeRefitTests(unittest.TestCase):
    def test_overlap_is_rejected(self):
        x = np.arange(40, dtype=float).reshape(20, 2)
        with self.assertRaisesRegex(ValueError, 'leaked'):
            fit_predict(x, np.arange(10), np.arange(9, 12), 2, 492)

    def test_holdout_extreme_does_not_change_other_predictions(self):
        rng = np.random.default_rng(21)
        x = rng.normal(size=(100, 3))
        train = np.arange(80)
        heldout = np.arange(80, 100)
        original = fit_predict(x, train, heldout, 3, 492)
        changed = x.copy()
        changed[80] = 1e9
        updated = fit_predict(changed, train, heldout, 3, 492)
        np.testing.assert_array_equal(original[1:], updated[1:])


if __name__ == '__main__':
    unittest.main()
