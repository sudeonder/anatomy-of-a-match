"""Charts for the Results section, in the page's pastel palette.

  assets/chart-provenance.webp   top match from own patient, and accuracy with the
                                 slide or the patient left out (BRACS slides)
  assets/chart-severity.webp     MAE@1 on BRACS and PANDA

The numbers are Tables 2 and 4 of the paper. Run:  python tools/make_charts.py
Needs matplotlib and pillow; uses Arial when it is installed.
"""
from pathlib import Path
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / "assets"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
                     "font.size": 11.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.linewidth": 0.8})
BLUE, DEEP, GREY, ORANGE, INK, GRID = "#7DAFDD", "#4F8BC9", "#B9BFC6", "#E59A6F", "#16365C", "#E3E7EB"

SYSTEMS = ["UNI2-h", "Virchow2", "H-optimus-1", "Prov-GigaPath", "CONCH v1.5",
           "TITAN", "GigaPath-slide", "DenseNet-121", "ColorHist"]
Y = [0, 1, 2, 3, 4, 5.35, 6.35, 7.7, 8.7]          # gaps between tile encoders, slide encoders, controls
IS_CTRL = [False] * 7 + [True] * 2
OWN = [58.7, 52.5, 60.7, 58.1, 57.2, 65.4, 58.5, 47.5, 19.6]
ACC_SLIDE = [.426, .444, .446, .450, .464, .512, .442, .393, .289]
ACC_PATIENT = [.347, .340, .360, .371, .378, .452, .331, .305, .238]
MAE_BRACS = [1.21, 1.22, 1.24, 1.17, 1.10, 0.72, 1.27, 1.32, 1.68]
MAE_PANDA = [1.48, 1.42, 1.29, 1.41, 1.26, 1.13, 1.42, 1.84, 2.31]


def base(ax, title):
    ax.set_ylim(9.4, -1.0)
    ax.set_title(title, fontsize=12, fontweight="bold", color=INK, pad=8)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def save(fig, name, width=2000):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=260, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    plt.close(fig)
    im = Image.open(buf).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(ASSETS / name, quality=90, method=6)
    print(name, im.size)


def provenance():
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.5), sharey=True, gridspec_kw={"width_ratios": [1, 1.25], "wspace": 0.07})
    base(a, "Top match from the query's own patient (%)")
    a.barh(Y, OWN, height=0.55, color=[GREY if c else BLUE for c in IS_CTRL])
    for y, v in zip(Y, OWN):
        a.text(v + 1.2, y, f"{v:.1f}", va="center", fontsize=10.5, color="#222")
    a.set_xlim(0, 78)
    a.set_xticks([0, 20, 40, 60])
    a.set_yticks(Y)
    a.set_yticklabels(SYSTEMS)
    base(b, "Top-1 accuracy")
    b.axvline(.269, color="#555", lw=1, ls=(0, (3, 3)))
    b.text(.273, -0.52, "majority class", fontsize=9.5, color="#555", va="center")
    for y, s, p in zip(Y, ACC_SLIDE, ACC_PATIENT):
        b.plot([p, s], [y, y], color=GREY, lw=3, solid_capstyle="round", zorder=1)
    b.scatter(ACC_SLIDE, Y, s=70, facecolor="white", edgecolor=ORANGE, linewidth=2.2, zorder=3, label="query slide left out")
    b.scatter(ACC_PATIENT, Y, s=80, color=DEEP, zorder=3, label="patient left out")
    b.set_xlim(.2, .56)
    b.set_xticks([.2, .3, .4, .5])
    b.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False, fontsize=11, handletextpad=0.3, columnspacing=1.6)
    save(fig, "chart-provenance.webp")


def severity():
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.3), sharey=True, gridspec_kw={"wspace": 0.07})
    for ax, vals, med, title in ((axes[0], MAE_BRACS, 1.60, "BRACS, patient left out"),
                                 (axes[1], MAE_PANDA, 1.45, "PANDA, center left out")):
        base(ax, title)
        ax.barh(Y, vals, height=0.55, color=[GREY if c else BLUE for c in IS_CTRL])
        ax.axvline(med, color="#555", lw=1, ls=(0, (3, 3)))
        ax.text(med + 0.03, -0.52, "median grade", fontsize=9.5, color="#555", va="center")
        for y, v in zip(Y, vals):
            ax.text(2.78, y, f"{v:.2f}", va="center", ha="right", fontsize=10.5, color="#222")
        ax.set_xlim(0, 2.8)
        ax.set_xticks([0, 1, 2])
    axes[0].set_yticks(Y)
    axes[0].set_yticklabels(SYSTEMS)
    fig.supxlabel("MAE@1: severity grades between the query and its top result (lower is better)", fontsize=11, y=-0.04)
    save(fig, "chart-severity.webp")


if __name__ == "__main__":
    provenance()
    severity()
