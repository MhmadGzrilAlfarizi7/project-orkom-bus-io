import csv
from pathlib import Path
from simulator import load_workload, run_simulation


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    results_dir = base_dir / "results"
    results_dir.mkdir(exist_ok=True)

    workload_files = [
        base_dir / "workloads" / "workload_1_balanced.csv",
        base_dir / "workloads" / "workload_2_burst_high.csv",
        base_dir / "workloads" / "workload_3_heavy_random.csv",
    ]

    summary_rows = []

    for wf in workload_files:
        if not wf.exists():
            print(f"[SKIP] File tidak ditemukan: {wf}")
            continue

        requests = load_workload(wf)
        print("=" * 65)
        print(f"Workload: {wf.name}")
        print("=" * 65)

        for algo in ("fixed_priority", "priority_aging"):
            res = run_simulation(
                requests,
                algorithm=algo,
                aging_threshold=5,
                starvation_limit=8,
            )
            print(f"  Algoritma        : {res['algorithm']}")
            print(f"  Total Siklus     : {res['total_cycles']}")
            print(f"  Avg Waiting Time : {res['avg_waiting_time']} siklus")
            print(f"  Max Waiting Time : {res['max_waiting_time']} siklus")
            print(f"  Throughput       : {res['throughput']} req/siklus")
            print(f"  Starvation (>=8) : {res['starvation_count']} request")
            print("-" * 65)

            summary_rows.append({
                "workload": wf.name,
                "algorithm": res["algorithm"],
                "total_cycles": res["total_cycles"],
                "avg_waiting_time": res["avg_waiting_time"],
                "max_waiting_time": res["max_waiting_time"],
                "throughput": res["throughput"],
                "starvation_count": res["starvation_count"],
            })

    out_file = results_dir / "summary_results.csv"
    with out_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "workload",
                "algorithm",
                "total_cycles",
                "avg_waiting_time",
                "max_waiting_time",
                "throughput",
                "starvation_count",
            ],
        )
        writer.writeheader()
        writer.writerows(summary_rows)

    print(f"\nHasil berhasil disimpan ke: {out_file}")


if __name__ == "__main__":
    main()
