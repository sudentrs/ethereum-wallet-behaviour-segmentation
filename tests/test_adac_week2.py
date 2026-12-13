"""Analytical likelihood, model-selection and leakage checks for Week 2."""
import unittest
import numpy as np
from scipy.stats import multivariate_normal
from scipy.special import logsumexp
from scripts.adac_week2_gmm import parameter_count,choose_winners,make_indices
from scripts.audit_adac_week2 import direct_mixture_scores
from scripts.summarize_adac_week2 import affine_support

class Week2Tests(unittest.TestCase):
    def test_parameter_counts_include_means_weights_and_covariances(self):
        self.assertEqual(parameter_count(2,3,'full'),19)
        self.assertEqual(parameter_count(2,3,'tied'),13)
        self.assertEqual(parameter_count(2,3,'diag'),13)
        self.assertEqual(parameter_count(2,3,'spherical'),9)

    def test_direct_density_matches_scipy_reference_for_all_four_families(self):
        x=np.array([[-3.,1.],[0.,0.],[3.,2.]])
        weights=np.array([.3,.7]);means=np.array([[-1.,.5],[2.,1.]])
        examples={'full':np.array([[[2.,.3],[.3,1.]],[[1.,-.2],[-.2,3.]]]),
                  'tied':np.array([[2.,.3],[.3,1.]]),'diag':np.array([[2.,1.],[1.,3.]]),'spherical':np.array([2.,3.])}
        for kind,cov in examples.items():
            with self.subTest(kind=kind):
                mats=[cov[j] if kind=='full' else cov if kind=='tied' else np.diag(cov[j]) if kind=='diag' else np.eye(2)*cov[j] for j in range(2)]
                components=np.column_stack([multivariate_normal.logpdf(x,mean=means[j],cov=mats[j])+np.log(weights[j]) for j in range(2)])
                scores,labels,effective=direct_mixture_scores(x,weights,means,cov,kind)
                np.testing.assert_allclose(scores,logsumexp(components,axis=1),rtol=1e-13,atol=1e-13)
                np.testing.assert_array_equal(labels,components.argmax(axis=1))
                self.assertAlmostEqual(effective.sum(),len(x))

    def test_non_positive_definite_covariance_fails(self):
        with self.assertRaises(np.linalg.LinAlgError):
            direct_mixture_scores(np.zeros((3,2)),np.ones(1),np.zeros((1,2)),np.array([[[1.,2.],[2.,1.]]]),'full')

    def test_selection_uses_lower_bic_without_forcing_k3(self):
        base=dict(phase='grid',sample=0,reg_covar=1e-5,status='ok',covariance='full')
        rows=[dict(base,id='k3',k=3,bic=10.,converged=True),dict(base,id='k5',k=5,bic=-10.,converged=True),
              dict(base,id='unconverged',k=10,bic=-20.,converged=False)]
        selected=choose_winners(rows)[0]
        self.assertEqual(selected['k'],5)
        self.assertEqual(selected['finite_minimum_id'],'unconverged')
        self.assertFalse(selected['finite_minimum_converged'])

    def test_shared_evaluation_excludes_every_training_sample(self):
        samples,ev=make_indices(500,size=80,evaluation_size=40)
        for train in samples:
            self.assertEqual(len(np.unique(train)),80)
            self.assertEqual(np.intersect1d(train,ev).size,0)
        again,other=make_indices(500,size=80,evaluation_size=40)
        np.testing.assert_array_equal(ev,other)

    def test_full_pooled_rank_can_hide_an_affine_subset(self):
        x=np.random.default_rng(8).normal(size=(40,16))
        x[:,13]=x[:,10]-x[:,11]
        x[:39,12]=x[:39,10]+x[:39,11]-1
        x[39,12]=x[39,10]+x[39,11]
        observed=affine_support(x)
        self.assertEqual(observed['on_direction_plane'],39)
        self.assertEqual(observed['direction_score_zero'],1)
        kept=x[:,[i for i in range(16) if i!=13]]
        self.assertEqual(np.linalg.matrix_rank(kept-kept.mean(axis=0)),15)
        self.assertEqual(np.linalg.matrix_rank(kept[:39]-kept[:39].mean(axis=0)),14)

if __name__=='__main__':unittest.main()
