# Cross-half empirical emission-profile validation

## Question and rationale

Can a wing-bearing two-dimensional profile predict repeat observations better
than an elliptical Gaussian, and how sensitive is the detector-domain width
to aperture radius? This extends the earlier 108-feature temporal study rather
than replacing its Gaussian-fit metrics. The objective is to improve the
selection and modelling of reference features before wavelength calibration.

## Observational provenance and integrity

The private research archive contains 546 exposures (53 s each), 182 accepted
registered stack contributors (9,646 s integration), two 91-frame temporal
half-stacks, 5,000 capped emission candidates, 1,000 brightness-stratified
25 × 25 profile cutouts, and 30 sampled native epochs. ZIP CRC passed.
All 44 files present in the checksum manifest and Core ZIP matched their
listed byte sizes and SHA-256 digests; 13 manifest entries belong to material
not present in the Core archive and were not verified. The larger FITS archive
was not accessed for this analysis; it was subsequently reconstructed and
verified for the [full-frame repeatability study](REPEATABILITY_STUDY.md). The raw archive and coordinate-bearing tables are private.

## Methods

- Candidate isolation: nearest other listed candidate at least 12 pixels away.
  The candidate list is capped, so this is not a complete blend veto.
- Background: median in a 9–11 pixel-radius annulus; robust noise proxy
  1.4826 × MAD with a 1 ADU floor. Require central peak at least 100 ADU above
  background, peak/noise proxy at least 20, maximum pixel below 60,000 ADU,
  positive signed aperture flux, positive-definite moment covariance, and
  absolute centroid offsets below 2 pixels in both axes.
- Select a stack cohort satisfying these gates for both half images and both
  radii (5 and 7 pixels). Separately select a stricter native-epoch cohort
  requiring them at all 30 native epochs. The cohorts can overlap and differ in
  brightness and profile quality.
- On a radius-7 disk, fit either a rotated elliptical Gaussian or rotated
  elliptical Moffat profile with free amplitude, center, two scales, angle and
  (Moffat only) wing exponent. Bounded least squares uses three starting
  orientations and selects the converged fit with minimum training cost.
- Transfer the fitted shape to the other temporal half, allowing only a new
  linear amplitude and constant offset. Evaluate unweighted pixel RMSE
  divided by the target central-aperture peak; reverse the roles and average
  the two errors. This is shape transfer conditional on the selected cohort,
  not a blind wavelength or flux prediction, and quality screening used both
  halves. The extra Moffat parameter is evaluated out of training sample.
- Repeat with temporal half medians of *unregistered* native cutouts as an
  interpolation sensitivity check. These data overlap the same experiment, so
  this is not independent replication.
- For native temporal measurements, calculate signed background-subtracted
  second moments with both apertures. The equivalent Gaussian width is
  2.35482 × sqrt((variance_x + variance_y)/2); it is not a dispersion-axis
  line-spread-function FWHM. Compare per-feature temporal sample CVs.
- Normalize flux against the median relative flux of the opposite disjoint
  feature group. Compare raw and normalized sample CVs; this is a descriptive
  common-mode sensitivity check, not a causal lamp-stability measurement.
- Feature-resampling intervals are descriptive; shared instrumental effects
  and feature selection prevent interpreting them as independent experiment
  confidence intervals.

## Results

| Cohort / metric | Gaussian | Moffat | Paired comparison |
|---|---:|---:|---:|
| Registered temporal halves, stack-qualified (75) | 0.880% | 0.531% | 73/75 lower error; median paired reduction 39.01% |
| Registered halves, native-quality subset (24) | 2.099% | 1.768% | 22/24 lower error; median paired reduction 7.43% |
| Unregistered native temporal medians (same 24) | 2.328% | 2.124% | 21/24 lower error; median paired reduction 6.41% |

