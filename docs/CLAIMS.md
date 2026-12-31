# Claims register

| Claim | Evidence | Scope | Excluded interpretation |
|---|---|---|---|
| The measured exposure sequence is close to proportional on a common unsaturated mask. | `report/data/science-metrics.json`: R² = 0.999276; maximum fractional residual = 0.01994. | Four frames under one acquisition sequence. | A full detector-linearity calibration. |
| Global translations are at most 0.071 pixel under the implemented estimator. | Phase-correlation result in `report/data/science-metrics.json`. | Translation-only comparison after block averaging. | A complete stability or uncertainty budget. |
| Pixelwise HDR reduces strong-feature centroid RMSE by 83.9% in the controlled study. | 7,000 strong-feature injections in `results/centroid-recovery/report.json`. | Seeded isolated-Gaussian detector simulation using published relative strengths. | Measured EXOhSPEC wavelength or radial-velocity precision. |
| Pixelwise HDR does not degrade the faint-feature result in this study. | HDR/fixed-180 faint-feature RMSE ratio = 1.000 across 12,000 injections. | The committed forward model and thresholds. | General performance for arbitrary lamps, detectors, blends, or backgrounds. |
| L01–L24 are reproducible detector-feature identifiers. | `data/derived/measured-line-candidates-120s.csv`. | Public normalized detector coordinates. | Atomic identifications or wavelengths. |
| Profile shape predictions favour Moffat in the stack-qualified cohort. | `results/profile-validation/summary.json`: median paired improvement 39.01%; 73/75 wins. | Within-run temporal half holdout; selected cohort. | Absolute line-spread function or calibrated RV precision. |
| Positive and negative contrast structures recur. | `results/full-frame-repeatability/summary.json`: 2,057/2,086 positive and 609/658 negative matches at threshold 40. | Registered half-stacks of one run. | Atomic identities or a calibrated false-discovery rate. |
| 136 isolated candidates pass all eight native snapshots. | Same summary: width CV 1.06%, aperture flux CV 1.80%. | Selection-conditioned native subset. | Stability of all features or all 546 exposures. |
| A position-only width model fails spatial holdout. | Same summary: 0.336 px RMSE versus 0.302 px constant baseline. | 132 held-out selected features, six regions. | Evidence for applying a detector-wide width correction. |
| Disjoint feature groups track largely shared motion. | `docs/ENSEMBLE_ALLAN_STUDY.md`: Y group Allan amplitude 0.02374 px versus difference 0.00175 px near 16 min. | Held-out portion of the same time series; overlapping windows. | Independent-run precision or RV calibration. |
| The rounded public HDR band equals the 180 s profile in 899/900 bins. | `results/public-band-audit/summary.json`; reproducible with `scripts/analyse_public_band.py`. | One compressed, clipped, common-scale band export. | Native HDR pixel equivalence, independent saturation or centroid validation. |

Every numerical claim must point to a committed generated result. The project
does not claim a wavelength solution, resolving power, absolute flux scale,
atomic identification of measured candidates, or instrument radial-velocity
precision.
