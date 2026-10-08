#!/usr/bin/env python3
"""Figures 1 and 2 of the revised manuscript, drawn from the tables written by
analyze_benchmarks.py.  usage: python3 make_figures.py <tables_dir> <figure_dir>

Figure 1 is a dot plot on a logarithmic axis (individual stages as dots, mean as a black tick),
Figure 2 a 100% stacked bar chart of the cycle and time accounting. All text is 9 pt or larger at
the printed width of 174 mm (6.85 in)."""
import os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.transforms as mtransforms
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

TAB, FIG = sys.argv[1], sys.argv[2]
os.makedirs(FIG, exist_ok=True)
FS = 9.0
plt.rcParams.update({
    "font.family": "Liberation Sans", "font.size": FS, "axes.titlesize": 10,
    "axes.labelsize": 9.5, "xtick.labelsize": FS, "ytick.labelsize": FS,
    "legend.fontsize": FS, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
    "ytick.major.width": 0.0, "svg.fonttype": "none", "pdf.fonttype": 42,
})
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
COL = {"cuda": "#2a78d6", "cudampi": "#eb6834", "mpi": "#1baf7a", "apt": "#eda100",
       "m3": "#e87ba4"}
FAMILY = {"cuda": "cuda", "cudampi": "cudampi", "mpi72": "mpi", "mpi48": "mpi",
          "mpi96": "mpi", "mpi": "mpi", "apt": "apt", "m3": "m3"}
LEG = [("cuda", "2024.3 source build, CUDA, thread-MPI"),
       ("cudampi", "2024.3 source build, CUDA + Open MPI"),
       ("mpi", "2024.3 source build, Open MPI, CPU only"),
       ("apt", "2021.4 Ubuntu package, CPU only"),
       ("m3", "2024.3 source build, OpenMP, CPU only")]


def save(fig, stem):
    """PNG (300 dpi), PDF and LZW TIFF (600 dpi), flattened to RGB on white and without tool metadata."""
    from PIL import Image
    png = os.path.join(FIG, stem + ".png")
    tif = os.path.join(FIG, stem + ".tif")
    fig.savefig(png, dpi=300, facecolor="white", metadata={"Software": None})
    fig.savefig(os.path.join(FIG, stem + ".pdf"), facecolor="white",
                metadata={"Creator": None, "Producer": None})
    fig.savefig(tif, dpi=600, facecolor="white", pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)
    for path, kw in ((png, {"dpi": (300, 300)}), (tif, {"compression": "tiff_lzw", "dpi": (600, 600)})):
        im = Image.open(path)
        im.load()
        if im.mode != "RGB":
            flat = Image.new("RGB", im.size, (255, 255, 255))
            flat.paste(im, mask=im.getchannel("A") if "A" in im.getbands() else None)
            im = flat
        im.save(path, **kw)


# ------------------------------------------------------------------ Figure 1
runs = pd.read_csv(os.path.join(TAB, "S2_all_runs.csv"))
mel = runs[runs.system == "melittin"]
ROWS = [  # runtime, build_key, row label
    ("A100", "cuda", "CUDA"), ("A100", "cudampi", "CUDA + MPI"), ("A100", "apt", "Package"),
    ("L4", "cuda", "CUDA"), ("L4", "cudampi", "CUDA + MPI"), ("L4", "apt", "Package"),
    ("T4", "cuda", "CUDA"), ("T4", "cudampi", "CUDA + MPI"), ("T4", "apt", "Package"),
    ("TPU v2 host", "mpi72", "MPI 72 × 1"), ("TPU v2 host", "mpi48", "MPI 48 × 2"),
    ("TPU v2 host", "mpi96", "MPI 96 × 1"), ("TPU v2 host", "apt", "Package"),
    ("CPU", "mpi", "MPI 4 × 2"), ("CPU", "apt", "Package"),
    ("Apple M3 laptop", "m3", "OpenMP"),
]
GROUPS = [("A100", "A100 GPU\nruntime"), ("L4", "L4 GPU\nruntime"), ("T4", "T4 GPU\nruntime"),
          ("TPU v2 host", "TPU v2\nruntime\n(host CPU)"), ("CPU", "CPU\nruntime"),
          ("Apple M3 laptop", "Apple M3\nlaptop")]
ypos, y, prev = [], 0.0, None
for rt, bk, lab in ROWS:
    if prev is not None and rt != prev:
        y += 0.75
    ypos.append(y)
    y += 1.0
    prev = rt
ypos = np.array(ypos)

