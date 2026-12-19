"""
Generator workload acak berbenih (seeded) agar eksperimen dapat diulang persis.

Contoh:
    python generate_workload.py --seed 42 --n 30 --out ../workloads/workload_4_seeded_random.csv
"""
from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

DEVICES = [("P0_CPU", 0), ("P1_DMA", 1), ("P2_STORAGE", 2), ("P3_NETWORK", 3)]


def generate(n: int, seed: int, max_gap: int = 5, min_dur: int = 2, max_dur: int = 4,
             weights: tuple[float, ...] = (0.4, 0.3, 0.15, 0.15)) -> list[dict]:
    """Interarrival acak 0..max_gap siklus (rata-rata ~max_gap/2); durasi rata-rata 3 siklus,
    sehingga max_gap=5 memberi beban mendekati jenuh (kontensi ada tetapi antrean tidak meledak).
    Default weights: perangkat prioritas tinggi lebih sering meminta bus."""
    rng = random.Random(seed)
    rows, cycle = [], 0
    for i in range(1, n + 1):
        cycle += rng.randint(0, max_gap)
        dev, prio = rng.choices(DEVICES, weights=weights, k=1)[0]
        rows.append({
            "request_id": f"R{i}", "device_id": dev, "priority": prio,
            "arrival_cycle": cycle, "duration_cycles": rng.randint(min_dur, max_dur),
        })
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--max-gap", type=int, default=5)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    rows = generate(a.n, a.seed, a.max_gap)
    with a.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Tersimpan: {a.out} ({len(rows)} request, seed={a.seed})")


if __name__ == "__main__":
    main()
