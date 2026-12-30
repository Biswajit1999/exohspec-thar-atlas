"""Build light-theme explanatory figures from privacy-reviewed derivatives."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from exohspec_thar.science import (  # noqa: E402
    ScienceMetrics,
    _save_annotated_detector,
    _save_diagnostics,
    _save_emission_absorption_concept,
    _save_registration,
)


def _save_orientation_figure(display_image: np.ndarray, output: Path) -> None:
    """Show arbitrary display coordinates, not a validated dispersion axis."""
    fig, ax = plt.subplots(figsize=(9, 7), constrained_layout=True)
    ax.imshow(display_image, origin="upper", cmap="gray", vmin=0, vmax=1,
              aspect="auto", extent=(0, 1, 0, 1))
    ax.set(xlabel="Normalized display X", ylabel="Normalized display Y",
           title="Measured detector format — wavelength direction unassigned")
    fig.savefig(output, dpi=150, facecolor="white")
    plt.close(fig)


def main() -> None:
    figures = ROOT / "report" / "figures"
    web_assets = ROOT / "web" / "assets"
    figures.mkdir(parents=True, exist_ok=True)
    web_assets.mkdir(parents=True, exist_ok=True)

    # This display-ready image is already a privacy-reviewed derivative of the
    # measured HDR signal-rate product; no raw FITS header or geometry is used.
    with Image.open(web_assets / "hdr-spectrum.webp") as source:
        grayscale_top_origin = np.asarray(source.convert("L"), dtype=np.float32) / 255.0
    # Remove the embedded display label and convert top-origin raster rows to
    # the lower-origin detector convention used by the annotation routine.
    grayscale_top_origin = grayscale_top_origin[:-90, :]
    grayscale = np.flipud(grayscale_top_origin)

    _save_annotated_detector(grayscale, figures / "annotated-detector-map.png")
    _save_orientation_figure(grayscale_top_origin, figures / "detector-orientation.png")
    shutil.copyfile(figures / "detector-orientation.png", figures / "measured-blue-red-status.png")
    _save_emission_absorption_concept(figures / "emission-vs-absorption.png")

    payload = json.loads((ROOT / "report" / "data" / "science-metrics.json").read_text(encoding="utf-8"))
    metrics = ScienceMetrics(**payload)
    _save_diagnostics(metrics, figures / "detector-diagnostics.png")
    _save_registration(metrics, figures / "registration-shifts.png")

    for name in (
        "annotated-detector-map.png",
        "detector-orientation.png",
        "measured-blue-red-status.png",
        "emission-vs-absorption.png",
        "detector-diagnostics.png",
        "registration-shifts.png",
    ):
        shutil.copy2(figures / name, web_assets / name)

    plt.close("all")


if __name__ == "__main__":
    main()