fig, axes = plt.subplots(1, 2, figsize=(6.85, 6.3), sharey=True, gridspec_kw={"wspace": 0.10})
for ax, stages, title, letter in [
        (axes[0], ["prod1", "prod2"], "Production, 2 fs, NPT", "a"),
        (axes[1], ["eq1", "eq2"], "Equilibration, 1 fs, NVT", "b")]:
    for (rt, bk, lab), yy in zip(ROWS, ypos):
        v = mel[(mel.runtime == rt) & (mel.build_key == bk) & (mel.stage.isin(stages))].ns_day
        v = v.dropna().values
        if len(v) == 0:
            continue
        c = COL[FAMILY[bk]]
        ax.hlines(yy, v.min(), v.max(), color=c, linewidth=2.0, zorder=2)
        ax.scatter(v, np.full(len(v), yy), s=34, facecolor=c, edgecolor="white", linewidth=0.9,
                   zorder=3)
        m = v.mean()
        ax.plot([m, m], [yy - 0.32, yy + 0.32], color=INK, linewidth=1.6, zorder=4,
                solid_capstyle="butt")
        ax.text(v.max() * 1.16, yy, "%.1f" % m, va="center", ha="left", color=INK, fontsize=FS)
    ax.set_xscale("log")
    ax.set_xlim(4, 1300)
    ax.set_xticks([5, 10, 20, 50, 100, 200, 500])
    ax.set_xticklabels(["5", "10", "20", "50", "100", "200", "500"])
    ax.xaxis.grid(True, color=GRID, linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(INK2)
    ax.set_xlabel("Throughput (ns/day, logarithmic axis)")
    ax.set_title(title, loc="left", color=INK, pad=5)
    ax.text(-0.02, 1.012, letter, transform=ax.transAxes, fontsize=11.5, fontweight="bold",
            ha="right", va="bottom")
axes[0].set_yticks(ypos)
axes[0].set_yticklabels([lab for _, _, lab in ROWS])
axes[0].invert_yaxis()
axes[0].tick_params(axis="y", length=0, pad=4)
btr = mtransforms.blended_transform_factory(fig.transFigure, axes[0].transData)
for rt, glabel in GROUPS:
    idx = [i for i, r in enumerate(ROWS) if r[0] == rt]
    fig.text(0.012, ypos[idx].mean(), glabel, transform=btr, ha="left", va="center",
             fontsize=FS, fontweight="bold", color=INK, linespacing=1.15)
handles = [Patch(facecolor=COL[k], edgecolor="none", label=l) for k, l in LEG]
handles.append(Line2D([0], [0], marker="o", linestyle="none", markerfacecolor=INK2,
                      markeredgecolor="white", markersize=6.5, label="Single stage"))
handles.append(Line2D([0], [0], marker="|", linestyle="none", color=INK, markersize=10,
                      markeredgewidth=1.6, label="Mean (value printed)"))
fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False,
           bbox_to_anchor=(0.52, -0.005), handlelength=1.3, columnspacing=1.4)
fig.subplots_adjust(left=0.33, right=0.985, top=0.955, bottom=0.215)
save(fig, "Figure1_melittin_throughput")

# ------------------------------------------------------------------ Figure 2
bd = pd.read_csv(os.path.join(TAB, "S5_wall_time_breakdown.csv"))
bd = bd.rename(columns={"Neighbour search": "Neighbor search"})
CATS = [("CPU force computation", "#2a78d6"), ("CPU waiting for GPU", "#eb6834"),
        ("GPU task launch", "#1baf7a"),
        ("Update, constraints, buffer operations", "#eda100"),
        ("Neighbor search", "#e87ba4"), ("Other", "#008300")]
SYS = [("melittin", "Melittin membrane\nsystem\n(22,741 atoms)"),
       ("benchRIB", "benchRIB\n(2.04 million\natoms)"),
       ("benchPEP-h", "benchPEP-h\n(12.5 million\natoms)")]
order, labels, ys, y = [], [], [], 0.0
for k, (s, _) in enumerate(SYS):
    if k:
        y += 0.8
    for rt in ["A100", "L4", "T4"]:
        r = bd[(bd.system == s) & (bd.runtime == rt)]
        if r.empty:
            continue
        order.append(r.iloc[0])
        labels.append(rt)
        ys.append(y)
        y += 1.0
ys = np.array(ys)
fig, ax = plt.subplots(figsize=(6.85, 4.5))
for r, yy in zip(order, ys):
    left = 0.0
    tot = sum(r[c] for c, _ in CATS)
    for c, col in CATS:
        w = 100.0 * r[c] / tot
        ax.barh(yy, w, left=left, height=0.68, color=col, edgecolor="white", linewidth=1.0,
                zorder=2)
        if w >= 10:
            ax.text(left + w / 2, yy, "%.0f%%" % w, ha="center", va="center", fontsize=FS,
                    color="white" if col in ("#2a78d6", "#008300") else INK)
        left += w
    ax.text(102, yy, "%.1f ns/day" % r.ns_day if r.ns_day >= 1 else "%.2f ns/day" % r.ns_day,
            va="center", ha="left", fontsize=FS, color=INK)
ax.set_yticks(ys)
ax.set_yticklabels(labels)
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xticks([0, 20, 40, 60, 80, 100])
ax.set_xlabel("Share of wall-clock time (%)")
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
for k, (s, glabel) in enumerate(SYS):
    yy = ys[3 * k:3 * k + 3].mean()
    ax.text(-0.075, yy, glabel, transform=ax.get_yaxis_transform(), ha="right", va="center",
            fontsize=FS, fontweight="bold", linespacing=1.15)
handles = [Patch(facecolor=col, edgecolor="none", label=c) for c, col in CATS]
fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False,
           bbox_to_anchor=(0.5, -0.01), handlelength=1.3, columnspacing=1.6)
fig.subplots_adjust(left=0.25, right=0.84, top=0.98, bottom=0.25)
save(fig, "Figure2_walltime_breakdown")
print("figures written to", FIG)
