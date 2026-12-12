"""Leakage and row-order tests for the Week 1 experimental pipeline."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import MiniBatchKMeans
from threadpoolctl import threadpool_limits

from scripts.adac_week1_refit import MODEL, prepare_matrix, scale_training, split_indices, validate_indices
from scripts.audit_adac_week1 import pair_count_ari


class Week1RefitTests(unittest.TestCase):
    def test_pair_count_audit_has_hand_calculated_negative_ari(self):
        self.assertEqual(pair_count_ari([0,0,1,1],[0,1,0,1]),-.5)
        self.assertEqual(pair_count_ari([0,0,1,1],[9,9,8,8]),1.)

    def test_training_only_scaler_ignores_extreme_holdout(self):
        x = np.array([[0., 2.], [2., 4.], [4., 6.], [6., 8.], [1e9, -1e9]])
        scaler, train, heldout = scale_training(x, np.arange(4), np.array([4]))
        np.testing.assert_array_equal(scaler.center_, [3., 5.])
        np.testing.assert_array_equal(scaler.scale_, [3., 3.])
        np.testing.assert_array_equal(x[-1], [1e9, -1e9])
        np.testing.assert_allclose(train[:, 0], [-1., -1/3, 1/3, 1.])

    def test_invalid_indices_fail_before_fitting(self):
        for train, evaluation in [(np.array([0,1]),np.array([1,2])),
                                  (np.array([0,0]),np.array([2])),
                                  (np.array([-1,0]),np.array([2])),
                                  (np.array([0.,1.]),np.array([2]))]:
            with self.assertRaises(ValueError):
                validate_indices(train, evaluation, 4)

    def test_chunked_membership_check_preserves_feature_order(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            pd.DataFrame({'wallet':['0xAA','bb','CC'], 'total_tx':[3,0,7],
                          'activity_density':[.5,.25,1.]}).to_csv(p/'features.csv',index=False)
            pd.DataFrame({'wallet':['cc','aa','0xBB']}).to_csv(p/'cohort.csv',index=False)
            audit=prepare_matrix(p/'features.csv',p/'cohort.csv',p/'matrix.npy',chunksize=2,
                                 expected_features=['total_tx','activity_density'])
            np.testing.assert_allclose(np.load(p/'matrix.npy')[:,0],np.log1p([3,0,7]))
            self.assertTrue(audit['membership_equal'])

    def test_cross_chunk_duplicate_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            pd.DataFrame({'wallet':['a','b','a'],'total_tx':[1,2,3]}).to_csv(p/'features.csv',index=False)
            pd.DataFrame({'wallet':['a','b','c']}).to_csv(p/'cohort.csv',index=False)
            with self.assertRaisesRegex(ValueError,'cross-chunk'):
                prepare_matrix(p/'features.csv',p/'cohort.csv',p/'matrix.npy',chunksize=2,
                               expected_features=['total_tx'])

    def test_archived_holdout_mismatch_is_rejected(self):
        evaluation,_=split_indices(50100,70492)
        with self.assertRaisesRegex(ValueError,'archived'):
            split_indices(50100,70493,evaluation)

    def test_one_scaler_can_be_reused_across_k_without_changing_results(self):
        x=np.random.default_rng(1).normal(size=(160,3))
        train,ev=np.arange(130),np.arange(130,160)
        _,shared,heldout=scale_training(x,train,ev)
        with threadpool_limits(limits=1):
            for k in [2,3]:
                a=MiniBatchKMeans(n_clusters=k,**MODEL).fit(shared).predict(heldout)
                _,separate,other=scale_training(x,train,ev)
                b=MiniBatchKMeans(n_clusters=k,**MODEL).fit(separate).predict(other)
                np.testing.assert_array_equal(a,b)


if __name__=='__main__':
    unittest.main()
