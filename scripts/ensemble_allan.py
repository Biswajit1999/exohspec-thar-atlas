"""Compare averaged drift and disagreement between disjoint ThAr feature groups."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import zipfile

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "research" / "ensemble-allan"
SHA256 = "4a86d55501b0ab15d3a09323b38da194723a25b8bfd11239f317b6a50159b98b"
TRAIN = 273
SCALES = (1, 2, 4, 8, 16, 32, 64)
SEEDS = range(20)


def load_archive(path):
    import pandas as pd

    with path.open("rb") as source:
        digest = hashlib.sha256()
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != SHA256:
        raise ValueError("Input differs from the archived analysis ZIP")
    with zipfile.ZipFile(path) as z:
        matches = [name for name in z.namelist() if name.endswith("/tables/all_measurements.csv")]
        if len(matches) != 1:
            raise ValueError("Expected exactly one archived measurement table")
        columns = ["frame", "elapsed_min", "feature", "x_ref", "y_ref", "dx", "dy"]
        with z.open(matches[0]) as source:
            m = pd.read_csv(source, usecols=columns)
    if len(m) != 58870 or m.duplicated(["frame", "feature"]).any():
        raise ValueError("Unexpected measurement inventory or duplicate visits")
    time = m.groupby("frame").elapsed_min.first()
    if (m.groupby("frame").elapsed_min.nunique() != 1).any():
        raise ValueError("Inconsistent epoch metadata within frame")
    t = time.to_numpy()
    if len(t) != 546 or not np.isfinite(t).all() or not np.all(np.diff(t) > 0):
        raise ValueError("Expected 546 strictly ordered epochs")
    shift = np.stack(
        [m.pivot(index="frame", columns="feature", values=ax).to_numpy()
         for ax in ("dx", "dy")], axis=-1,
    )
    if shift.shape != (546,108,2):
        raise ValueError("Unexpected pivot shape")
    # Use detector coordinates only internally to balance the two groups.
    ref = m.groupby("feature")[["x_ref","y_ref"]].first().to_numpy()
    if not np.isfinite(ref).all():
        raise ValueError("Invalid reference geometry")
    return t, shift, ref


def split_strata(ref, eligible):
    ids = np.flatnonzero(eligible)
    y_groups = np.array_split(ids[np.argsort(ref[ids, 1], kind="stable")], 3)
    return [part for group in y_groups
            for part in np.array_split(group[np.argsort(ref[group, 0], kind="stable")], 2)]


def group_signal(offset_removed, groups):
    means = []
    for ids in groups:
        sample = offset_removed[:, ids]
        valid = np.isfinite(sample).all(axis=-1)
        count = valid.sum(axis=1)
        sums = np.where(valid[..., None], sample, 0).sum(axis=1)
        minimum = int(np.ceil(.8 * len(ids)))
        mean = np.divide(sums, count[:,None], out=np.full_like(sums, np.nan),
                         where=count[:,None] >= minimum)
        means.append(mean)
    return np.mean(means, axis=0)


def paired_steps(t, a, b, scale):
    """Overlapping pairs of adjacent equal-count averages with cadence gating."""
    starts = np.arange(len(t) - 2 * scale + 1)
    step = np.diff(t)
    nominal = np.median(step)
    invalid_step = np.r_[0, np.cumsum(np.abs(step / nominal - 1) > .10)]
    valid_cadence = invalid_step[starts+2*scale-1] == invalid_step[starts]
    valid = np.isfinite(a).all(axis=1) & np.isfinite(b).all(axis=1)
    invalid_epoch = np.r_[0, np.cumsum(~valid)]
    starts = starts[valid_cadence & (invalid_epoch[starts+2*scale] == invalid_epoch[starts])]
    if len(starts) == 0:
        raise ValueError("Averaging scale has no valid windows")

    def steps(y):
        total = np.vstack([np.zeros(2), np.cumsum(np.where(valid[:,None], y, 0), axis=0)])
        return (total[starts+2*scale] - 2*total[starts+scale] + total[starts]) / scale

    return steps(a), steps(b)


def moments(delta_a, delta_b):
    return {
        "group_a_variance": .5*np.mean(delta_a**2,axis=0),
        "group_b_variance": .5*np.mean(delta_b**2,axis=0),
        "cross_covariance": .5*np.mean(delta_a*delta_b,axis=0),
        "difference_variance": .5*np.mean((delta_a-delta_b)**2,axis=0),
    }


def calculate(t, shift, ref):
    import pandas as pd

    training = shift[:TRAIN]
    eligibility = np.isfinite(training).all(axis=2).mean(axis=0) >= .98
    strata = split_strata(ref, eligibility)
    if any(len(stratum) < 4 for stratum in strata):
        raise ValueError("Insufficient feature coverage")
    centered = shift[TRAIN:] - np.nanmedian(training, axis=0)
    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        groups_a, groups_b = [], []
        for stratum in strata:
            order = rng.permutation(stratum)
            groups_a.append(order[::2])
            groups_b.append(order[1::2])
        a = group_signal(centered, groups_a)
        b = group_signal(centered, groups_b)
        for scale in SCALES:
            da, db = paired_steps(t[TRAIN:], a, b, scale)
            m = moments(da, db)
            np.testing.assert_allclose(m["difference_variance"],
                                       m["group_a_variance"]+m["group_b_variance"]
                                       -2*m["cross_covariance"], atol=1e-14)
            for i, axis in enumerate(("X", "Y")):
                auto = (m["group_a_variance"][i]+m["group_b_variance"][i])/2
                cross = m["cross_covariance"][i]
                rows.append({
                    "split": seed, "axis": axis, "scale_epochs": scale,
                    "test_windows": len(da),
                    "group_allan_deviation_px": np.sqrt(auto),
                    "cross_allan_covariance_px2": cross,
                    "difference_allan_deviation_px": np.sqrt(m["difference_variance"][i]),
                    "cross_fraction_of_mean_group_variance": cross/auto,
                })
    return pd.DataFrame(rows), int(eligibility.sum())


def plot(rows, cadence, output):
    plt.rcParams.update({"font.size": 10, "svg.hashsalt": "exohspec-ensemble-allan",
                         "svg.fonttype": "none", "pdf.fonttype": 42})
    fig, axes = plt.subplots(1, 2, figsize=(9.7, 4.2), layout="constrained", sharey=True)
    variables = [
        ("group_allan_deviation_px", "#0072B2", "o", "Mean group variance (square root)"),
        ("difference_allan_deviation_px", "#D55E00", "s", "Group difference"),
        ("cross_amplitude", "#009E73", "^", "Positive cross-covariance (square root)"),
    ]
    frame = rows.assign(cross_amplitude=np.sqrt(rows.cross_allan_covariance_px2.where(
        rows.cross_allan_covariance_px2 > 0
    )))
    for i, (axis, ax) in enumerate(zip(("X","Y"),axes,strict=True)):
        sub = frame[frame.axis == axis]
        for column, color, marker, label in variables:
            summary = sub.groupby("scale_epochs")[column].quantile([.1,.5,.9]).unstack()
            tau = summary.index.to_numpy() * cadence
            ax.plot(tau, summary[.5], "-", marker=marker, ms=4, lw=1.2,
                    color=color, label=label)
            ax.fill_between(tau, summary[.1], summary[.9], alpha=.17, color=color)
        ax.set(xscale="log", yscale="log", xlabel="Average duration (min)",
               title=f"({chr(97+i)}) Detector {axis}")
        ax.set_xticks(np.asarray(SCALES)*cadence, [str(x) for x in SCALES])
        ax.grid(True, which="major", alpha=.2)
    axes[0].set_ylabel("Allan amplitude (pixel)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center",
               ncol=3, fontsize=8, frameon=False)
    for ext, metadata in (
        ("pdf", {"CreationDate": None, "Title": "EXOhSPEC disjoint ensemble Allan analysis"}),
        ("svg", {"Date": None, "Title": "EXOhSPEC disjoint ensemble Allan analysis"}),
        ("png", {"Title": "EXOhSPEC disjoint ensemble Allan analysis"}),
    ):
        fig.savefig(output / f"ensemble_allan.{ext}", dpi=300, metadata=metadata)
    plt.close(fig)


def main():
    import pandas as pd

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    t, shift, ref = load_archive(args.archive)
    rows, eligible = calculate(t, shift, ref)
    cadence = float(np.median(np.diff(t[TRAIN:])))
    OUT.mkdir(parents=True, exist_ok=True)
    rows.to_csv(OUT / "partition_metrics.csv", index=False, float_format="%.9g",
                lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    payload = {
        "source_sha256": SHA256, "n_fit_rows": 58870,
        "n_epochs": len(t), "training_epochs": TRAIN, "test_epochs": len(t)-TRAIN,
        "n_eligible_features": eligible, "n_partitions": len(SEEDS),
        "median_cadence_min": round(cadence, 7), "cadence_step_tolerance_fraction": .1,
        "scales_epochs": SCALES, "summary": [],
    }
    for (axis, scale), sub in rows.groupby(["axis", "scale_epochs"]):
        payload["summary"].append({
            "axis": axis, "scale_epochs": int(scale),
            "averaging_min": round(scale*cadence, 5),
            "min_valid_overlapping_windows": int(sub.test_windows.min()),
            "max_valid_overlapping_windows": int(sub.test_windows.max()),
            "group_allan_median_px": float(sub.group_allan_deviation_px.median()),
            "difference_allan_median_px": float(sub.difference_allan_deviation_px.median()),
            "cross_covariance_median_px2": float(sub.cross_allan_covariance_px2.median()),
            "cross_fraction_median": float(sub.cross_fraction_of_mean_group_variance.median()),
            "positive_cross_partitions": int((sub.cross_allan_covariance_px2>0).sum()),
        })
    (OUT / "summary.json").write_text(json.dumps(payload, indent=2)+"\n", encoding="utf-8")
    plot(rows,cadence,OUT)
    print(pd.DataFrame(payload["summary"]).round(6).to_string(index=False))


if __name__ == "__main__":
    main()
