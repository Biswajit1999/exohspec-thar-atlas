# EXOhSPEC ThAr stability across averaging time

## Research question

How does the disagreement between two disjoint sets of ThAr features change
with averaging time, and how much motion do both sets track? This extends the
[temporal profile study](TEMPORAL_PROFILE_STUDY.md) from line-width and flux
rankings to time-scale-dependent detector motion.

## Measurements and design

The private EXOhSPEC temporal analysis export contains 58,870 accepted
elliptical-Gaussian fits across 108 detector features in 546 epochs. Each
exposure was 53 s and the median test cadence was 1.00125 min. This analysis
uses the exported per-feature displacement fits. The original detector images
were processed upstream.

Use epochs 1–273 for eligibility and fixed per-feature offset removal. A
feature qualifies if both coordinates are finite in at least 98% of training
epochs. Partition the 106 qualifying features into six equal-count spatial
strata, then randomly assign alternate entries in each stratum to two
disjoint groups. Use seeds 0–19. Each stratum contributes equally, with a
mean of available features and an 80% availability requirement within each
group. Evaluate all comparisons on epochs 274–546, with no phase labels or
independent observing sequence.

For adjacent blocks with (m) epochs each, calculate the difference of block
means for each group. Examples use an overlapping stride of one epoch. Reject
any two-block window containing a missing group estimate or a cadence step
outside ±10% of the median. Use (m=1,2,4,8,16,32,64) separately for detector X
and Y. Treat centroids as a sampled scalar series, using a first difference of
block averages.

```text
mean_group_variance = 0.25 * mean(delta_A**2 + delta_B**2)
cross_covariance = 0.5 * mean(delta_A * delta_B)
difference_variance = 0.5 * mean((delta_A - delta_B)**2)
difference_variance = 2 * (mean_group_variance - cross_covariance)
```

The comparison adapts overlapping Allan statistics described by
[Riley & Howe (2008), NIST SP 1065](https://doi.org/10.6028/NIST.SP.1065).
Across-partition intervals describe sensitivity to feature membership. The
20 partitions share the same observation and the windows overlap.

## Results

| Axis | Average duration (min) | Group Allan amplitude (px) | Difference Allan amplitude (px) | Cross-covariance / mean group variance |
|---|---:|---:|---:|---:|
| X | 1.00 | 0.02884 | 0.01040 | 93.5% |
| X | 16.02 | 0.00823 | 0.00246 | 95.5% |
| X | 64.08 | 0.00361 | 0.00148 | 91.6% |
| Y | 1.00 | 0.03627 | 0.00737 | 97.9% |
| Y | 16.02 | 0.02374 | 0.00175 | 99.7% |
| Y | 64.08 | 0.00673 | 0.00086 | 99.2% |

Each entry is the median across the same 20 partitions. The cross covariance
is positive for every partition, axis and tested scale. Y-group disagreement
decreases with averaging time while the group amplitude rises from around
0.02067 px at four minutes to 0.02395 px at eight minutes. Both groups track
that structure. Shared detector motion, common reference effects and
wavelength-dependent distortion can all contribute. An interpretation as
true common-motion variance would require the two group errors to be mutually
uncorrelated and uncorrelated with that motion. These results alone cannot
identify a period, attribute a cause, estimate absolute centroid accuracy or
convert pixel displacement into wavelength/RV stability.

There are 146 valid overlapping windows at 64 epochs, but only two
non-overlapping two-block comparisons fit in the test interval. Interpret
the longest averaging scale descriptively. For comparison, external
calibration studies such as the [ESPRESSO iodine validation](https://doi.org/10.1093/mnras/staf588)
use an independently calibrated reference to assess wavelength accuracy.

## Validation and reproduction

Checks cover the covariance identity for all observed scenarios, exact
recovery on linearly changing synthetic detector shifts, gap handling,
shared-motion recovery and white-noise expectations using independent
synthetic noise for the two groups. The simulation is solely a numerical test.

The public report provides the [aggregate outputs](../web/research/ensemble-allan/)
and [analysis code](../scripts/ensemble_allan.py). The private archive's SHA-256
is pinned in the code and output. Reproduction with the measured data requires
authorised access to the temporal analysis ZIP. The public tests run without
that archive. No raw images, native detector coordinates, absolute timestamps,
serial identifiers or laboratory paths were copied into the repository.

```bash
python -m pip install numpy pandas matplotlib
python -m unittest discover -s tests -p test_ensemble_allan.py
python scripts/ensemble_allan.py /path/to/authorised_analysis.zip
```

Analysis code and documentation were developed with computational assistance.
