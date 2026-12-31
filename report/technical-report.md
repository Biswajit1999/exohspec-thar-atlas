# A study of thorium–argon emission lines with EXOhSPEC

**Biswajit Jana** · University of Hertfordshire (MSc research) · Research summary, December 2026

[Illustrated study](https://biswajit1999.github.io/exohspec-thar-atlas/) ·
[Printable report](../output/pdf/exohspec-thar-detector-study.pdf)

## Motivation

While working with the EXOhSPEC spectrograph, I recorded several thorium–argon (ThAr) exposures. The detector was crowded with bright spots of very different intensities and shapes. I wanted to understand what these features represented, why they were useful in astronomy, and how to decide which ones could eventually be trusted for calibration.

The problem is not simply to find the brightest pixels. A useful reference feature needs a known atomic wavelength, a measurable centre, sufficient signal, limited contamination from neighbouring lines and a stable profile. This study follows that question from the atomic physics of the hollow-cathode lamp to the behaviour of measured detector features. It does not attempt to assign wavelengths before the dispersion solution is established.

## Physical principles

### The hollow-cathode lamp

![Pen-style schematic of a generic hollow-cathode lamp](../web/assets/concept-thar-lamp.png)

*Figure 1. Generic cross-section; schematic, not the EXOhSPEC optical layout or a photograph.*

A potential difference sustains a discharge in low-pressure argon. Positive Ar ions bombard the thorium-bearing cathode, releasing Th atoms by sputtering. Collisions excite atoms and ions; radiative decay produces discrete photons. Light exits through the window and enters the spectrograph. In an emission spectrum these transitions appear as bright lines; in stellar absorption spectra cooler material removes light at particular wavelengths, leaving dark lines in a continuum. Th I and Ar I denote neutral atoms; Th II and Ar II denote singly ionised atoms.

![Schematic of sputtering, excitation and radiative decay](../web/assets/concept-thar-emission-process.png)

*Figure 2. Three physical steps. Th\* denotes an excited atom; the energy levels are schematic.*

For upper and lower energy levels $E_u$ and $E_l$,

$$
 E_u-E_l=h\nu=\frac{hc}{\lambda_{\mathrm{vac}}},\qquad
 \tilde\nu=\frac{1}{\lambda_{\mathrm{vac}}}.
$$

Here $h$ is Planck's constant, $c$ is the speed of light and $\tilde\nu$ is the vacuum wavenumber. For example, a photon of 500 nm has energy approximately 2.48 eV. The line's wavelength is fixed by the transition, but the recorded intensity depends on excited-state population, transition probability, discharge conditions, optical throughput and detector response. For an optically thin line, the emitted power is proportional to $N_u A_{ul}h\nu$, where $N_u$ is the upper-level population and $A_{ul}$ is its spontaneous transition probability.

Thorium provides a rich set of well-characterised transitions. Argon is the discharge gas and supplies its own spectral lines; pressure-dependent shifts and strong or blended features warrant care. The NIST atlas and the HARPS line list of Lovis & Pepe (2007) are useful references, but their relative strengths are not a prediction of the observed EXOhSPEC intensity.

![Selected reference wavelengths for neutral and singly ionised Th and Ar](../web/assets/thar-visible-reference-lines.png)

*Figure 3. Selected NIST reference lines, not identifications of the measured detector spots. Strengths are separately normalised for Th and Ar.*

### Why wavelength calibration matters in astronomy

An echelle grating separates wavelengths into orders. With the usual in-plane reflection convention, the grating equation is

$$
m\lambda=d(\sin\alpha+\sin\beta),
$$

where $m$ denotes diffraction order, $d$ the groove spacing, and $\alpha,\beta$ the incidence and diffraction angles. A real instrument also includes cross-dispersion and camera distortion. Once spectral orders are traced and reference lines matched, a polynomial in scaled detector coordinate $u$ and order may describe the dispersion:

$$
\lambda(u,m)=\sum_{i=0}^{p}\sum_{j=0}^{q}a_{ij}T_i(u)T_j(v_m).
$$

$T_i$ denotes a Chebyshev polynomial and $v_m$ is a scaled order coordinate. This is an example model, not a fitted EXOhSPEC solution. Validation would require independent line matches, consistent air/vacuum wavelengths, uncertainties and held-out residuals. The displayed X and Y directions are not celestial north and south. Neither a horizontal nor a vertical axis, nor either sign along an order, can be assigned from the display alone.

The non-relativistic Doppler relation connects wavelength errors to apparent velocity, and resolving power is defined using a spectral resolution element:

$$
\Delta v\simeq c\frac{\Delta\lambda}{\lambda},
\qquad R=\frac{\lambda}{\Delta\lambda_{\mathrm{res}}}.
$$

For a hypothetical 500 nm line, a 1 m/s shift corresponds to about $1.67\times10^{-6}$ nm. A detector displacement can only be converted to velocity when the local dispersion is known, through $\Delta\lambda\simeq(\partial\lambda/\partial x)_m\Delta x$. This is why calibration matters for stellar radial velocities, exoplanet searches and quantitative spectroscopy of astronomical objects. A two-dimensional spot width alone does not give resolving power.

## Observations

The study uses two distinct observational sets:

| Data set | Material | Purpose |
|---|---|---|
| Exposure ladder | Four FITS frames: 30, 60, 120 and 180 s | Response, near-ceiling pixels, registration and exposure choice |
| Long sequence | 546 exposures of 53 s each; 108 tracked features | Temporal profile and centroid behaviour |
| Long-sequence stacks | 182 accepted registered contributors, split into two sets of 91 | Cross-half feature detection and model validation |
| Native subsets | 30 sampled cutout epochs; eight full-frame native snapshots | Shape and aperture sensitivity; quality screening |

![Measured detector format in normalized display coordinates](../web/assets/detector-orientation.png)

*Figure 4. Measured HDR detector derivative in arbitrary normalised display coordinates; no wavelength direction has been assigned. A dispersion trace could be horizontal, vertical, inclined or curved in the displayed image. Wavelength also changes between orders.*

The long sequence yielded 58,870 accepted elliptical-Gaussian fits from 108 features; 107 meet a 90% coverage requirement. The two registered half-stacks contain disjoint exposure groups from the same run. The native subsets are not independent observing runs. The reconstructed FITS archive passed SHA-256 and ZIP validation, and all 13 FITS files matched the supplied manifest. Raw frames, headers, individual long-sequence coordinates, exact detector geometry and laboratory details are not published.

## Methods

### Background, signal and line profiles

I use the local background $B$ to separate the feature from its surroundings. A robust scatter estimate uses the median absolute deviation (MAD):

$$
\hat\sigma=1.4826\,\mathrm{median}(|I_i-\mathrm{median}(I)|).
$$

For pixels in an aperture $\mathcal A$, signed background-subtracted flux and centroid are

$$
 F=\sum_{i\in\mathcal A}(I_i-B),\qquad
 \bar x=\frac{\sum_{i\in\mathcal A}x_i(I_i-B)}{F}.
$$

The same expression gives $\bar y$. Moments, fitted widths and ellipticity screen weak, asymmetric, undersampled or contaminated candidates, but do not uniquely identify blends. In rotated principal coordinates $u,v$, the elliptical Gaussian and Moffat models are

$$
 G=B+A\exp\left[-\tfrac12\left(\frac{u^2}{\sigma_u^2}+\frac{v^2}{\sigma_v^2}\right)\right],
$$

$$
 M=B+A\left[1+\frac{u^2}{a^2}+\frac{v^2}{b^2}\right]^{-\beta},\quad\beta>0.
$$

The Gaussian FWHM in one principal direction is $2\sqrt{2\ln2}\,\sigma$; the Moffat FWHM along its $a$ axis is $2a\sqrt{2^{1/\beta}-1}$. The wing-bearing Moffat may better describe profiles, but a more flexible fit must predict held-out observations before being preferred. Equivalent moment widths used in the full-frame screening and fitted Gaussian widths are different estimators.

### Exposure and validation

A signal-rate estimator is $S=(I-B)/t$, with exposure time $t$. The high-dynamic-range (HDR) method takes the longest eligible exposure per pixel within the chosen 60,000 ADU selection ceiling. The ceiling is an operational threshold, not a measured detector-linearity limit.

I compare integrated response on a common unsaturated mask, use phase correlation to estimate translations, and test centroid recovery from known injected centres. In the longer sequence, the coefficient of variation and root-mean-square error are

$$
\mathrm{CV}=100\frac{s}{\bar q}\%,\qquad
\mathrm{RMSE}=\sqrt{\frac{1}{n}\sum_{i=1}^{n}(q_i-\hat q_i)^2}.
$$

For sampled centroid motion, adjacent block averages at duration $\tau$ give an overlapping Allan amplitude

$$
\sigma_{\mathrm A}(\tau)=\sqrt{\tfrac12\left\langle(\bar x_{k+1}-\bar x_k)^2\right\rangle},
$$

where two adjacent equal-duration blocks are compared for each eligible overlapping window. All displacement measures remain in detector pixels.

For the full-frame study, a difference of Gaussian filters (1.2 and 4 px) finds local-contrast maxima; the contrast uses the tile median and MAD rather than calibrated photon-noise S/N. Matching uses mutual nearest neighbours within 1.5 px. Negative maxima and position-offset controls test whether recurrence alone is sufficient. Native screening adds isolation, local contrast, centroid, covariance, width and ceiling criteria. Details and exact gates are in the linked reproducibility notes.

## Results

### Exposure ladder and centroid recovery

| Exposure | Background (ADU) | Bright pixels | Pixels ≥60,000 ADU | Relative signal |
|---:|---:|---:|---:|---:|
| 30 s | 502 | 6,267 | 1 | 1.000 |
| 60 s | 504 | 10,906 | 15 | 1.980 |
| 120 s | 505 | 17,998 | 75 | 4.012 |
| 180 s | 508 | 26,132 | 121 | 5.841 |

![Detector response and exposure diagnostics](../web/assets/detector-diagnostics.png)

*Figure 5. Measurements from the four exposures.*

The common unsaturated response has through-origin $R^2=0.999276$ and a maximum fractional residual of 1.994%. Maximum estimated translation relative to the 120 s frame is 0.071 px under a translation-only estimator. The 180 s frame reveals more structure but has 61.3% more near-ceiling pixels than the 120 s frame. I treat 120 s as a practical compromise for this particular ladder, not a universal exposure prescription.

![Measured features L01 to L24 in the 120 s frame](../web/assets/measured-line-candidates-120s.png)

*Figure 6. Detector identifiers L01–L24; they are not atomic identifications.*

In 24,000 seeded isolated-Gaussian injections based on the relative strengths of those 24 candidates, the HDR estimator improved synthetic centroid recovery:

| Cohort | Fixed 180 s RMSE (px) | Pixelwise HDR RMSE (px) | Change |
|---|---:|---:|---:|
| All | 0.008338 | 0.004675 | 43.9% lower |
| Strong | 0.012954 | 0.002086 | 83.9% lower |
| Faint | 0.005834 | 0.005834 | Unchanged |

This is a controlled **simulation**, not an on-sky measurement. See [injection design and results](../docs/CENTROID_RECOVERY_STUDY.md).

### From the image to three projected profiles

![Representative detector-space band profiles](../web/assets/representative-profiles.png)

*Figure 6a. Three selected detector strips. These are intensity projections, not traced, wavelength-calibrated echelle orders.*

The three curves come from the HDR detector derivative. I count pixels above the 98.7th percentile of positive HDR signal in each row, smooth that row-count sequence, and normally select the three strongest separated maxima (with a top-three-row fallback if fewer than three peaks are found). For each selected row, I sum non-negative signal across a narrow strip, smooth along the displayed coordinate with a 1.1-pixel Gaussian, and average into at most 900 bins. Each illustrative strip is divided by its own 99.7th percentile, clipped to 1.2, and plotted with a common nonlinear asinh display transform. The curves therefore reveal peak locations and weaker structure, not absolute flux ratios or native centroid precision. Band A–C are not atomic or order identifiers.

All three curves show a prominent feature complex near normalised position 0.33, but their weaker peaks differ. A projection can mix neighbouring features, and it cannot establish whether peaks at the same coordinate belong to the same transition. The displayed direction is not necessarily the dispersion direction.

#### A reproducible audit of the public strongest-band export

The interactive exposure comparison is a separate export of 900 bins from the same selected strongest band. It uses a **common** HDR scaling factor and caps the relative rates at 1.35 before the display transform. Unlike the three illustrative curves, this allows an explicit comparison of the stored relative rates, within the limitations of compression and rounding.

![Measured public band export audit](../results/public-band-audit/band_audit.png)

*Figure 6b. Same-band exposure-rate profiles, the dominant feature complex, and exact agreement with the rounded HDR export.*

| Exposure | Bins equal to HDR (of 900) | Bins at export ceiling | RMSE to HDR (relative rate) |
|---|---:|---:|---:|
| 30 s | 2 | 3 | 0.006069 |
| 60 s | 2 | 3 | 0.003165 |
| 120 s | 3 | 3 | 0.001602 |
| 180 s | 899 | 2 | 0.0000344 |
| HDR | 900 | 2 | 0 |

The only exported difference between the 180 s and HDR profiles occurs at position 0.330556: 1.329844 versus 1.330876. HDR and the longest exposure agree in 99.89% of the rounded bins. This is consistent with longest-eligible-exposure selection, but it is not an independent test of HDR accuracy. Two bins in both exports reach the artificial display ceiling; they are not counts of saturated physical detector pixels. More importantly, compression, clipping and projecting neighbouring rows can hide pixel-level differences and blend structure. The striking visual peak is not a basis for claiming subpixel or radial-velocity precision. The injection experiment above and the native-frame analysis below address different questions.

[Reproduce the public band audit](../scripts/analyse_public_band.py) · [Machine-readable results and input hash](../results/public-band-audit/summary.json).

### Stability across the long sequence

Among 107 high-coverage features, median fitted equivalent Gaussian FWHM is 3.759 px; median temporal width CV is 1.679% and median ensemble-normalised flux CV is 2.053%. Width and normalised-flux variability rankings agree between temporal halves (Spearman $\rho=0.9994$ and 0.9906).

For two disjoint spatially stratified feature groups, evaluated on the later 273 epochs, the Y group Allan amplitude at 16.02 min is 0.02374 px, compared with a group-difference amplitude of 0.00175 px. This indicates largely shared motion, not an absolute RV precision or an independent laboratory repeat.

![Disjoint-feature Allan stability](../web/research/ensemble-allan/ensemble_allan.svg)

*Figure 7. Detector stability versus averaging duration, medians over 20 partitions of the same held-out sequence; bands indicate partition sensitivity.*

[Temporal methods](../docs/TEMPORAL_PROFILE_STUDY.md) · [Allan analysis](../docs/ENSEMBLE_ALLAN_STUDY.md)

### Gaussian versus Moffat profiles

![Cross-half profile model comparison](../results/profile-validation/profile_validation.png)

*Figure 8. Two-way temporal-half prediction and native aperture sensitivity.*

Moffat profiles reduce the median paired held-out shape error by 39.01% for 75 stack-qualified features (73/75 wins). A stricter 24-feature native-quality subset gives a 7.43% median improvement in registered stacks and 6.41% in native half-medians (21/24 wins in the latter). Increasing the native aperture radius from 5 to 7 px increases median equivalent moment width by 12.47%. The result argues for explicit wing and aperture testing rather than assuming a Gaussian width is intrinsic. Selection and possible profile correlations prevent extrapolating to every line.

[Profile validation methods](../docs/PROFILE_VALIDATION_STUDY.md) · [Aggregate results](../results/profile-validation/summary.json)

### Repeatability is not line identity

![Full-frame repeatability and native screening](../results/full-frame-repeatability/repeatability.png)

*Figure 9. Positive candidates, negative-contrast and position-offset controls, and native quality gate.*

| Local contrast | Half A positives | Mutual matches | Half A matched |
|---:|---:|---:|---:|
| 8 | 62,818 | 50,204 | 79.92% |
| 20 | 5,638 | 5,046 | 89.50% |
| 40 | 2,086 | 2,057 | 98.61% |

At the highest threshold, 609 of 658 negative features (92.55%) also recur. Persistence cannot establish atomic identity: optical/background structure, filter ringing and detector effects can persist too. Of the 50,204 moderate-threshold matches, 18,352 meet the detector-space isolation criterion and only 136 pass the strict native gate in all eight snapshots. In those 136 features the median equivalent moment width is 3.976 px, median width CV 1.06%, and median signed-aperture flux CV 1.80%. These are conditional descriptive statistics.

![Spatial holdout and contrast versus native-quality yield](../results/full-frame-repeatability/spatial_validation.png)

*Figure 10. Region-held-out width prediction and native-gate yield.*

All 136 survive the higher joint-contrast threshold of 40, but that is still only 136/1,146 (11.87%) of the isolated candidates at that threshold. A linear position-only width model also fails to outperform a constant baseline in spatial holdout (0.336 versus 0.302 px RMSE, 132 features in six eligible regions). I therefore do not recommend that correction on this evidence.

[Full-frame analysis](../docs/REPEATABILITY_STUDY.md) · [Aggregate results](../results/full-frame-repeatability/summary.json)

## Scientific context and contribution

This work is not the first ThAr atlas or the first investigation of line selection. The purpose is to establish what can be demonstrated specifically from my EXOhSPEC laboratory data before a wavelength solution is available.

| Published study | Related question | Difference from this study |
|---|---|---|
| Lovis & Pepe (2007), HARPS | Built a calibrated visible ThAr line list and investigated blends using high-resolution spectra. | This work does not propose new reference wavelengths; it tests instrument-specific candidate quality in detector space. |
| Murphy et al. (2007), UVES | Combined laboratory wavelengths and instrument properties to select usable calibration lines; reported improved residuals in a fitted wavelength solution. | Here negative-contrast and position-offset controls quantify why repeatability alone is insufficient, before line identification. No velocity or wavelength residual is claimed. |
| Schmidt & Bouchy (2024), ESPRESSO | Measured a non-Gaussian, asymmetric and spatially varying instrumental line-spread function using a laser frequency comb and improved agreement between independent wavelength solutions. | The Gaussian/Moffat comparison here is a held-out two-dimensional empirical profile test using ThAr features, not a calibrated one-dimensional LSF measurement. |
| Jones (2025), EXOhSPEC project seminar | Described the broader instrument-development programme, including calibration and active metrology. | The present work is a personal detector-data study; it does not represent an official calibration or claim the performance of the entire instrument. |

My contribution is the combined evidence chain: an exposure ladder and controlled centroid simulation; observed within-run profile variability; prediction on disjoint temporal halves and native images; negative controls and a failed spatial extrapolation; and a public compressed-profile audit that anyone can rerun without the private FITS data. These methods are established individually. It is the particular dataset, explicit evaluation sequence, and contrasting positive and negative results that distinguish this report. The literature consulted does not establish priority or prove that no other team has used the same combination.

The most informative result is not the number of bright peaks but the distinction between persistence and usability. At high contrast, 98.61% of positive candidates recur, yet 92.55% of negative-contrast structures also recur. Native shape screening retains 136 candidates across eight sampled frames; their median width and flux CVs are 1.06% and 1.80%. These findings motivate a more selective reference-feature pipeline rather than an unvalidated wavelength atlas.

## Conclusions and what I learnt

The original question was why a thorium–argon spectrum has so many bright lines. The observations led to a more specific problem: how to select features that are useful rather than merely visible.

- The exposure ladder shows the trade-off between detecting faint structure and retaining headroom for bright cores. The simulated centroid test explains why multiple exposures may help.
- Profile widths and intensity variability differ persistently from feature to feature within one experiment. Wing-sensitive fits and aperture choices affect width estimates.
- Even a highly repeatable detector feature need not be an identified, usable spectral line. Strong controls, native profiles and independent validation matter.
- A simple spatial correction was not supported by held-out data. A negative result is preferable to applying a model whose apparent fit does not generalise.

Through the work I developed experience with FITS and detector arrays, Python/NumPy/SciPy, robust background statistics, image registration, subpixel centroiding, multi-exposure combination, numerical optimisation, temporal and spatial holdout, Allan statistics and scientific plotting. Equally important was learning to keep simulated performance, direct measurements and physical interpretations separate.

The next step is order tracing, extraction and matching to an independently vetted ThAr reference list, followed by a wavelength solution with held-out residuals and an uncertainty budget. No measured resolving power, absolute wavelength solution, atomic identification or radial-velocity precision is claimed here. The long sequence is from one run, the ladder has one exposure per duration, and native screening is restricted to selected snapshots. Bias/dark/flat corrections and independent instrumental calibration remain limitations of the supplied archive.

## Reproducibility and data access

Public files provide analysis code, derived reference wavelengths, normalised detector displays, aggregate results and synthetic regression tests. The private FITS archive and raw temporal tables are not included, so the empirical studies require authorised access to those inputs.

```bash
python -m pip install -e ".[dev,reference]"
python scripts/run_centroid_recovery.py
python scripts/analyse_public_band.py
python scripts/build_lamp_schematics.py
pytest
```

- [Analysis methodology](../docs/methodology.md), [claims and evidence](../docs/CLAIMS.md), [limitations](../docs/LIMITATIONS.md)
- [NIST reference subset](../data/derived/nist-visible-reference-lines.csv), [L01–L24 measured candidates](../data/derived/measured-line-candidates-120s.csv)
- [Analysis scripts](../scripts), [Python package](../src/exohspec_thar), [tests](../tests), [citation metadata](../CITATION.cff)

For authorised access to the four original frames, rebuild the exposure-ladder products with:

```bash
python scripts/build_products.py ThAr_30sec.fit ThAr_60sec.fit ThAr_120sec.fit ThAr_180sec.fit --output-root .
python scripts/build_science_report.py ThAr_30sec.fit ThAr_60sec.fit ThAr_120sec.fit ThAr_180sec.fit --output-root .
python scripts/build_reference_line_guide.py
python scripts/build_explanatory_figures.py
```

The long-sequence methods and private-archive commands are given in the linked study notes. The website and technical report are generated from this README with `python scripts/build_study_site.py` (Pandoc required); the printable report uses Pandoc and ReportLab. The lamp illustrations are original programmatically drawn pen-style schematics, not photographs or reproductions of the instrument. The numerical plots are derived from measured or explicitly simulated data as indicated.

## Acknowledgements

I thank **Prof. Hugh Jones** for supervising my EXOhSPEC research and **Prof. Bill Martin** for his guidance and supervision during my optics laboratory work at the University of Hertfordshire. This study grew out of that practical work. It is a personal research analysis, not an official instrument calibration or a statement of endorsement by the supervisors.

## References

1. [NIST Atomic Spectra Database](https://physics.nist.gov/asd), SRD 78, and [Spectrum of Th-Ar Hollow Cathode Lamps](https://www.nist.gov/pml/spectrum-th-ar-hollow-cathode-lamps), SRD 161.
2. Redman, S. L., Nave, G. & Sansonetti, C. J. (2014). [The spectrum of thorium from 250 nm to 5500 nm: Ritz wavelengths and optimized energy levels](https://www.nist.gov/publications/spectrum-thorium-250-nm-5500-nm-ritz-wavelengths-and-optimized-energy-levels).
3. Lovis, C. & Pepe, F. (2007). [A new list of thorium and argon spectral lines in the visible](https://cdsarc.cds.unistra.fr/viz-bin/ReadMe/J/A%2BA/468/1115?format=html), A&A 468, 1115.
4. Murphy, M. T., Tzanavaris, P., Webb, J. K. & Lovis, C. (2007). [Selection of ThAr lines for wavelength calibration of echelle spectra](https://arxiv.org/abs/astro-ph/0703623).
5. Riley, W. J. & Howe, D. A. (2008). [Handbook of Frequency Stability Analysis](https://doi.org/10.6028/NIST.SP.1065), NIST SP 1065.

6. Schmidt, T. M. & Bouchy, F. (2024). [Characterization of the ESPRESSO line-spread function and improvement of the wavelength calibration accuracy](https://doi.org/10.1093/mnras/stae920), MNRAS 530, 1252–1273.
7. Jones, H. R. A. (2025). [On-sky with a small stable high-resolution spectrograph](https://indico-tdli.sjtu.edu.cn/event/2953/), EXOhSPEC project seminar, Tsung-Dao Lee Institute, 16 January 2025 (context, not peer-reviewed validation).

Code and original explanatory text are released under the MIT licence. Cite the repository using [CITATION.cff](../CITATION.cff).
