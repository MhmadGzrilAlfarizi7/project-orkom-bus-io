"""Pembuatan grafik hasil eksperimen (opsional; butuh matplotlib)."""
from __future__ import annotations

from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:  # grafik bersifat opsional
    HAS_MPL = False

COLORS = {"fixed_priority": "#d9534f", "round_robin": "#5b8def", "priority_aging": "#2e9e5b"}
DEV_COLORS = {"P0_CPU": "#4c78a8", "P1_DMA": "#f58518", "P2_STORAGE": "#54a24b",
              "P3_NETWORK": "#b279a2", "IDLE": "#dddddd"}


def plot_per_device_wait(results: dict[str, dict[str, dict]], out: Path) -> None:
    """results[workload][algorithm] = hasil run_simulation. Bar: rata-rata tunggu per perangkat."""
    wls = list(results)
    fig, axes = plt.subplots(1, len(wls), figsize=(4.2 * len(wls), 3.8), sharey=False)
    if len(wls) == 1:
        axes = [axes]
    for ax, wl in zip(axes, wls):
        algos = list(results[wl])
        devices = sorted({d for a in algos for d in results[wl][a]["per_device"]})
        width = 0.8 / len(algos)
        for i, a in enumerate(algos):
            vals = [results[wl][a]["per_device"].get(d, {}).get("avg_wait", 0) for d in devices]
            xs = [j + i * width for j in range(len(devices))]
            ax.bar(xs, vals, width, label=a, color=COLORS.get(a))
        ax.set_xticks([j + width * (len(algos) - 1) / 2 for j in range(len(devices))])
        ax.set_xticklabels([d.split("_")[0] for d in devices])
        ax.set_title(wl.replace(".csv", ""), fontsize=9)
        ax.set_ylabel("rata-rata waktu tunggu (siklus)")
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def plot_timeline(result: dict, title: str, out: Path) -> None:
    """Gantt sederhana: siapa memegang Grant tiap siklus."""
    tl = result["timeline"]
    fig, ax = plt.subplots(figsize=(10, 1.6))
    for cycle, dev in tl:
        ax.barh(0, 1, left=cycle, color=DEV_COLORS.get(dev, "#999"), edgecolor="white", linewidth=0.3)
    ax.set_yticks([])
    ax.set_xlim(0, len(tl))
    ax.set_xlabel("siklus")
    ax.set_title(title, fontsize=9)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in DEV_COLORS.values()]
    ax.legend(handles, [d.split("_")[0] for d in DEV_COLORS], ncol=5, fontsize=6,
              loc="upper center", bbox_to_anchor=(0.5, -0.45))
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def plot_sweep(rows: list[dict], out: Path) -> None:
    """rows: hasil sweep aging_threshold. Kurva trade-off CPU (P0) vs prioritas rendah."""
    wls = sorted({r["workload"] for r in rows})
    fig, axes = plt.subplots(1, len(wls), figsize=(4.2 * len(wls), 3.6), sharey=False)
    if len(wls) == 1:
        axes = [axes]
    for ax, wl in zip(axes, wls):
        sub = sorted((r for r in rows if r["workload"] == wl), key=lambda r: r["aging_threshold"])
        xs = [r["aging_threshold"] for r in sub]
        ax.plot(xs, [r["p0_avg_wait"] for r in sub], "o-", label="P0 CPU: avg tunggu", color="#4c78a8")
        ax.plot(xs, [r["max_wait_low_priority"] for r in sub], "s-", label="max tunggu prioritas rendah", color="#b279a2")
        ax.set_xscale("log")
        ax.set_xticks(xs)
        ax.set_xticklabels([str(x) for x in xs], fontsize=7)
        ax.set_xlabel("aging_threshold (siklus)")
        ax.set_title(wl.replace(".csv", ""), fontsize=9)
    axes[0].set_ylabel("siklus")
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)