Errors are medians of peak-normalized held-out RMSE. The median of paired
relative reductions is not the relative reduction of median errors.
The strict cohort is entirely contained within the larger stack cohort.
The paired feature-resampling interval for the strict registered cohort is
5.34–10.66% (descriptive 2.5th–97.5th bootstrap percentiles).

| Native moment/flux metric (24 features) | Measured median |
|---|---:|
| Equivalent width, radius 5 px | 3.899 px |
| Equivalent width, radius 7 px | 4.378 px |
| Paired width increase | 12.47% |
| Temporal width CV, radius 5 px | 1.035% |
| Temporal width CV, radius 7 px | 2.547% |
| Width-CV rank Spearman correlation (radii 5 and 7) | 0.9783 |
| Raw flux CV | 2.406% |
| Disjoint normalized flux CV | 2.258% |

The larger aperture increases the equivalent moment width and its temporal
variability, yet the feature ranking stays similar. Disjoint normalization
gives only a modest median change in flux CV. Neither result establishes
a physical cause.

![Aggregate detector-domain validation figure](../results/profile-validation/profile_validation.png)

The machine-readable values are in
[summary.json](../results/profile-validation/summary.json). No absolute
detector geometry or native pixel values are exported.

## Interpretation and limitations

A repeated preference for Moffat profiles motivates wing-aware modelling,
but does not demonstrate that every feature is isolated, that the Moffat
function is the true instrumental profile, or that its transfer improvement
reduces wavelength errors. The profiles are two-dimensional emission spots
and may reflect blends, fibre illumination, pixel integration, registration,
background structure and optical aberration. Neither dark/bias nor flat
correction was applied; interpolation affects correlated noise and the
stack is not cosmic-ray clipped. The selected cohorts are small relative to
the 1,000 preserved cutouts; faint or contaminated features are preferentially
excluded. Width sensitivity to aperture means the measurement definition must
be stated when comparing results. This analysis is exploratory, not a
preregistered benchmark, and requires replication on a new run.

## Relationship to published research

- Murphy et al. (2007), [Selection of ThAr lines for wavelength calibration](https://doi.org/10.1111/j.1365-2966.2007.11768.x):
  use line quality and blending to inform calibration selection.
- Lovis & Pepe (2007), [A new list of thorium and argon spectral lines in the visible](https://arxiv.org/abs/astro-ph/0703412):
  reference line calibration is distinct from uncalibrated detector-profile screening.
- Redman, Nave & Sansonetti (2014), [Ritz wavelengths and optimized energy levels](https://doi.org/10.1088/0067-0049/211/1/4):
  the reference atomic wavelength scale is required for species matching.
- [Characterization of the ESPRESSO Line-Spread Function and Improvement of the Wavelength Calibration Accuracy](https://arxiv.org/abs/2404.05283):
  illustrates why non-Gaussian profiles matter for accurate high-dispersion
  wavelength calibration. The EXOhSPEC test uses uncalibrated 2D ThAr spots,
  not frequency-comb lines or independently calibrated wavelength residuals,
  so the reported percentages cannot be compared directly.

## Reproducibility and next steps

With authorized access to the unpacked private Core archive and NumPy,
SciPy, pandas and Matplotlib, execute:

```bash
python scripts/profile_validation.py /path/to/private/core results/profile-validation
python scripts/test_profile_validation.py
```

The synthetic checks recover known Gaussian and Moffat profiles and reject
a constant-background patch. They are numerical sanity checks, not scientific
validation of the real model. Next: independently trace orders with flats,
identify isolated thorium reference lines against NIST Ritz wavelengths,
fit held-out order dispersion, and evaluate centroid bias and resolution
using a dispersion-axis model and independent exposures. Compare results to
baseline and publish uncertainty and failure cases.

**Skills demonstrated:** scientific Python, nonlinear optimization, two-way
temporal holdout, detector-space photometry, moment covariance, model-selection
diagnostics, data integrity verification, and reproducible reporting.
