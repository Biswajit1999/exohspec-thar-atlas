# HDR independence check

**Evidence review — 2027-01-01**

## Retained input

- Repository artifact: `results/public-band-audit/summary.json`
- Git blob SHA: `83935a24ff14cc0e4b52a9b2585c590649c9d949`

This review uses the retained artifact at the revision identified above. Numerical comparisons are secondary calculations from the archived values, where applicable; no raw-observation reprocessing or fresh pipeline/test execution is claimed.

## Finding

899/900 exported bins match the 180 s profile (99.889%); the sole changed bin differs by 0.0010320 normalized rate.

## Interpretation boundary

Rounded, compressed public detector-band rates; not native pixels, calibrated wavelengths, a saturation map or an independent HDR validation.

## Next validation experiment

Use native matched exposures with saturation flags and a withheld reference rather than judging HDR from the rounded plot.

Record the input revision, analysis configuration, exclusions, and uncertainty definition alongside future results; retain the archived baseline for comparison.
