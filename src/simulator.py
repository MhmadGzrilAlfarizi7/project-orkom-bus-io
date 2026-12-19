"""
Simulator arbitrasi bus (non-preemptive) berbasis siklus diskret.

Algoritma yang didukung:
  - fixed_priority : prioritas tetap (baseline)
  - round_robin    : giliran melingkar antar perangkat (alternatif pembanding)
  - priority_aging : prioritas + aging (desain usulan / kontribusi orisinal)

Semua waktu dalam satuan SIKLUS ABSTRAK, bukan waktu fisik (ns/detik).
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

ALGORITHMS = ("fixed_priority", "round_robin", "priority_aging")
REQUIRED_COLUMNS = ("request_id", "device_id", "priority", "arrival_cycle", "duration_cycles")


@dataclass
class Request:
    request_id: str
    device_id: str
    priority: int
    arrival_cycle: int
    duration_cycles: int
    start_cycle: int | None = None
    finish_cycle: int | None = None

    @property
    def waiting_time(self) -> int:
        if self.start_cycle is None:
            return 0
        return self.start_cycle - self.arrival_cycle


# --------------------------------------------------------------------------- #
# Input
# --------------------------------------------------------------------------- #
def load_workload(filepath: str | Path) -> list[Request]:
    """Membaca file CSV workload ke list Request dengan validasi dasar."""
    requests: list[Request] = []
    with open(filepath, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{filepath}: kolom wajib hilang: {missing}")
        for line_no, row in enumerate(reader, start=2):
            try:
                req = Request(
                    request_id=row["request_id"].strip(),
                    device_id=row["device_id"].strip(),
                    priority=int(row["priority"]),
                    arrival_cycle=int(row["arrival_cycle"]),
                    duration_cycles=int(row["duration_cycles"]),
                )
            except (ValueError, TypeError, AttributeError) as exc:
                raise ValueError(f"{filepath} baris {line_no}: data tidak valid ({exc})") from exc
            requests.append(req)
    return requests


def _validate(requests: list[Request], algorithm: str, aging_threshold: int,
              starvation_limit: int) -> None:
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Algoritma tidak dikenal: {algorithm!r}. Pilihan: {ALGORITHMS}")
    if algorithm == "priority_aging" and aging_threshold < 1:
        raise ValueError("aging_threshold harus >= 1 (threshold 0 akan mematikan aging secara diam-diam)")
    if starvation_limit < 1:
        raise ValueError("starvation_limit harus >= 1")
    seen: set[str] = set()
    for r in requests:
        if r.request_id in seen:
            raise ValueError(f"request_id duplikat: {r.request_id}")
        seen.add(r.request_id)
        if r.priority < 0:
            raise ValueError(f"{r.request_id}: priority harus >= 0")
        if r.arrival_cycle < 0:
            raise ValueError(f"{r.request_id}: arrival_cycle harus >= 0")
        if r.duration_cycles < 1:
            raise ValueError(f"{r.request_id}: duration_cycles harus >= 1")


# --------------------------------------------------------------------------- #
# Pemilihan pemenang arbitrasi (satu fungsi per algoritma)
# --------------------------------------------------------------------------- #
def _pick_fixed_priority(ready: list[Request]) -> Request:
    return min(ready, key=lambda r: (r.priority, r.arrival_cycle, r.request_id))


def _effective_priority(r: Request, cycle: int, aging_threshold: int) -> int:
    """Prioritas efektif = prioritas dasar dikurangi 1 level tiap `aging_threshold`
    siklus menunggu (batas bawah 0). Aging counter bersifat per-request, sehingga
    otomatis ter-reset (mulai dari 0) pada request berikutnya setelah dilayani."""
    boost = (cycle - r.arrival_cycle) // aging_threshold
    return max(0, r.priority - boost)


def _pick_priority_aging(ready: list[Request], cycle: int, aging_threshold: int) -> Request:
    return min(
        ready,
        key=lambda r: (_effective_priority(r, cycle, aging_threshold), r.arrival_cycle, r.request_id),
    )


def _pick_round_robin(ready: list[Request], device_order: list[str], last_idx: int) -> tuple[Request, int]:
    """Mulai dari perangkat setelah pemenang terakhir; ambil request tertua (FIFO)
    milik perangkat pertama yang punya request menunggu."""
    n = len(device_order)
    for k in range(1, n + 1):
        idx = (last_idx + k) % n
        dev = device_order[idx]
        cands = [r for r in ready if r.device_id == dev]
        if cands:
            return min(cands, key=lambda r: (r.arrival_cycle, r.request_id)), idx
    raise RuntimeError("ready tidak kosong tetapi tidak ada kandidat")  # tidak mungkin terjadi


# --------------------------------------------------------------------------- #
# Metrik
# --------------------------------------------------------------------------- #
def _percentile(values: list[int], pct: float) -> int:
    """Nearest-rank percentile."""
    if not values:
        return 0
    ordered = sorted(values)
    rank = max(1, math.ceil(pct / 100 * len(ordered)))
    return ordered[rank - 1]


def jain_index(values: list[float]) -> float:
    """Jain's fairness index: 1 = semua nilai sama, 1/n = sangat tidak merata."""
    if not values:
        return 1.0
    s = sum(values)
    sq = sum(v * v for v in values)
    if sq == 0:
        return 1.0
    return (s * s) / (len(values) * sq)


