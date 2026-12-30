# Thorium-Argon Spectral Lines

[![Scientific report](https://img.shields.io/badge/live-scientific_report-102f52)](https://biswajit1999.github.io/exohspec-thar-atlas/)
[![Publish scientific report](https://github.com/Biswajit1999/exohspec-thar-atlas/actions/workflows/pages.yml/badge.svg)](https://github.com/Biswajit1999/exohspec-thar-atlas/actions/workflows/pages.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-1e5e91)
[![MIT License](https://img.shields.io/badge/license-MIT-c56820)](LICENSE)

A scientific introduction to the thorium-argon hollow-cathode spectrum, using
four privacy-reviewed FITS exposures recorded during practical work on the
EXOhSPEC project.

**[Read the illustrated report](https://biswajit1999.github.io/exohspec-thar-atlas/)**

![Measured Th-Ar spectral format with provisional dispersion and cross-dispersion directions](web/assets/detector-orientation.png)

## Introduction

This project began after recording thorium-argon lamp spectra with exposure
times of 30, 60, 120, and 180 seconds. The dense field of bright features led
to several questions: what produces these lines, which transitions belong to
thorium or argon, why are some much brighter than others, and why is this source
important in astronomical spectroscopy?

A Th-Ar lamp is an emission source. An electrical discharge in low-pressure
argon creates ions and energetic electrons. Argon ions bombard the
thorium-bearing cathode, releasing thorium atoms by sputtering. Excited neutral
and ionized atoms then emit photons at discrete energies. These appear as
narrow bright lines rather than the dark deficits seen in absorption spectra.

Thorium supplies a dense forest of lines across the optical spectrum. Argon
sustains the discharge and contributes its own lines, including several strong
red and near-infrared features. The combination provides many reference
wavelengths for mapping detector position onto physical wavelength.

## Thorium and argon reference lines

![Selected NIST thorium and argon reference lines from the violet-blue to red wavelength regions](web/assets/thar-visible-reference-lines.png)

The reference guide separates **Th I and Th II** from **Ar I and Ar II**.
Roman numeral I means a neutral atom and II means a singly ionized atom. The
left side is the shorter-wavelength violet/blue region; wavelength increases
toward the red side on the right.

The selected wavelengths come from the NIST Atomic Spectra Database. Strengths
are normalized separately within the thorium and argon panels, so their heights
show prominent reference features but do not predict their brightness in this
particular lamp exposure. Lamp current, pressure, optical throughput, detector
sensitivity, and saturation all affect measured intensity.

The supplied FITS frames do not contain a validated wavelength solution.
Therefore, the NIST species names are shown in a separate reference plot and
are not attached to individual detector spots. That distinction prevents an
uncalibrated bright feature from being incorrectly called thorium or argon.

## Lines marked in the 120-second FITS frame

![Selected measured emission-feature candidates labelled L01 to L24](web/assets/measured-line-candidates-120s.png)

Python detects and marks 24 strong, spatially separated features in the
120-second frame. The labels L01–L24 are stable detector-feature identifiers,
not atomic names. Their normalized positions and relative peak signals are
published in
[the measured-candidate table](data/derived/measured-line-candidates-120s.csv).
Assigning a wavelength and a Th I, Th II, Ar I, or Ar II identity requires an
order trace and a matched dispersion solution.

![Measured format with both possible blue-to-red wavelength directions](web/assets/measured-blue-red-status.png)

The detector establishes the axis along which wavelength changes, but not
which end is blue or red. The FITS header contains no wavelength calibration,
so the two mirror directions remain possible. A known line/order match chooses
the correct sense; after that, the NIST reference wavelengths above can be
fitted to detector centroids.

## What was measured from the four FITS images

The Python analysis reads the two-dimensional FITS arrays, applies FITS scaling,
estimates the detector background, counts bright and near-ceiling pixels,
compares integrated response, measures translational registration, constructs
an HDR signal-rate image, finds candidate features, and extracts representative
detector-space profiles.

| Exposure | Median background | Robust sigma | Bright pixels | Pixels >= 60,000 ADU | Signal / 30 s |
|---:|---:|---:|---:|---:|---:|
| 30 s | 502 ADU | 2.965 ADU | 6,267 | 1 | 1.00000 |
| 60 s | 504 ADU | 4.448 ADU | 10,906 | 15 | 1.97961 |
| 120 s | 505 ADU | 4.448 ADU | 17,998 | 75 | 4.01202 |
| 180 s | 508 ADU | 4.448 ADU | 26,132 | 121 | 5.84104 |

The common unsaturated response gives **R² = 0.999276**, with a maximum
fractional residual of **1.994%**. The largest estimated translation relative
to the 120-second frame is **0.071 native pixel** under the stated
translation-only model. The 120-second exposure is the clearest single-frame
compromise in this sequence; the shorter frame protects strong cores and the
longer frame reveals more faint structure.

## Exposure-ladder trade-off

Relative to 120 s, the measured 180 s frame has 45.2% more bright pixels but 61.3% more pixels at or above 60,000 ADU. Its integrated signal is 45.6% higher rather than the ideal 50% increase. These descriptive ratios support investigating exposure ladders; they do not establish detector nonlinearity or saturation onset independently.

**Skills demonstrated:** FITS detector analysis, background estimation, registration, exposure-response diagnostics, subpixel centroiding and separation of measured from simulated calibration evidence.

## Controlled centroid injection–recovery

The v0.3 analysis tests that exposure-ladder rationale rather than
leaving it qualitative. A seeded detector simulation injects known sub-pixel
centroids for the 24 published feature strengths 1,000 times each and compares
four estimators on identical realizations.

| Strength band | Fixed 180 s RMSE | Pixelwise HDR RMSE | Change |
|---|---:|---:|---:|
| All 24 features | 0.008338 px | 0.004675 px | 43.9% lower |
| 7 strong features | 0.012954 px | 0.002086 px | 83.9% lower |
| 12 faint features | 0.005834 px | 0.005834 px | unchanged |

The predeclared strong-feature null is rejected and the faint-feature guardrail
passes. This is a **synthetic detector-domain validation**, not a measured
wavelength solution or an estimate of EXOhSPEC radial-velocity precision. Read
the [study design and limitations](docs/CENTROID_RECOVERY_STUDY.md), the
[claims register](docs/CLAIMS.md), and the
[machine-readable results](results/centroid-recovery/report.json).

![Python-derived detector-space profiles with a wavelength parameter shown above the measured detector coordinate](web/assets/representative-profiles.png)

The large peaks and smaller fluctuations in these profiles come from the FITS
data. Their lower axis is normalized detector position. The upper axis names
the corresponding wavelength parameter λ(x,m), but numerical wavelengths are
not invented where no calibrated pixel-to-wavelength mapping is available.

## Time-resolved emission-profile characterisation

A separate long-sequence experiment provides 58,870 accepted profile fits from 546 lamp exposures. Among 107 high-coverage features, median equivalent Gaussian FWHM is 3.759 pixels and median temporal width CV is 1.679%. Median ensemble-normalised flux CV is 2.053%. Feature width and flux-variability rankings repeat between the two temporal halves (Spearman rho 0.9994 and 0.9906 respectively).

These detector-domain results motivate calibration-feature screening, but do not establish atomic identities, resolving power or independent-run repeatability. See the [temporal profile study](docs/TEMPORAL_PROFILE_STUDY.md) for methods and limitations.

The [disjoint-feature Allan study](docs/ENSEMBLE_ALLAN_STUDY.md) compares
motion measured by two disjoint feature sets in the later 273 epochs.
At 16.02 min the Y detector Allan amplitude is **0.02374 px**, versus
**0.00175 px** for the difference between groups. Both groups track most of the
same time variability. The numeric tests and aggregate outputs are public.
The measurement export remains private under the repository data policy.
[Open the stability figure and averaging-time explorer](https://biswajit1999.github.io/exohspec-thar-atlas/#ensemble-allan).


## Cross-half emission-profile validation

A new Core-archive study compares elliptical Gaussian and Moffat profiles
using two-way temporal-half holdout. Among 75 stack-qualified features,
Moffat reduces median paired held-out shape error by **39.01%** and wins for
73/75 features. The stricter 24-feature native-quality subset shows 7.43%
median improvement in registered halves; unregistered native half-medians
show 6.41% improvement, with 21/24 wins. Native equivalent moment widths
increase by a median 12.47% when aperture radius increases from 5 to 7 px.

These are detector-space, selection-conditioned shape diagnostics, not a
validated wavelength solution or improvement in RV precision. The study
includes methods, synthetic checks, aggregate figures, and limitations.
See the [profile validation study](docs/PROFILE_VALIDATION_STUDY.md) and
[aggregate results](results/profile-validation/summary.json).

![Cross-half model comparison and native aperture sensitivity](results/profile-validation/profile_validation.png)

## Full-frame repeatability and native-quality screening

The reconstructed private FITS archive enables a full-frame cross-half
census of two 91-exposure stacks and validation against eight native
snapshots. At local contrast 40, **2,057/2,086 (98.61%)** positive candidates
recur, but 609/658 (92.55%) negative features also recur. Repetition alone
is not an atomic-line identification or calibration-quality guarantee.
At contrast 8, 50,204 mutual matches yield 18,352 isolated candidates;
136 pass the strict native shape gate in all eight snapshots.

For this selected cohort, median width CV is **1.06%** and median aperture
flux CV is **1.80%**. A spatially blocked validation finds a position-only
linear width model worse than a constant baseline (0.336 versus 0.302 px
RMSE). The study documents this negative result rather than recommending
an unsupported correction.

The purpose is to establish a reproducible candidate-quality workflow for
future wavelength calibration, using robust statistics, native photometry,
control experiments and held-out spatial validation. See the
[full-frame study](docs/REPEATABILITY_STUDY.md),
[aggregate results](results/full-frame-repeatability/summary.json) and
[spatial validation figure](results/full-frame-repeatability/spatial_validation.png).

![Full-frame repeatability and native validation](results/full-frame-repeatability/repeatability.png)

## Scientific importance and applications

Thorium-argon spectra are used for:

- absolute wavelength calibration of spectrographs;
- monitoring movement and drift of the spectral format;
- supporting radial-velocity measurements;
- checking order tracing, extraction, focus, and line shape;
- providing absolute anchors alongside Fabry-Pérot etalons or frequency combs.

In exoplanet work the lamp does not detect a planet directly. It establishes the
wavelength coordinate needed before a small stellar Doppler shift or planetary
atmospheric signal can be interpreted.

## Project files

- [Interactive report](https://biswajit1999.github.io/exohspec-thar-atlas/)
- [Technical report](report/technical-report.md)
- [PDF report](output/pdf/exohspec-thar-detector-study.pdf)
- [NIST reference-line subset](data/derived/nist-visible-reference-lines.csv)
- [Measured 120 s feature table](data/derived/measured-line-candidates-120s.csv)
- [Analysis methodology](docs/methodology.md)
- [Centroid injection–recovery study](docs/CENTROID_RECOVERY_STUDY.md)
- [Claims register](docs/CLAIMS.md)
- [Limitations](docs/LIMITATIONS.md)
- [`src/exohspec_thar`](src/exohspec_thar): FITS and numerical analysis
- [`scripts`](scripts): analysis, plotting, and report builders
- [`tests`](tests): numerical and privacy-contract tests

## Reproduce the analysis

```bash
python -m pip install -e ".[dev,reference]"
python scripts/build_products.py ThAr_30sec.fit ThAr_60sec.fit \
  ThAr_120sec.fit ThAr_180sec.fit --output-root .
python scripts/build_science_report.py ThAr_30sec.fit ThAr_60sec.fit \
  ThAr_120sec.fit ThAr_180sec.fit --output-root .
python scripts/build_reference_line_guide.py
python scripts/build_explanatory_figures.py
python scripts/build_pdf_report.py
python scripts/run_centroid_recovery.py
pytest
```

Run `python scripts/build_reference_line_guide.py --refresh` to refresh the
selected visible-range reference wavelengths from NIST ASD.

## Data boundary

The public repository includes normalized coordinates, aggregate measurements,
reference wavelengths, analysis code, and display-ready derivatives. Raw FITS
files, full headers, exact detector geometry, serial information, optical
prescriptions, and laboratory layout are intentionally excluded. The two lamp
illustrations are clearly marked conceptual images and are not measured data.

## Acknowledgements

During practical laboratory work on the EXOhSPEC project, **Biswajit Jana**
recorded several thorium-argon spectra and became interested in what the bright
lines represent, how they are produced, and why they are useful. That curiosity
led to this analysis and educational report. The author gratefully acknowledges
**Prof. Hugh Jones** for supervision of the EXOhSPEC work and **Prof. Bill
Martin** for guidance and supervision during the optics laboratory work at the
University of Hertfordshire.

## Citation and sources

Citation metadata are provided in [CITATION.cff](CITATION.cff). Atomic
wavelengths are sourced from the
[NIST Atomic Spectra Database](https://physics.nist.gov/asd) and NIST SRD 161.
Code and original explanatory text are released under the MIT License.
