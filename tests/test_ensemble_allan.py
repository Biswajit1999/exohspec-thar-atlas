"""Independent numerical checks for the overlapping paired statistics."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from ensemble_allan import moments, paired_steps  # noqa: E402


class EnsembleAllanTests(unittest.TestCase):
    def test_slope_and_cadence_gap(self):
        t = np.arange(12, dtype=float)
        y = np.column_stack((2 * t, -3 * t))
        da, db = paired_steps(t, y, y + 99, 3)
        np.testing.assert_allclose(da, np.tile([6., -9.], (7, 1)))
        np.testing.assert_allclose(da, db)
        t[6:] += 1
        da, _ = paired_steps(t, y, y + 99, 3)
        self.assertEqual(len(da), 2)

    def test_white_noise_and_exact_common_motion(self):
        rng = np.random.default_rng(20261227)
        t = np.arange(40000.)
        common = rng.normal(0, .02, (len(t), 2))
        a = common + rng.normal(0, .01, common.shape)
        b = common + rng.normal(0, .01, common.shape)
        for k in (1, 4, 16):
            da, db = paired_steps(t,a,b,k)
            m = moments(da,db)
            np.testing.assert_allclose(m["cross_covariance"], .02**2/k, rtol=.12)
            np.testing.assert_allclose(m["difference_variance"], 2*.01**2/k, rtol=.12)
        da, db = paired_steps(t, common, common, 8)
        m = moments(da,db)
        np.testing.assert_array_equal(m["difference_variance"], [0,0])
        np.testing.assert_array_equal(m["cross_covariance"], m["group_a_variance"])
