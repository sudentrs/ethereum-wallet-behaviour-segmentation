import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from adac_stability_experiments import prediction_strength


class PredictionStrengthTests(unittest.TestCase):
    def test_perfect_agreement_with_permuted_labels(self):
        self.assertEqual(prediction_strength(np.array([0, 0, 1, 1]), np.array([1, 1, 0, 0]), 2), 1.0)

    def test_split_pairs_have_zero_strength(self):
        self.assertEqual(prediction_strength(np.array([0, 0, 1, 1]), np.array([0, 1, 0, 1]), 2), 0.0)

    def test_singleton_is_undefined(self):
        self.assertTrue(np.isnan(prediction_strength(np.array([0, 0, 1]), np.array([0, 0, 1]), 2)))
