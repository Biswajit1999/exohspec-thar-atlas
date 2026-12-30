"""Compare detections in independent temporal half-stacks and native snapshots.

Input is the unpacked, private FITS archive. Outputs contain only aggregate
statistics and plots, never native pixels, detector coordinates, or headers.
"""
import argparse
import json
from pathlib import Path

import matplotlib
import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter
from scipy.spatial import cKDTree

matplotlib.use("Agg")
import matplotlib.pyplot as plt

THRESHOLDS = (5, 8, 12, 20, 40)
OFFSETS = ((23, 37), (-23, 37), (23, -37), (-23, -37))
PATCH_Y, PATCH_X = np.mgrid[-12:13, -12:13]
RADIUS = np.hypot(PATCH_X, PATCH_Y)


def read_primary_image(path):
    """Read uncompressed, 2-D primary FITS images, applying BSCALE/BZERO.

    This deliberately narrow reader rejects non-primary/unsupported formats.
    It is used for the uncompressed images supplied with this experiment.
    """
    fields = {}
    with Path(path).open("rb") as stream:
        while True:
            block = stream.read(2880)
            if len(block) != 2880:
                raise ValueError("Truncated FITS header")
            done = False
            for i in range(0, 2880, 80):
                card = block[i:i + 80].decode("ascii")
                key = card[:8].strip()
                if key == "END":
                    done = True
                    break
                if card[8:10] == "= ":
                    fields[key] = card[10:].split("/", 1)[0].strip()
            if done:
                offset = stream.tell()
                break
    if fields.get("SIMPLE") != "T" or int(fields["NAXIS"]) != 2:
        raise ValueError("Only 2-D primary FITS images are supported")
    types = {8: ">u1", 16: ">i2", 32: ">i4", -32: ">f4", -64: ">f8"}
    bitpix = int(fields["BITPIX"])
    if bitpix not in types:
        raise ValueError("Unsupported BITPIX")
    shape = (int(fields["NAXIS2"]), int(fields["NAXIS1"]))
    data = np.memmap(path, mode="r", dtype=types[bitpix], offset=offset, shape=shape)
    scale = float(fields.get("BSCALE", "1").replace("D", "E"))
    zero = float(fields.get("BZERO", "0").replace("D", "E"))
    if scale == 1 and zero == 0 and "BLANK" not in fields:
        return data
    result = data.astype(np.float32) * scale + zero
    if "BLANK" in fields and bitpix > 0:
        result[data == int(fields["BLANK"])] = np.nan
    return result


def local_score(highpass, valid, tile=256):
    """Robust tile-local contrast score, not a photon-noise S/N."""
    score = np.full(highpass.shape, -np.inf, dtype=np.float32)
    for y in range(0, highpass.shape[0], tile):
        for x in range(0, highpass.shape[1], tile):
            sl = np.s_[y:y + tile, x:x + tile]
            image = highpass[sl]
            use = valid[sl]
            values = image[use]
            if len(values) < 256:
                continue
            center = np.median(values)
            sigma = 1.4826 * np.median(abs(values - center))
            if sigma > 0:
                score[sl] = np.where(use, (image - center) / sigma, -np.inf)
    return score


def detect(image, coverage):
    """Detect local maxima of a difference-of-Gaussians image."""
    valid = minimum_filter(np.isfinite(image) & coverage, size=25, mode="constant")
    # The central region leaves room for the offset controls and raw cutouts.
    valid[:64] = False
    valid[-64:] = False
    valid[:, :64] = False
    valid[:, -64:] = False
    filled = np.where(np.isfinite(image), image, np.nanmedian(image[::8, ::8]))
    filled = filled.astype(np.float32, copy=False)
    filtered = gaussian_filter(filled, 1.2) - gaussian_filter(filled, 4.0)
    def maxima_for_sign(values):
        score = local_score(values, valid)
        maxima = (values == maximum_filter(values, size=9)) & (score >= 5)
        y, x = np.nonzero(maxima)
        return np.column_stack((x, y)), score[y, x]

    return maxima_for_sign(filtered), maxima_for_sign(-filtered)


def pair(a, b, radius=1.5):
    """Return mutual-nearest matched indices and separations in pixels."""
    if len(a) == 0 or len(b) == 0:
        return np.array([], dtype=int), np.array([], dtype=int), np.array([])
    distance, j = cKDTree(b).query(a)
    _, i_back = cKDTree(a).query(b)
    i = np.arange(len(a))
    ok = (distance <= radius) & (i_back[j] == i)
    return i[ok], j[ok], distance[ok]


