# Full-frame ThAr candidate repeatability

## Question

How many detector-space emission candidates recur in distinct temporal
half-stacks, and which candidates also have reliable profiles in native
exposures? This is a detector-domain quality assessment, not a wavelength
calibration or atomic line list.

## Observational data and integrity

The private archive contains two 91-exposure half-stacks derived from the
182 registered stack contributors, one master, a variance map, a valid
exposure count map and eight representative unregistered FITS snapshots
sampled throughout the experiment. The full archive was reconstructed from
six ordered byte-range parts and matched the supplied SHA-256; the ZIP integrity
test passed and all 13 FITS files matched the original Core archive's
checksum manifest. The narrow primary-image FITS reader independently
reproduced the 1,000 exported cutouts from each half-stack to numerical
tolerance. Raw images, headers and native coordinates are not distributed.

## Methods

1. A candidate's central 25-pixel neighbourhood must be finite and pass
   the coverage gate (at least 95% of the maximum valid count). Exclude the
   outer 64 pixels to retain room for offset controls and native cutouts.
2. Apply a difference of Gaussian filters (standard deviations 1.2 and 4.0
   pixels) separately to each half-stack. Normalize the filtered signal
   within 256-pixel tiles using the median and 1.4826 times MAD. This is
   a *local contrast score*, not an absolute photon-noise S/N.
3. Find local maxima with a 9-pixel square maximum filter and evaluate
   thresholds 5, 8, 12, 20 and 40. Match within 1.5 pixels using mutual
   nearest neighbours. Count both directions, not merely the best half.
4. Repeat using negative filtered contrast and four fixed position shifts.
   These are diagnostics of persistent structure and chance alignment, not
   calibrated false-discovery-rate estimators. Negative features include
   filter ringing and optical/background structure.
5. At fixed contrast threshold 8, take matched candidates whose second
   nearest detected peak is at least 12 pixels away in each half. Assess
   all eight native snapshots using 25-by-25 cutouts. Subtract the median
   in a radius-9–11 annulus; use signed aperture flux and moments within
   radius 5. Require central peak at least 100 ADU above background and
   20 times robust annulus-noise proxy, positive flux, positive-definite
   moment covariance, absolute centroid offsets below 2 pixels in each
   axis, equivalent moment width between 2 and 8 pixels, and maximum
   patch signal below 60,000 ADU. The width is a detector-domain equivalent
   Gaussian moment width, not dispersion-axis resolving power.
6. Retain a fixed complete cohort passing the native gate at all eight
   snapshots. Calculate sample CVs across those epochs. No per-feature
   coordinates, raw pixel values or individual fluxes are exported.
7. Within that fixed isolation cohort, report the all-snapshot gate yield
   for nested joint-contrast thresholds. The gate is unchanged; this is
   exploratory threshold sensitivity, not an independent optimisation.
8. Compare a constant training mean with a linear plane in normalized
   detector position for predicting the per-feature native median width.
   Hold out each 4-by-4 region with at least five selected features;
   require at least 30 training features and full design rank. Pool squared
   errors across the eligible held-out features before calculating RMSE.
   Coarse bins with fewer than five features have no displayed width.

## Results

| Local contrast threshold | Half A | Half B | Mutual matches | Half A matched | Median offset matches |
|---:|---:|---:|---:|---:|---:|
| 5 | 143,887 | 143,549 | 111,215 | 77.29% | 3,367.5 |
| 8 | 62,818 | 62,215 | 50,204 | 79.92% | 633.5 |
| 12 | 26,048 | 25,827 | 22,161 | 85.08% | 92 |
| 20 | 5,638 | 5,617 | 5,046 | 89.50% | 6.5 |
| 40 | 2,086 | 2,086 | 2,057 | 98.61% | 1 |

At threshold 40, **609 of 658 negative candidates (92.55%)** also
recurred. This directly demonstrates why cross-half agreement alone
is not a sufficient emission-line quality criterion.

Of 50,204 moderate-threshold matches, 18,352 met the isolation criterion.
Only 136 passed the native gate in every one of eight exposures (0.74%
of isolated matches). The complete cohort's median equivalent moment
width was 3.976 px. Its median sample CV was 1.058% for width and 1.805%
for signed aperture flux; across-feature 16th–84th percentile ranges
were 0.375–2.066% and 0.780–3.088%, respectively. These are descriptive
distributions, not measurement confidence intervals.

All 136 complete-cohort features also survived threshold 40; this gives
136/1,146 (11.87%) within the original isolation gate at that contrast,
but does not imply that all other candidates identify blending or
detector defects. The gate also rejects weak, displaced or out-of-range
profiles, and is deliberately restrictive.

Spatial prediction failed to improve on a constant baseline: six regions
and 132 held-out features gave pooled RMSE of 0.302 px (constant) versus
0.336 px (plane), an 11.40% increase. The selected sample is spatially
concentrated; the result does not rule out more complex optical models.
It argues against deploying this simple position-only correction.

![Spatial holdout and quality yield](../results/full-frame-repeatability/spatial_validation.png)

![Full-frame repeatability results](../results/full-frame-repeatability/repeatability.png)

[Machine-readable aggregate results](../results/full-frame-repeatability/summary.json).

## Interpretation and limitations

The half-stacks use different frame groups but share the instrument, detector,
registration procedure and observing run. Persistent hot pixels, blends and
other detector structure can repeat. Negative controls therefore are not
independent blank-sky noise, and fixed position offsets are not a randomised
null. Neither apparent cross-half agreement nor native shape screening proves
atomic identity or guarantees an unblended spectral line. The native sample is
only eight snapshots, not all 546 frames; some snapshots may contribute to
the half-stacks. No dark, bias or flat correction was available in the
archive. Tiling, filter bandwidths, aperture definitions and centre tolerances
are explicit analysis choices. A prospectively designed independent run and
wavelength solution are needed for calibration claims. Reported CVs apply
only to the complete selected cohort.

This study complements the [cross-half shape model comparison](PROFILE_VALIDATION_STUDY.md).

## Reproduction

With authorized private access to the unpacked archives and the project's
NumPy, SciPy and Matplotlib dependencies:

```bash
python scripts/full_frame_repeatability.py /path/to/fits results/full-frame-repeatability --core /path/to/core
python scripts/test_full_frame_repeatability.py
```

The deterministic synthetic fixtures check FITS scaling and blank handling,
mutual matching, native shape screening and detection of shifted injection
profiles. A fifth fixture verifies spatially blocked recovery of a known synthetic plane.
The same five checks run in the repository's standard CI suite.

**Skills demonstrated:** full-frame FITS analysis, multiscale matched-feature
detection, robust local background statistics, disjoint temporal validation, spatially blocked cross-validation,
control experiments, native-frame photometry, uncertainty-aware reporting and
reproducible scientific software.
