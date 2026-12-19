"""Membuat docs/diagram_blok.png (diagram blok arsitektur arbitrasi bus). Jalankan: python diagram_blok.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(11, 6.2))
ax.set_xlim(0, 110); ax.set_ylim(0, 62); ax.axis("off")


def box(x, y, w, h, text, fc="#eef3fb", ec="#33507a", fs=8.5, bold=False, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1",
                                fc=fc, ec=ec, lw=1.3, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal")


def arrow(p1, p2, text=None, color="#333", both=False, off=(0, 1.2)):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="<|-|>" if both else "-|>",
                                 mutation_scale=11, lw=1.2, color=color))
    if text:
        ax.text((p1[0] + p2[0]) / 2 + off[0], (p1[1] + p2[1]) / 2 + off[1], text,
                ha="center", fontsize=7.5, color=color)


# master devices
devs = ["P0  CPU\n(prioritas 0)", "P1  DMA\n(prioritas 1)", "P2  Storage\n(prioritas 2)", "P3  Network\n(prioritas 3)"]
ys = [44, 33, 22, 11]
ax.text(11, 58, "Master devices", ha="center", fontsize=10, fontweight="bold")
for d, y in zip(devs, ys):
    box(2, y, 18, 8, d, fc="#fdf1e3", ec="#b36b00")

# arbiter
ax.add_patch(FancyBboxPatch((40, 9), 40, 46, boxstyle="round,pad=0.4,rounding_size=1.5",
                            fc="#f6fbf6", ec="#2e7d32", lw=1.8))
ax.text(60, 57.5, "Arbiter Unit", ha="center", fontsize=10, fontweight="bold")
box(43, 44, 34, 8, "Request latch\n(Req_0 .. Req_3, antrean menunggu)", fc="#ffffff", ec="#2e7d32")
box(43, 32, 34, 9.5, "Aging counter x4  [HANYA desain usulan]\nwait counter + boost level per perangkat\neff_prio = max(0, prio - boost)",
    fc="#e8f5e9", ec="#2e7d32", ls="--", fs=7.8)
box(43, 21, 34, 8, "Logika pemilih pemenang\nFixed Priority | Round-Robin | Priority+Aging", fc="#ffffff", ec="#2e7d32", fs=8)
box(43, 11, 34, 7, "Grant register + busy timer\n(Gnt_0 .. Gnt_3, non-preemptive)", fc="#ffffff", ec="#2e7d32", fs=8)
arrow((60, 44), (60, 41.7)); arrow((60, 32), (60, 29.2)); arrow((60, 21), (60, 18.2))

# req / gnt lines
for y in ys:
    arrow((20.5, y + 5.5), (39.5, y + 5.5), None, color="#b36b00")
ax.text(30, 56, "Req_0..Req_3", ha="center", fontsize=8, color="#b36b00", fontweight="bold")
for y in ys:
    arrow((39.5, y + 2.5), (20.5, y + 2.5), None, color="#2e7d32")
ax.text(30, 4.8, "Gnt_0..Gnt_3", ha="center", fontsize=8, color="#2e7d32", fontweight="bold")

# shared bus
ax.add_patch(plt.Rectangle((88, 5), 6, 50, fc="#dfe6ee", ec="#33507a", lw=1.5))
ax.text(91, 30, "SHARED SYSTEM BUS\n(single-owner)", rotation=90, ha="center", va="center",
        fontsize=9, fontweight="bold", color="#33507a")
arrow((80, 14.5), (87.5, 14.5), "bus grant\ncontrol", off=(0, 2.3))
ax.text(55, 1.2, "Data / Address: master yang memegang Grant mengemudikan bus selama duration_cycles",
        ha="center", fontsize=7.8, style="italic")
ax.text(55, -1.8, "Waktu dalam siklus abstrak. Kotak putus-putus = komponen tambahan desain usulan.",
        ha="center", fontsize=7.5, color="#555")
fig.savefig("diagram_blok.png", dpi=170, bbox_inches="tight")