def repeatability(a, sa, b, sb):
    rows = []
    for threshold in THRESHOLDS:
        aa = a[sa >= threshold]
        bb = b[sb >= threshold]
        i, j, distance = pair(aa, bb)
        offset = [len(pair(aa + np.array(delta), bb)[0]) for delta in OFFSETS]
        rows.append({
            "contrast_threshold": threshold,
            "half_a_count": len(aa),
            "half_b_count": len(bb),
            "matched_count": len(i),
            "match_fraction_a": len(i) / len(aa) if len(aa) else None,
            "match_fraction_b": len(j) / len(bb) if len(bb) else None,
            "median_offset_control_matches": float(np.median(offset)),
            "offset_control_counts": offset,
            "median_peak_separation_px": float(np.median(distance)) if len(i) else None,
        })
    return rows


def sample_patches(image, centers):
    x = centers[:, 0, None, None] + PATCH_X
    y = centers[:, 1, None, None] + PATCH_Y
    return image[y, x].astype(float)


def native_metrics(patches):
    annulus = (RADIUS >= 9) & (RADIUS <= 11)
    aperture = RADIUS <= 5
    bg = np.median(patches[:, annulus], axis=1)
    noise = 1.4826 * np.median(abs(patches[:, annulus] - bg[:, None]), axis=1)
    signal = patches[:, aperture] - bg[:, None]
    flux = signal.sum(axis=1)
    peak = (patches[:, RADIUS <= 3] - bg[:, None]).max(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        cx = (signal * PATCH_X[aperture]).sum(axis=1) / flux
        cy = (signal * PATCH_Y[aperture]).sum(axis=1) / flux
        vx = (signal * (PATCH_X[aperture] - cx[:, None])**2).sum(axis=1) / flux
        vy = (signal * (PATCH_Y[aperture] - cy[:, None])**2).sum(axis=1) / flux
        cov = (signal * (PATCH_X[aperture] - cx[:, None]) *
               (PATCH_Y[aperture] - cy[:, None])).sum(axis=1) / flux
        width = 2.35482 * np.sqrt((vx + vy) / 2)
    # Conservative detector-shape and contrast gate, not an atomic-line ID.
    good = ((flux > 0) & (peak >= 20 * np.maximum(noise, 1)) & (peak >= 100) &
            (abs(cx) < 2) & (abs(cy) < 2) & (vx > 0) & (vy > 0) &
            (vx * vy > cov**2) & (width >= 2) & (width <= 8) &
            (patches.max(axis=(1, 2)) < 60000))
    return flux, width, good


def spatial_validation(xy, target):
    """Predict native median width in held-out coarse detector regions.

    Compare a spatial plane with a constant training mean, without using
    held-out-region features for the fit. This is exploratory, conditional
    on the selected cohort, not a transferable optical prescription.
    """
    bins = np.minimum((xy * 4).astype(int), 3)
    cell_id = 4 * bins[:, 1] + bins[:, 0]
    design = np.column_stack((np.ones(len(xy)), 2 * xy - 1))
    count_grid = np.zeros((4, 4), dtype=int)
    width_grid = [[None for _ in range(4)] for _ in range(4)]
    constant_error = []
    plane_error = []
    folds = []
    for cell in range(16):
        test = cell_id == cell
        n = int(test.sum())
        y, x = divmod(cell, 4)
        count_grid[y, x] = n
        if n >= 5:
            width_grid[y][x] = float(np.median(target[test]))
        if n < 5 or (~test).sum() < 30 or np.linalg.matrix_rank(design[~test]) < 3:
            continue
        baseline = np.mean(target[~test])
        coef = np.linalg.lstsq(design[~test], target[~test], rcond=None)[0]
        e0 = target[test] - baseline
        e1 = target[test] - design[test] @ coef
        constant_error.extend(e0.tolist())
        plane_error.extend(e1.tolist())
        folds.append({"heldout_count": n,
                      "constant_rmse_px": float(np.sqrt(np.mean(e0**2))),
                      "plane_rmse_px": float(np.sqrt(np.mean(e1**2)))})
    if not folds:
        raise ValueError("Insufficient spatial coverage for region holdout")
    constant_rmse = float(np.sqrt(np.mean(np.square(constant_error))))
    plane_rmse = float(np.sqrt(np.mean(np.square(plane_error))))
    return {"grid_cells_per_axis": 4, "minimum_cell_count": 5,
            "cell_counts": count_grid.tolist(), "cell_median_width_px": width_grid,
            "eligible_heldout_regions": len(folds), "heldout_features": len(plane_error),
            "constant_rmse_px": constant_rmse, "plane_rmse_px": plane_rmse,
            "relative_rmse_reduction_percent": 100 * (1 - plane_rmse / constant_rmse),
            "folds": folds}


def plot_spatial(spatial, yield_rows, output):
    fig, ax = plt.subplots(1, 3, figsize=(12.3, 4.2), layout="constrained")
    counts = np.array(spatial["cell_counts"])
    widths = np.array([[np.nan if v is None else v for v in r]
                       for r in spatial["cell_median_width_px"]])
    image = ax[0].imshow(widths, origin="lower", extent=[0, 1, 0, 1], cmap="viridis")
    for yy in range(4):
        for xx in range(4):
            ax[0].text((xx + .5) / 4, (yy + .5) / 4, f"n={counts[yy, xx]}",
                       ha="center", va="center", color="white" if
                       np.isfinite(widths[yy, xx]) else "0.3", fontsize=8,
                       bbox={"facecolor": "black" if np.isfinite(widths[yy, xx]) else "white",
                             "alpha": .4, "pad": 1, "edgecolor": "none"})
    ax[0].set(xlabel="Normalized detector X", ylabel="Normalized detector Y",
              title="A  Median native moment width")
    fig.colorbar(image, ax=ax[0], label="Equivalent width (px)", shrink=.8)
    ax[1].bar(["Constant", "Spatial plane"],
              [spatial["constant_rmse_px"], spatial["plane_rmse_px"]],
              color=["#637e9d", "#177c74"])
    ax[1].set(ylabel="Held-out region RMSE (px)", title="B  Spatial prediction")
    for j, r in enumerate(yield_rows):
        fraction = 100 * r["gate_fraction"] if r["gate_fraction"] is not None else 0
        ax[2].bar(j, fraction, color="#177c74")
        ax[2].text(j, fraction, f'{r["complete_native_gate"]}/{r["isolated_matches"]}',
                   ha="center", va="bottom", fontsize=8)
    ax[2].set_xticks(range(len(yield_rows)), [str(r["contrast_threshold"]) for r in yield_rows])
    ax[2].set(xlabel="Joint contrast threshold", ylabel="All-snapshot gate pass (%)",
              title="C  Contrast versus quality yield")
    ax[2].margins(y=.2)
    fig.savefig(output / "spatial_validation.png", dpi=170)
    plt.close(fig)


def main(root, output, core=None):
    output.mkdir(parents=True, exist_ok=True)
    a = read_primary_image(root / "masters/master_half_A.fits")
    b = read_primary_image(root / "masters/master_half_B.fits")
    count = read_primary_image(root / "masters/valid_exposure_count.fits")
    assert a.shape == b.shape == count.shape
    coverage = count >= 0.95 * np.nanmax(count)
    assert np.any(coverage)
    if core is not None:
        # Cross-check the FITS reader against previously exported cutouts.
        z = np.load(core / "patches/master_profile_library.npz", allow_pickle=False)
        centers = np.column_stack((z["x"], z["y"])).astype(int)
        for data, key in ((a, "half_A"), (b, "half_B")):
            assert np.allclose(sample_patches(data, centers), z[key], equal_nan=True)
    (pa, sa), (na, sna) = detect(a, coverage)
    print("Half A detection complete", flush=True)
    (pb, sb), (nb, snb) = detect(b, coverage)
    print("Half B detection complete", flush=True)
    positive = repeatability(pa, sa, pb, sb)
    negative = repeatability(na, sna, nb, snb)
    # Fixed threshold of 8, selected before looking at the results.
    aa = pa[sa >= 8]
    bb = pb[sb >= 8]
    sa8 = sa[sa >= 8]
    sb8 = sb[sb >= 8]
    ai, bi, _ = pair(aa, bb)
    centers = np.rint((aa[ai] + bb[bi]) / 2).astype(int)
    # Exclude nearby *detected* maxima in either half, not all possible blends.
    da = cKDTree(pa).query(centers, k=2)[0][:, 1]
    db = cKDTree(pb).query(centers, k=2)[0][:, 1]
    isolated = (da >= 12) & (db >= 12)
    joint_score = np.minimum(sa8[ai], sb8[bi])[isolated]
    centers = centers[isolated]
    print("Isolated match count:", len(centers), flush=True)
    raw_files = sorted((root / "raw_examples").glob("*.fits"))
    if not raw_files or len(centers) == 0:
        raise ValueError("No native frames or isolated matched features")
    measured = []
    for path in raw_files:
        image = read_primary_image(path)
        assert image.shape == a.shape
        measured.append(native_metrics(sample_patches(image, centers)))
    flux, width, ok = (np.stack([m[i] for m in measured]) for i in range(3))
    complete = ok.all(axis=0)
    good_count = int(complete.sum())
    if not good_count:
        raise ValueError("No complete native-frame cohort")
    fv = 100 * np.std(flux[:, complete], axis=0, ddof=1) / np.mean(flux[:, complete], axis=0)
    wv = 100 * np.std(width[:, complete], axis=0, ddof=1) / np.mean(width[:, complete], axis=0)
    contrast_yield = []
    for threshold in THRESHOLDS[1:]:
        selected = joint_score >= threshold
        n = int(selected.sum())
        passed = int((selected & complete).sum())
        contrast_yield.append({"contrast_threshold": threshold, "isolated_matches": n,
                               "complete_native_gate": passed,
                               "gate_fraction": passed / n if n else None})
    # Position is represented only by dimensionless normalized coordinates.
    xy = centers[complete] / np.array([a.shape[1] - 1, a.shape[0] - 1])
    targets = np.median(width[:, complete], axis=0)
    spatial = spatial_validation(xy, targets)
    results = {
        "positive_detections": positive,
        "negative_detections": negative,
        "native_snapshots": len(raw_files),
        "native_gate_yield_by_contrast": contrast_yield,
        "spatial_width_validation": spatial,
        "isolated_matched_features_at_score_8": len(centers),
        "native_all_snapshot_quality_pass": good_count,
        "native_quality_pass_counts_by_snapshot": ok.sum(axis=1).tolist(),
        "native_width_median_px": float(np.median(np.median(width[:, complete], axis=0))),
        "native_width_cv_median_percent": float(np.median(wv)),
        "native_flux_cv_median_percent": float(np.median(fv)),
        "native_width_cv_percentiles_16_84": np.quantile(wv, [.16, .84]).tolist(),
        "native_flux_cv_percentiles_16_84": np.quantile(fv, [.16, .84]).tolist(),
        "scope": "Uncalibrated detector-domain candidates; no wavelength or atomic identification.",
    }
    (output / "summary.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    fig, ax = plt.subplots(2, 2, figsize=(10, 7.8), layout="constrained")
    th = [r["contrast_threshold"] for r in positive]
    for key, label, color in (("half_a_count", "Half A", "#637e9d"),
                              ("half_b_count", "Half B", "#a85a32"),
                              ("matched_count", "Mutual match", "#177c74")):
        ax[0, 0].plot(th, [r[key] for r in positive], "o-", label=label, color=color)
    ax[0, 0].set(xscale="log", yscale="log", xlabel="Local contrast threshold",
                 ylabel="Number of detections", title="A  Positive feature census")
    ax[0, 0].legend()
    ax[0, 0].set_xticks(th, [str(t) for t in th])
    ax[0, 0].set_xticks([], minor=True)
    for rows, label, color in ((positive, "Positive", "#177c74"),
                               (negative, "Negative control", "#a85a32")):
        ax[0, 1].plot(th, [100 * r["match_fraction_a"] if r["match_fraction_a"] is not None
                         else np.nan for r in rows], "o-", label=label, color=color)
    ax[0, 1].plot(th, [100 * r["median_offset_control_matches"] / r["half_a_count"]
                      if r["half_a_count"] else np.nan for r in positive],
                  "o--", color="#637e9d", label="Position-offset control")
    ax[0, 1].set(xscale="log", xlabel="Local contrast threshold", ylabel="Half A matched (%)",
                 title="B  Cross-half repeatability")
    ax[0, 1].legend(fontsize=8)
    ax[0, 1].set_xticks(th, [str(t) for t in th])
    ax[0, 1].set_xticks([], minor=True)
    ax[1, 0].bar(np.arange(len(raw_files)) + 1, 100 * ok.mean(axis=1), color="#638b9c")
    ax[1, 0].axhline(100 * complete.mean(), color="#a85a32", ls="--", label="All snapshots")
    ax[1, 0].set(xlabel="Native snapshot index", ylabel="Features passing gate (%)",
                 ylim=(0, 1.25 * 100 * ok.mean(axis=1).max()),
                 title="C  Native validation of isolated matches")
    ax[1, 0].legend(loc="upper right")
    for values, label, color in ((wv, "Width CV", "#177c74"), (fv, "Flux CV", "#a85a32")):
        ordered = np.sort(values)
        ax[1, 1].step(ordered, np.arange(1, len(ordered) + 1) / len(ordered),
                      where="post", color=color, label=label)
    ax[1, 1].set(xlabel="Variation across native snapshots (%)", ylabel="Cumulative fraction",
                 title=f"D  Complete native cohort (n={good_count})", xscale="log", ylim=(0, 1.03))
    ax[1, 1].legend()
    fig.savefig(output / "repeatability.png", dpi=170)
    plt.close(fig)
    plot_spatial(spatial, contrast_yield, output)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--core", type=Path)
    args = parser.parse_args()
    main(args.archive_dir, args.output_dir, args.core)
