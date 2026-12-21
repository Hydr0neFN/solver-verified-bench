#!/usr/bin/env python3
"""Draw the README figures from figures.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))

# Palette shared by all repos. OURS = our result; STOCK = baseline.
OURS, OURS_LIGHT, OURS_PALE = "#f47230", "#f9a77e", "#fcd3be"
STOCK, STOCK_DARK = "#8c8c8c", "#555555"
BLUE, SKY, GREEN, PURPLE = "#0072b2", "#56b4e9", "#009e73", "#cc79a7"
INK, MUTED = "#222222", "#666666"

plt.rcParams.update({
    "font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11,
    "axes.edgecolor": "#cccccc", "axes.labelcolor": MUTED, "text.color": INK,
    "xtick.color": MUTED, "ytick.color": INK, "figure.dpi": 150, "savefig.dpi": 150,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "font.family": "DejaVu Sans",
})


def clean(ax, grid="x"):
    ax.grid(axis=grid, color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def finish(fig, name, source, y=-0.06):
    fig.text(0.01, y, source, fontsize=8.5, color=MUTED, ha="left", va="top")
    fig.savefig(HERE / name, bbox_inches="tight", pad_inches=0.2, facecolor="white")
    plt.close(fig)

d = D["tier_means"]
fig, ax = plt.subplots(figsize=(8, 5))
h = 0.27
names = {"1": "tier 1, baseline", "2": "tier 2, hard", "3": "tier 3, rule induction"}
for k, (tier, color) in enumerate(zip("123", (OURS_PALE, OURS_LIGHT, OURS))):
    y = [i + (k - 1) * h for i in range(len(d["models"]))]
    vals = d["tiers"][tier]
    ax.barh(y, vals, height=h, color=color, label=names[tier])
    for yy, v in zip(y, vals):
        ax.text(v + 1, yy, f"{v:g}", va="center", fontsize=9)
ax.set_yticks(range(len(d["models"])), d["models"])
ax.invert_yaxis()
ax.set_xlim(0, 112)
ax.set_xticks(range(0, 101, 20))
ax.set_xlabel("mean score, %")
ax.set_title("Tier 1 barely separated the models; tier 3 spread them from 15 to 85 %", loc="left", x=-0.3, pad=28)
ax.legend(loc="lower left", bbox_to_anchor=(-0.3, 1.0), ncol=3, frameon=False, fontsize=10)
clean(ax)
finish(fig, "tier-means.png",
       "Runs of 2026-08-30, from results/scores-tier*.json. Models had a shell and ran code: model plus tools.")
