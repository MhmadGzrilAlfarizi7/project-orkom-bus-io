"""
Uji simulator arbitrasi bus.

Jalankan:  python -m pytest -v        (dari folder src/)
atau       python test_simulator.py
"""
from pathlib import Path

import pytest

from generate_workload import generate
from simulator import ALGORITHMS, Request, jain_index, load_workload, run_simulation

BASE_DIR = Path(__file__).resolve().parent.parent
WORKLOAD_DIR = BASE_DIR / "workloads"
WORKLOAD_FILES = sorted(WORKLOAD_DIR.glob("workload_*.csv"))


def order_of(res: dict) -> list[str]:
    return [r.request_id for r in res["completed_requests"]]


def start_of(res: dict, request_id: str) -> int:
    return next(r.start_cycle for r in res["completed_requests"] if r.request_id == request_id)


# =========================================================================== #
# 6 skenario fungsional utama (sesuai docs/spesifikasi_arsitektur.md bagian 7)
# =========================================================================== #
def test_1_single_access() -> None:
    """Skenario 1: akses tunggal dilayani tanpa delay tambahan (semua algoritma)."""
    for algo in ALGORITHMS:
        res = run_simulation([Request("R1", "P0_CPU", 0, 0, 3)], algorithm=algo)
        assert res["completed_requests"][0].start_cycle == 0
        assert res["completed_requests"][0].finish_cycle == 3
        assert res["avg_waiting_time"] == 0.0
        assert res["total_cycles"] == 3


def test_2_two_devices_simultaneous() -> None:
    """Skenario 2: P0 dan P2 meminta bersamaan -> P0 menang pada fixed priority."""
    reqs = [Request("R1", "P2_STORAGE", 2, 0, 2), Request("R2", "P0_CPU", 0, 0, 2)]
    res = run_simulation(reqs, algorithm="fixed_priority")
    assert order_of(res) == ["R2", "R1"]
    assert start_of(res, "R1") == 2  # P2 menunggu tepat satu transaksi P0


def test_3_burst_high_priority() -> None:
    """Skenario 3 (workload_2): aging menurunkan max-wait secara STRIK dan membatasi
    starvation prioritas rendah; harga yang dibayar: rata-rata tunggu CPU (P0) naik."""
    reqs = load_workload(WORKLOAD_DIR / "workload_2_burst_high.csv")
    fp = run_simulation(reqs, "fixed_priority", aging_threshold=5)
    ag = run_simulation(reqs, "priority_aging", aging_threshold=5)

    assert ag["max_waiting_time"] < fp["max_waiting_time"]            # 16 < 37
    assert ag["max_wait_low_priority"] < fp["max_wait_low_priority"]  # prioritas rendah terbantu
    assert ag["jain_fairness"] > fp["jain_fairness"]
    # trade-off yang harus jujur dilaporkan:
    assert ag["per_device"]["P0_CPU"]["avg_wait"] > fp["per_device"]["P0_CPU"]["avg_wait"]


def test_4_idle_condition() -> None:
    """Skenario 4: bus idle di antara request (kasus batas)."""
    reqs = [Request("R1", "P0_CPU", 0, 0, 2), Request("R2", "P1_DMA", 1, 5, 2)]
    res = run_simulation(reqs, algorithm="fixed_priority")
    idle = [c for c, dev in res["timeline"] if dev == "IDLE"]
    assert idle == [2, 3, 4]
    assert res["bus_utilization"] == pytest.approx(4 / 7, abs=1e-4)


def test_5_all_devices_simultaneous() -> None:
    """Skenario 5 (workload_3): P0-P3 meminta serentak di siklus 0, semua tetap selesai
    dan urutan grant awal sesuai aturan tiap algoritma."""
    reqs = load_workload(WORKLOAD_DIR / "workload_3_heavy_random.csv")
    at_zero = [r for r in reqs if r.arrival_cycle == 0]
    assert {r.device_id for r in at_zero} == {"P0_CPU", "P1_DMA", "P2_STORAGE", "P3_NETWORK"}

    for algo in ALGORITHMS:
        res = run_simulation(reqs, algorithm=algo, aging_threshold=5)
        assert len(res["completed_requests"]) == len(reqs)
    # grant pertama: P0 (R2) untuk fixed priority & aging
    assert order_of(run_simulation(reqs, "fixed_priority"))[0] == "R2"
    assert order_of(run_simulation(reqs, "priority_aging"))[0] == "R2"


