# Temporal ThAr profile study — December 2026

## Question
Are detector-space emission-profile widths and relative intensity stability reproducible within a long sequence of lamp exposures?

## Observational evidence
546 exposures of 53 s; 58,870 accepted elliptical Gaussian fits across 108 detector-feature candidates. 107 candidates pass a 90% frame-coverage gate. The analysis uses exported fit tables, not a new raw-image reduction.

| Diagnostic across eligible features | Median | Range |
|---|---:|---:|
| Per-feature median equivalent FWHM (pixel) | 3.7587 | 3.1919–6.2989 |
| Per-feature median ellipticity | 0.2962 | 0.0483–0.7048 |
| Temporal FWHM coefficient of variation | 1.679% | 0.263–5.496% |
| Common-flux-normalised temporal CV | 2.053% | 0.415–7.492% |

Split at frame index 273: Spearman correlation of per-feature median width between halves = 0.999393; correlation of normalised flux CV = 0.990625. These demonstrate within-sequence rank repeatability, not independent-run validation.

## Method
For each eligible feature compute median equivalent Gaussian FWHM, median ellipticity and sample standard deviation divided by mean FWHM. Divide each reference-relative flux by the median reference-relative flux of eligible features in its frame, then calculate per-feature sample CV. Repeat width median and normalised-flux CV separately in each half and correlate ranks.

## Interpretation
The persistent differences in profile width and intensity variability motivate calibration-line screening. Equivalent two-dimensional Gaussian widths are not dispersion-axis line widths or resolving power. Ellipticity does not identify blends. The normalisation shares features with the ensemble and is not independent photometry. Brightness selection, Gaussian model bias and common reference errors remain limitations.

No atomic identifications, wavelengths or radial-velocity precision are claimed. Raw FITS, exact detector geometry, timestamps, laboratory paths and individual coordinates are withheld under the repository data boundary. Only aggregate results are published; the private source tables are not publicly reproducible.

## Skills demonstrated
Emission-profile statistics, robust ensemble normalisation, split-sample validation, spectroscopic quality screening and distinction between detector-domain and wavelength-domain quantities.