def _per_device_stats(completed: list[Request]) -> dict[str, dict]:
    waits: dict[str, list[int]] = {}
    for r in completed:
        waits.setdefault(r.device_id, []).append(r.waiting_time)
    return {
        dev: {
            "requests": len(w),
            "avg_wait": round(sum(w) / len(w), 2),
            "max_wait": max(w),
        }
        for dev, w in sorted(waits.items())
    }


# --------------------------------------------------------------------------- #
# Simulasi
# --------------------------------------------------------------------------- #
def run_simulation(
    requests: list[Request],
    algorithm: str = "fixed_priority",
    aging_threshold: int = 5,
    starvation_limit: int = 8,
    low_priority_min: int = 2,
) -> dict:
    """
    Menjalankan simulasi arbitrasi bus (non-preemptive, single-owner).

    low_priority_min: request dengan priority >= nilai ini dianggap 'prioritas rendah'
    (default 2 = P2_STORAGE dan P3_NETWORK) untuk metrik max_wait_low_priority.
    """
    _validate(requests, algorithm, aging_threshold, starvation_limit)

    # salin agar objek input tidak termutasi
    not_arrived = sorted(
        (Request(r.request_id, r.device_id, r.priority, r.arrival_cycle, r.duration_cycles)
         for r in requests),
        key=lambda r: (r.arrival_cycle, r.request_id),
    )
    device_order = sorted({r.device_id for r in requests})
    rr_last_idx = -1

    ready: list[Request] = []
    completed: list[Request] = []
    timeline: list[tuple[int, str]] = []  # (cycle, device_id atau 'IDLE')

    total_requests = len(not_arrived)
    next_arrival = 0
    cycle = 0
    busy_remaining = 0
    active: Request | None = None

    while len(completed) < total_requests:
        # 1) request yang tiba pada siklus ini masuk antrean
        while next_arrival < total_requests and not_arrived[next_arrival].arrival_cycle == cycle:
            ready.append(not_arrived[next_arrival])
            next_arrival += 1

        # 2) bus sibuk: pemegang Grant meneruskan transfer
        if busy_remaining > 0 and active is not None:
            timeline.append((cycle, active.device_id))
            busy_remaining -= 1
            if busy_remaining == 0:
                active.finish_cycle = cycle + 1
                completed.append(active)
                active = None
            cycle += 1
            continue

        # 3) bus bebas: arbitrasi
        if ready:
            if algorithm == "fixed_priority":
                chosen = _pick_fixed_priority(ready)
            elif algorithm == "priority_aging":
                chosen = _pick_priority_aging(ready, cycle, aging_threshold)
            else:  # round_robin
                chosen, rr_last_idx = _pick_round_robin(ready, device_order, rr_last_idx)
            ready.remove(chosen)
            chosen.start_cycle = cycle
            timeline.append((cycle, chosen.device_id))
            busy_remaining = chosen.duration_cycles - 1
            if busy_remaining == 0:
                chosen.finish_cycle = cycle + 1
                completed.append(chosen)
            else:
                active = chosen
        else:
            timeline.append((cycle, "IDLE"))

        cycle += 1

    total_cycles = cycle
    waits = [r.waiting_time for r in completed]
    low_waits = [r.waiting_time for r in completed if r.priority >= low_priority_min]
    per_device = _per_device_stats(completed)
    busy_cycles = sum(r.duration_cycles for r in completed)

    return {
        "algorithm": algorithm,
        "total_cycles": total_cycles,
        "completed_requests": completed,
        "avg_waiting_time": round(sum(waits) / len(waits), 2) if waits else 0.0,
        "max_waiting_time": max(waits) if waits else 0,
        "p95_waiting_time": _percentile(waits, 95),
        "throughput": round(len(completed) / total_cycles, 4) if total_cycles > 0 else 0.0,
        "bus_utilization": round(busy_cycles / total_cycles, 4) if total_cycles > 0 else 0.0,
        "starvation_count": sum(1 for w in waits if w >= starvation_limit),
        "max_wait_low_priority": max(low_waits) if low_waits else 0,
        "jain_fairness": round(jain_index([d["avg_wait"] for d in per_device.values()]), 4),
        "per_device": per_device,
        "timeline": timeline,
        "params": {
            "aging_threshold": aging_threshold if algorithm == "priority_aging" else None,
            "starvation_limit": starvation_limit,
            "low_priority_min": low_priority_min,
        },
    }
