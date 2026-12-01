"""Plot the reported Figure 3 values on two independent axes."""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build/fig3_replot.png")
    args = parser.parse_args()
    with (ROOT / "results/fig3_fidelity.csv").open(encoding="utf-8-sig", newline="") as stream:
        results = list(csv.DictReader(stream))
    methods = [row for row in results if row["method"] != "Clean"]
    labels = [row["method"] for row in methods]
    positions = list(range(len(labels)))

    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(8.2, 3.8), layout="constrained")
    plot_specs = (
        ("ssim_mean", "SSIM (higher is better)", "#245c92", (0.82, 0.945)),
        ("lpips_mean", "LPIPS (lower is better)", "#21785c", (0.155, 0.286)),
    )
    for ax, (field, label, color, bounds) in zip(axes, plot_specs, strict=True):
        ax.set_xlabel(label)
        ax.set_xlim(*bounds)
        ax.xaxis.grid(True, color="#d8dce1", linewidth=0.65)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        for y, row in enumerate(methods):
            x = float(row[field])
            mark_size = 68 if row["method"] == "IRFP" else 46
            ax.scatter(x, y, s=mark_size, color=color, edgecolors="white", linewidths=0.8, zorder=3)
            ax.annotate(f"{x:.4f}", (x, y), xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=8, color=color)
    axes[0].set_yticks(positions, labels)
    axes[0].set_ylim(len(labels) - 0.5, -0.5)
    fig.suptitle("Reported image fidelity on 191 initially correct OpenCLIP images", fontsize=11, weight="bold")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=200, facecolor="white")
    plt.close(fig)
    print(f"Saved Figure 3 value replot to {args.output}")


if __name__ == "__main__":
    main()
