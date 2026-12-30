"""Draw original pen-style ThAr physics schematics; no measured geometry.

Rebuild the conceptual figures shared by the README, report and website.
The strokes are vector-like line art rasterized with Matplotlib.
"""
from pathlib import Path
import shutil

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon

ROOT = Path(__file__).resolve().parents[1]
INK = "#26364a"
ACCENT = "#946346"
PAPER = "#fffcf4"


def canvas():
    fig, ax = plt.subplots(figsize=(9, 4.2), dpi=140)
    fig.patch.set_facecolor(PAPER)
    ax.set(xlim=(0, 10), ylim=(0, 4.5), aspect="equal")
    ax.set_axis_off()
    fig.subplots_adjust(left=.025, right=.975, top=.97, bottom=.03)
    return fig, ax


def line(ax, x, y, **kw):
    artist, = ax.plot(x, y, color=kw.pop("color", INK), lw=kw.pop("lw", 1.6), **kw)
    artist.set_sketch_params(.9, 70, 2.0)


def label(ax, x, y, s, **kw):
    ax.text(x, y, s, fontsize=11, color=kw.pop("color", INK),
            family="DejaVu Serif", style="italic", **kw)


def arrow(ax, a, b, color=INK):
    item = FancyArrowPatch(a, b, arrowstyle="->", mutation_scale=13,
                          linewidth=1.5, color=color)
    item.set_sketch_params(.8, 60, 2.2)
    ax.add_patch(item)


def save(fig, name):
    dest = ROOT / "web" / "assets" / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, facecolor=PAPER, dpi=140)
    plt.close(fig)
    report = ROOT / "report" / "figures"
    report.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(dest, report / name)


def lamp():
    fig, ax = canvas()
    # Generic cross-sectional geometry only; no hardware dimensions.
    line(ax, [1.0, 7.2, 7.2, 1.0, 1.0], [.9, .9, 3.5, 3.5, .9], lw=1.8)
    line(ax, [7.02, 7.02], [.9, 3.5], lw=1)
    # Hollow cathode cutaway and ring-like anode section.
    ax.add_patch(Polygon([[1.7, 1.3], [4.1, 1.3], [4.1, 1.78],
                          [2.3, 1.78], [2.3, 2.62], [4.1, 2.62],
                          [4.1, 3.1], [1.7, 3.1]], closed=True,
                         facecolor="#d9d4c9", edgecolor=INK, hatch="///", lw=1.3))
    for y in (1.15, 2.91):
        ax.add_patch(Polygon([[5.5, y], [5.8, y], [5.8, y+.34], [5.5, y+.34]],
                             closed=True, edgecolor=INK, facecolor="#e3d9ca", lw=1.3))
    line(ax, [1.7, .65, .65], [2.2, 2.2, .45])
    line(ax, [5.65, 5.65], [1.15, .45])
    label(ax, .7, .18, "− cathode", ha="center")
    label(ax, 5.65, .18, "+ anode", ha="center")
    label(ax, 2.3, 4.05, "thorium-bearing hollow cathode")
    arrow(ax, (3.0, 3.92), (3.05, 3.13))
    label(ax, 4.6, 3.72, "low-pressure Ar")
    label(ax, 7.4, 3.35, "window")
    arrow(ax, (7.7, 3.2), (7.18, 2.75))
    for y in (1.95, 2.2, 2.45):
        arrow(ax, (4.0, y), (5.15, y), ACCENT)
        arrow(ax, (7.25, y), (8.65, y), ACCENT)
    line(ax, [8.75, 8.75], [1.35, 2.02], lw=4)
    line(ax, [8.75, 8.75], [2.38, 3.05], lw=4)
    label(ax, 8.75, 1.1, "slit", ha="center")
    label(ax, 8.12, 2.83, "light", color=ACCENT, ha="center")
    save(fig, "concept-thar-lamp.png")


def excitation():
    fig, ax = canvas()
    label(ax, .35, 4.13, "1. Sputtering")
    label(ax, 3.75, 4.13, "2. Excitation")
    label(ax, 7.0, 4.13, "3. Emission")
    for x in (3.4, 6.65):
        line(ax, [x, x], [.5, 3.85], color="#b9b3a6", lw=.8, ls="--")
    line(ax, [.55, .55], [1.1, 3.55], lw=5)
    for y in (1.35, 1.85, 2.35, 2.85, 3.35):
        line(ax, [.3, .52], [y-.15, y], lw=1)
    label(ax, .37, .65, "Th cathode")
    arrow(ax, (2.65, 3.05), (.72, 2.47))
    label(ax, 2.2, 3.25, "Ar⁺", ha="center")
    arrow(ax, (.7, 2.3), (2.9, 1.65), ACCENT)
    label(ax, 1.55, 1.25, "Th atom", color=ACCENT)
    label(ax, 4.6, 3.18, "energetic e⁻", ha="center")
    arrow(ax, (4.05, 2.93), (5.03, 2.02))
    ax.scatter([5.25], [1.89], s=520, facecolor="none", edgecolor=INK, lw=1.5)
    label(ax, 5.25, 1.85, "Th*", ha="center", va="center")
    label(ax, 4.92, .8, "collision", ha="center")
    line(ax, [7.2, 9.5], [3.05, 3.05])
    line(ax, [7.2, 9.5], [1.25, 1.25])
    label(ax, 7.55, 3.22, "Eᵤ")
    label(ax, 7.55, 1.42, "Eₗ")
    arrow(ax, (8.2, 2.97), (8.2, 1.38))
    label(ax, 8.45, 2.1, "hν", color=ACCENT)
    label(ax, 8.35, .65, "Eᵤ − Eₗ = hν", ha="center")
    save(fig, "concept-thar-emission-process.png")


if __name__ == "__main__":
    lamp()
    excitation()