def test_6_aging_activation_and_reset() -> None:
    """Skenario 6: P3 naik prioritas setelah menunggu >= threshold, lalu request P3
    berikutnya TIDAK mewarisi boost (counter reset)."""
    reqs = [
        Request("R1", "P0_CPU", 0, 0, 3),
        Request("R2", "P3_NETWORK", 3, 0, 2),
        Request("R3", "P0_CPU", 0, 2, 3),
        Request("R4", "P0_CPU", 0, 5, 3),
    ]
    fp = run_simulation(reqs, "fixed_priority", aging_threshold=2)
    ag = run_simulation(reqs, "priority_aging", aging_threshold=2)
    assert start_of(fp, "R2") == 9   # tanpa aging P3 paling akhir
    assert start_of(ag, "R2") == 6   # aging menyelipkannya sebelum R4 (aktivasi)

    # reset: request P3 baru (R5) harus kembali menunggu dari nol, bukan langsung menang
    reqs += [
        Request("R5", "P3_NETWORK", 3, 8, 2),
        Request("R6", "P0_CPU", 0, 8, 2),
        Request("R7", "P0_CPU", 0, 9, 2),
    ]
    ag2 = run_simulation(reqs, "priority_aging", aging_threshold=2)
    assert start_of(ag2, "R6") < start_of(ag2, "R5")
    assert start_of(ag2, "R7") < start_of(ag2, "R5")
    # butuh 3 level x threshold 2 = 6 siklus menunggu sebelum R5 setara P0
    assert ag2["completed_requests"][-1].request_id == "R5"
    assert start_of(ag2, "R5") - 8 >= 6


# =========================================================================== #
# Skenario tambahan: algoritma pembanding & kasus batas
# =========================================================================== #
def test_7_round_robin_rotation() -> None:
    """Round-robin bergilir antar perangkat dan FIFO di dalam perangkat yang sama."""
    reqs = [
        Request("A", "P0_CPU", 0, 0, 1),
        Request("B", "P0_CPU", 0, 0, 1),
        Request("C", "P1_DMA", 1, 0, 1),
        Request("D", "P2_STORAGE", 2, 0, 1),
    ]
    assert order_of(run_simulation(reqs, "round_robin")) == ["A", "C", "D", "B"]


def test_8_fifo_tie_break() -> None:
    """Prioritas sama & arrival sama -> urutan request_id."""
    reqs = [Request(i, "P1_DMA", 1, 0, 2) for i in ("C", "A", "B")]
    assert order_of(run_simulation(reqs, "fixed_priority")) == ["A", "B", "C"]


def test_9_idle_before_first_request() -> None:
    res = run_simulation([Request("R1", "P0_CPU", 0, 3, 2)], "fixed_priority")
    assert [d for _, d in res["timeline"][:3]] == ["IDLE"] * 3
    assert res["completed_requests"][0].waiting_time == 0


def test_10_minimum_duration_one_cycle() -> None:
    reqs = [Request("R1", "P0_CPU", 0, 0, 1), Request("R2", "P1_DMA", 1, 0, 1)]
    res = run_simulation(reqs, "priority_aging", aging_threshold=1)
    assert order_of(res) == ["R1", "R2"]
    assert res["total_cycles"] == 2


def test_11_empty_workload() -> None:
    for algo in ALGORITHMS:
        res = run_simulation([], algo)
        assert res["total_cycles"] == 0
        assert res["completed_requests"] == []
        assert res["throughput"] == 0.0


def test_12_huge_threshold_equals_fixed_priority() -> None:
    """Threshold sangat besar = aging tak pernah aktif = perilaku identik dengan baseline."""
    reqs = load_workload(WORKLOAD_DIR / "workload_3_heavy_random.csv")
    fp = run_simulation(reqs, "fixed_priority")
    ag = run_simulation(reqs, "priority_aging", aging_threshold=10_000)
    assert fp["timeline"] == ag["timeline"]


