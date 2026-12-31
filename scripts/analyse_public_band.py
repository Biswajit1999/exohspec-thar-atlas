"""Audit the public, compressed strongest-band profiles, not raw FITS pixels."""
import argparse
import hashlib
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EXPOSURES = ("30 s", "60 s", "120 s", "180 s")
CAP = 1.35


def audit(data):
    x = np.asarray(data["coordinate"], dtype=float)
    series = {k: np.asarray(data["series"][k], dtype=float) for k in (*EXPOSURES, "HDR")}
    if x.ndim != 1 or len(x) == 0 or not np.all(np.diff(x) > 0):
        raise ValueError("Expected increasing one-dimensional public coordinates")
    if any(v.shape != x.shape or not np.isfinite(v).all() for v in series.values()):
        raise ValueError("All profiles must be finite, with the same coordinate")
    h = series["HDR"]
    rows = []
    for name, profile in series.items():
        delta = profile - h
        cap = profile >= CAP - 1e-9
        mask = ~((h >= CAP - 1e-9) | cap)
        rows.append({
            "profile": name,
            "equal_to_hdr_at_exported_precision": int(np.count_nonzero(delta == 0)),
            "display_capped_bins": int(cap.sum()),
            "median_relative_rate": float(np.median(profile)),
            "rmse_to_hdr_all_bins": float(np.sqrt(np.mean(delta**2))),
            "rmse_to_hdr_jointly_uncapped_bins": (
                float(np.sqrt(np.mean(delta[mask]**2))) if mask.any() else None
            ),
        })
    changed = np.flatnonzero(series["180 s"] != h)
    result = {
        "n_bins": len(x),
        "display_cap": CAP,
        "profiles": rows,
        "hdr_vs_180s_changed_bins": [
            {"normalized_coordinate": float(x[i]), "hdr": float(h[i]),
             "180s": float(series["180 s"][i]), "difference": float(h[i] - series["180 s"][i])}
            for i in changed
        ],
        "scope": "Rounded, compressed public detector-band rates; not native pixels, "
                 "calibrated wavelengths, a saturation map or an independent HDR validation.",
    }
    return result


def plot(data, result, output):
    x = np.asarray(data["coordinate"])
    colors = ["#6485a3", "#d08c45", "#568a6a", "#9a6790", "#123c48"]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), layout="constrained")
    for name, color in zip((*EXPOSURES, "HDR"), colors):
        y = np.asarray(data["series"][name])
        for ax in axes[:2]:
            ax.plot(x, y, label=name, color=color, linewidth=1.1,
                    linestyle="--" if name == "HDR" else "-")
    axes[0].set(xlabel="Normalized detector coordinate", ylabel="Relative signal rate",
                yscale="log", title="A. Same selected detector band")
    axes[0].legend(fontsize=8)
    axes[1].set(xlim=(.30, .36), xlabel="Normalized detector coordinate",
                ylabel="Relative signal rate", title="B. Dominant feature complex")
    axes[1].axhline(CAP, ls=":", color="black", lw=1, label="Export cap")
    axes[1].legend(fontsize=8)
    rows = result["profiles"][:-1]
    equal = [row["equal_to_hdr_at_exported_precision"] for row in rows]
    bars = axes[2].bar(EXPOSURES, equal, color=colors[:4])
    axes[2].bar_label(bars, labels=[f"{e}/{result['n_bins']}" for e in equal], padding=3)
    axes[2].set(ylim=(0, result["n_bins"] * 1.14), ylabel="Bins exactly equal to HDR",
                title="C. Equality of rounded exports")
    fig.suptitle("Public profile audit — compressed detector-space data, not native centroids")
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "web/data/spectrum-profiles.json")
    parser.add_argument("--output", type=Path, default=ROOT / "results/public-band-audit")
    args = parser.parse_args()
    raw = args.input.read_bytes()
    data = json.loads(raw)
    result = audit(data)
    result["input_sha256"] = hashlib.sha256(raw).hexdigest()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    plot(data, result, args.output / "band_audit.png")


if __name__ == "__main__":
    main()
