from pathlib import Path
from simulator import Request, load_workload, run_simulation


def test_1_single_access() -> None:
    """Skenario 1: Akses tunggal tanpa delay tambahan."""
    reqs = [Request("R1", "P0_CPU", 0, 0, 3)]
    res = run_simulation(reqs, algorithm="fixed_priority")
    assert res["completed_requests"][0].start_cycle == 0
    assert res["avg_waiting_time"] == 0.0
    print("[PASS] Skenario 1: Akses tunggal")


def test_2_two_devices_simultaneous() -> None:
    """Skenario 2: Dua perangkat bersamaan (P0 harus menang atas P2)."""
    reqs = [
        Request("R1", "P2_STORAGE", 2, 0, 2),
        Request("R2", "P0_CPU", 0, 0, 2),
    ]
    res = run_simulation(reqs, algorithm="fixed_priority")
    order = [r.device_id for r in res["completed_requests"]]
    assert order == ["P0_CPU", "P2_STORAGE"], f"Urutan salah: {order}"
    print("[PASS] Skenario 2: Dua perangkat bersamaan")


def test_3_burst_high_priority() -> None:
    """Skenario 3: Burst prioritas tinggi (workload_2) — aging menekan max wait."""
    base_dir = Path(__file__).resolve().parent.parent
    wf = base_dir / "workloads" / "workload_2_burst_high.csv"
    reqs = load_workload(wf)

    res_fp = run_simulation(reqs, algorithm="fixed_priority", aging_threshold=5, starvation_limit=8)
    res_ag = run_simulation(reqs, algorithm="priority_aging", aging_threshold=5, starvation_limit=8)

    assert res_ag["max_waiting_time"] <= res_fp["max_waiting_time"]
    print(
        f"[PASS] Skenario 3: Burst high | "
        f"FP max_wait={res_fp['max_waiting_time']}, Aging max_wait={res_ag['max_waiting_time']}"
    )


def test_4_idle_condition() -> None:
    """Skenario 4: Kondisi idle di antara request."""
    reqs = [
        Request("R1", "P0_CPU", 0, 0, 2),
        Request("R2", "P1_DMA", 1, 5, 2),
    ]
    res = run_simulation(reqs, algorithm="fixed_priority")
    idle_cycles = [c for c, dev in res["timeline"] if dev == "IDLE"]
    assert idle_cycles == [2, 3, 4], f"Siklus idle tidak sesuai: {idle_cycles}"
    print("[PASS] Skenario 4: Kondisi idle")


def test_5_all_devices_simultaneous() -> None:
    """Skenario 5: Semua perangkat meminta serentak di siklus 0 (workload_3)."""
    base_dir = Path(__file__).resolve().parent.parent
    wf = base_dir / "workloads" / "workload_3_heavy_random.csv"
    reqs = load_workload(wf)

    res = run_simulation(reqs, algorithm="priority_aging", aging_threshold=5)
    assert len(res["completed_requests"]) == len(reqs)
    print(f"[PASS] Skenario 5: Semua perangkat serentak ({len(reqs)} request selesai)")


def test_6_aging_activation() -> None:
    """Skenario 6: Aktivasi aging menaikkan prioritas perangkat rendah."""
    reqs = [
        Request("R1", "P0_CPU", 0, 0, 3),
        Request("R2", "P3_NETWORK", 3, 0, 2),
        Request("R3", "P0_CPU", 0, 2, 3),
        Request("R4", "P0_CPU", 0, 5, 3),
    ]
    res_ag = run_simulation(reqs, algorithm="priority_aging", aging_threshold=2)
    p3_req = [r for r in res_ag["completed_requests"] if r.device_id == "P3_NETWORK"][0]
    assert p3_req.start_cycle == 6, f"P3 seharusnya dilayani di siklus 6, dapat {p3_req.start_cycle}"
    print("[PASS] Skenario 6: Aktivasi batas aging")


if __name__ == "__main__":
    test_1_single_access()
    test_2_two_devices_simultaneous()
    test_3_burst_high_priority()
    test_4_idle_condition()
    test_5_all_devices_simultaneous()
    test_6_aging_activation()
    print("\nSemua 6 skenario uji fungsional LULUS.")