def test_13_smaller_threshold_never_worse_for_low_priority() -> None:
    """Pada workload burst, threshold lebih kecil tidak memperburuk max-wait prioritas rendah."""
    reqs = load_workload(WORKLOAD_DIR / "workload_2_burst_high.csv")
    low = [run_simulation(reqs, "priority_aging", th)["max_wait_low_priority"] for th in (1, 5, 20)]
    assert low[0] <= low[1] <= low[2]


# =========================================================================== #
# Invarian yang harus selalu benar (semua workload x semua algoritma)
# =========================================================================== #
@pytest.mark.parametrize("algo", ALGORITHMS)
@pytest.mark.parametrize("wf", WORKLOAD_FILES, ids=lambda p: p.stem)
def test_invariants_on_all_workloads(wf: Path, algo: str) -> None:
    reqs = load_workload(wf)
    res = run_simulation(reqs, algo, aging_threshold=5)
    done = res["completed_requests"]

    assert len(done) == len(reqs)                                     # semua selesai tepat sekali
    assert len({r.request_id for r in done}) == len(reqs)
    for r in done:
        assert r.start_cycle >= r.arrival_cycle                       # tidak dilayani sebelum tiba
        assert r.finish_cycle == r.start_cycle + r.duration_cycles
    # single-owner: tidak ada dua transaksi yang tumpang tindih
    spans = sorted((r.start_cycle, r.finish_cycle) for r in done)
    assert all(spans[i][1] <= spans[i + 1][0] for i in range(len(spans) - 1))
    # timeline: satu entri per siklus, jumlah siklus non-IDLE = total durasi
    assert [c for c, _ in res["timeline"]] == list(range(res["total_cycles"]))
    busy = sum(1 for _, d in res["timeline"] if d != "IDLE")
    assert busy == sum(r.duration_cycles for r in reqs)
    # work-conserving: total siklus identik antar algoritma
    other = run_simulation(reqs, "fixed_priority")
    assert res["total_cycles"] == other["total_cycles"]


def test_input_not_mutated() -> None:
    reqs = load_workload(WORKLOAD_DIR / "workload_2_burst_high.csv")
    run_simulation(reqs, "priority_aging")
    assert all(r.start_cycle is None and r.finish_cycle is None for r in reqs)


def test_deterministic_and_seeded_generator() -> None:
    reqs = load_workload(WORKLOAD_DIR / "workload_3_heavy_random.csv")
    assert run_simulation(reqs, "priority_aging")["timeline"] == run_simulation(reqs, "priority_aging")["timeline"]
    assert generate(20, seed=7) == generate(20, seed=7)
    assert generate(20, seed=7) != generate(20, seed=8)


# =========================================================================== #
# Validasi input
# =========================================================================== #
def test_validation_errors() -> None:
    ok = [Request("R1", "P0_CPU", 0, 0, 2)]
    with pytest.raises(ValueError):
        run_simulation(ok, "algoritma_ngawur")
    with pytest.raises(ValueError):
        run_simulation(ok, "priority_aging", aging_threshold=0)
    with pytest.raises(ValueError):
        run_simulation([Request("R1", "P0_CPU", 0, 0, 0)])           # durasi 0
    with pytest.raises(ValueError):
        run_simulation([Request("R1", "P0_CPU", -1, 0, 2)])          # prioritas negatif
    with pytest.raises(ValueError):
        run_simulation([Request("R1", "P0_CPU", 0, -1, 2)])          # arrival negatif
    with pytest.raises(ValueError):
        run_simulation(ok + [Request("R1", "P1_DMA", 1, 0, 2)])      # request_id duplikat


def test_load_workload_rejects_bad_csv(tmp_path: Path) -> None:
    bad_cols = tmp_path / "bad_cols.csv"
    bad_cols.write_text("request_id,device_id\nR1,P0_CPU\n")
    with pytest.raises(ValueError):
        load_workload(bad_cols)
    bad_val = tmp_path / "bad_val.csv"
    bad_val.write_text("request_id,device_id,priority,arrival_cycle,duration_cycles\nR1,P0_CPU,x,0,2\n")
    with pytest.raises(ValueError):
        load_workload(bad_val)


def test_jain_index_bounds() -> None:
    assert jain_index([5, 5, 5, 5]) == pytest.approx(1.0)
    assert jain_index([0, 0, 0]) == 1.0
    assert jain_index([10, 0, 0, 0]) == pytest.approx(0.25)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
