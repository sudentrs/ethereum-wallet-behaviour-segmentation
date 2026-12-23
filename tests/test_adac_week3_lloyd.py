import sys
import unittest
from pathlib import Path

import numpy as np
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from adac_week3_lloyd import draws, fit
from summarize_adac_week3_lloyd import match_references, describe


class Week3LloydTests(unittest.TestCase):
    def test_draw_order_matches_week3(self):
        for rep in (0,1,99):
            rng=np.random.default_rng(75000+rep)
            expected_boot=rng.integers(0,100,size=100)
            expected_train,expected_test=np.array_split(rng.permutation(100),2)
            boot,train,test=draws(100,rep)
            np.testing.assert_array_equal(boot,expected_boot)
            np.testing.assert_array_equal(train,expected_train)
            np.testing.assert_array_equal(test,expected_test)
            self.assertEqual(len(np.intersect1d(train,test)),0)

    def test_seeded_lloyd_model(self):
        z=np.random.default_rng(90).normal(size=(100,3))
        with threadpool_limits(limits=1):a,b=fit(z,3),fit(z,3)
        self.assertEqual(a.algorithm,'lloyd')
        self.assertEqual(a.n_init,10)
        self.assertEqual(adjusted_rand_score(a.labels_,b.labels_),1)

    def test_reference_matching_respects_label_permutation(self):
        mini=np.array([0,0,1,1,2,2]);full=np.array([2,2,0,0,1,1])
        counts,rows,cols=match_references(mini,full,3)
        self.assertEqual(dict(zip(rows,cols)),{0:2,1:0,2:1})
        self.assertEqual(int(counts[rows,cols].sum()),6)

    def test_undefined_scores_are_not_counted(self):
        out=describe([0.2,np.nan,0.8])
        self.assertEqual(out['n'],2)
        self.assertAlmostEqual(out['mean'],0.5)


if __name__=='__main__':unittest.main()
