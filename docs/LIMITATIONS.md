# Limitations and boundary of inference

- Only one measured frame exists at each duration in the four-frame ladder.
  The separate 546-exposure sequence supports within-run temporal diagnostics,
  not independent repeatability of the exposure ladder.
- The public derivatives deliberately omit raw FITS data, full headers, exact
  detector geometry, and private laboratory details.
- The measured candidates have no validated order trace, dispersion solution,
  wavelength, or atomic identity.
- The response analysis assumes stable lamp output over the acquisition
  sequence and uses a global robust pedestal rather than a local scattered-light
  model.
- Registration models a global translation only. Rotation, scale, local
  distortion, and estimator uncertainty are not measured.
- The 60,000 ADU threshold is an operational diagnostic, not an independently
  measured detector-linearity boundary.
- The injection-recovery study uses isolated Gaussian features. It omits
  blending, empirical line-spread asymmetry, gain uncertainty, cosmic rays,
  spatially varying backgrounds, and non-linearity below the hard ceiling.
- Simulation errors remain in pixels. Converting them to wavelength or velocity
  would require a validated, public dispersion model and would overstate the
  current evidence.

- Half-stacks share the instrument, registration process and observing run.
  Repeating negative contrast structures demonstrate persistent background,
  filter ringing or detector structure; controls are not calibrated FDRs.
- The stricter native cohorts are selection-conditioned and use only sampled
  snapshots; aperture dependence and the failed spatial-plane holdout caution
  against a universal profile-width model.
- The archive has no validated bias/dark/flat corrections or radiometric
  calibration. Registered stack and equivalent moment widths are not the
  dispersion-axis instrumental FWHM.

The next decisive experiment is a repeated measured exposure ladder with
empirical profile injection, local background fitting, and a blinded held-out
line set after wavelength calibration.
