"""Synthetic regression tests for the private-archive analysis pipeline."""
import tempfile
from pathlib import Path

import numpy as np

from full_frame_repeatability import (
    PATCH_X,
    PATCH_Y,
    detect,
    native_metrics,
    pair,
    read_primary_image,
    spatial_validation,
)


def test_primary_reader():
    # Minimal standard FITS primary HDU with unsigned scaling.
    def card(key, value):
        return f"{key:8s}= {value:>20s}".ljust(80)

    cards = [
        card("SIMPLE", "T"), card("BITPIX", "16"), card("NAXIS", "2"),
        card("NAXIS1", "3"), card("NAXIS2", "2"), card("BSCALE", "2"),
        card("BZERO", "100"), card("BLANK", "-32768"), "END".ljust(80),
    ]
    header = "".join(cards).encode("ascii").ljust(2880, b" ")
    values = np.array([[-2, 0, 3], [11, -32768, 5]], dtype=">i2")
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "primary.fits"
        file.write_bytes(header + values.tobytes().ljust(2880, b"\0"))
        result = read_primary_image(file)
        expected = np.array([[96, 100, 106], [122, np.nan, 110]])
        assert np.allclose(result, expected, equal_nan=True)


def test_matching():
    a = np.array([[10, 10], [20, 20], [50, 50]])
    b = np.array([[10, 11], [20, 20], [60, 60]])
    i, j, d = pair(a, b)
    assert i.tolist() == j.tolist() == [0, 1]
    assert np.allclose(d, [1, 0])
    assert len(pair(a + 37, b)[0]) == 0


def test_native_gate():
    profile = 500 + 5000 * np.exp(-(PATCH_X**2 + PATCH_Y**2) / (2 * 1.65**2))
    blank = np.full_like(profile, 500)
    bright = profile * 30
    flux, width, good = native_metrics(np.stack([profile, blank, bright]))
    assert good.tolist() == [True, False, False]
    assert flux[0] > 0
    assert 3.5 < width[0] < 4.0


def test_detection():
    rng = np.random.default_rng(13)
    y, x = np.mgrid[:256, :256]
    a = rng.normal(500, 2, x.shape)
    b = rng.normal(500, 2, x.shape)
    for xx, yy in [(100, 120), (155, 140)]:
        a += 500 * np.exp(-((x - xx)**2 + (y - yy)**2) / 5)
        b += 500 * np.exp(-((x - xx - 1)**2 + (y - yy)**2) / 5)
    (pa, sa), _ = detect(a, np.ones_like(a, dtype=bool))
    (pb, sb), _ = detect(b, np.ones_like(b, dtype=bool))
    aa = pa[sa >= 20]
    bb = pb[sb >= 20]
    i, _, d = pair(aa, bb)
    assert len(i) == 2 and np.all(d <= 1.5)


def test_spatial_holdout():
    rng = np.random.default_rng(29)
    xy = np.vstack([np.column_stack((x + rng.uniform(.02, .23, 6),
                                    y + rng.uniform(.02, .23, 6)))
                    for x in np.arange(4) / 4 for y in np.arange(4) / 4])
    width = 3 + .5 * xy[:, 0] - .2 * xy[:, 1]
    result = spatial_validation(xy, width)
    assert result["eligible_heldout_regions"] == 16
    assert result["heldout_features"] == 96
    assert result["constant_rmse_px"] > .05
    assert result["plane_rmse_px"] < 1e-10


if __name__ == "__main__":
    test_primary_reader()
    test_matching()
    test_native_gate()
    test_detection()
    test_spatial_holdout()
    print("5 synthetic regression checks passed")
