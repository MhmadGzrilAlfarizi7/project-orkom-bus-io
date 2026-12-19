from __future__ import annotations

import argparse
import csv
from pathlib import Path

from simulator import ALGORITHMS, load_workload, run_simulation

SWEEP_THRESHOLDS = (1, 2, 3, 5, 8, 12, 20)

SUMMARY_FIELDS = [
    "workload", "algorithm", "total_cycles", "avg_waiting_time", "max_waiting_time",
    "p95_waiting_time", "throughput", "bus_utilization", "starvation_count",
    "max_wait_low_priority", "jain_fairness",
]


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    base = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workloads-dir", type=Path, default=base / "workloads")
    ap.add_argument("--results-dir", type=Path, default=base / "results")
    ap.add_argument("--algorithms", nargs="+", default=list(ALGORITHMS), choices=ALGORITHMS)
    ap.add_argument("--aging-threshold", type=int, default=5)
    ap.add_argument("--starvation-limit", type=int, default=8)
    ap.add_argument("--no-sweep", action="store_true", help="lewati sweep aging_threshold")
    ap.add_argument("--no-plots", action="store_true", help="lewati pembuatan grafik")
    args = ap.parse_args()

    args.results_dir.mkdir(exist_ok=True)
    workload_files = sorted(args.workloads_dir.glob("workload_*.csv"))
    if not workload_files:
        raise SystemExit(f"Tidak ada workload_*.csv di {args.workloads_dir}")

    summary, per_device_rows, per_request_rows, timeline_rows = [], [], [], []
    all_results: dict[str, dict[str, dict]] = {}

    for wf in workload_files:
        requests = load_workload(wf)
        print("=" * 72)
        print(f"Workload: {wf.name} ({len(requests)} request)")
        print("=" * 72)
        all_results[wf.name] = {}
        for algo in args.algorithms:
            res = run_simulation(requests, algo, args.aging_threshold, args.starvation_limit)
            all_results[wf.name][algo] = res
            print(f"  [{algo}] siklus={res['total_cycles']} avg={res['avg_waiting_time']} "
                  f"max={res['max_waiting_time']} p95={res['p95_waiting_time']} "
                  f"jain={res['jain_fairness']} max_low={res['max_wait_low_priority']} "
                  f"starv(>={args.starvation_limit})={res['starvation_count']}")

            summary.append({"workload": wf.name, "algorithm": algo,
                            **{k: res[k] for k in SUMMARY_FIELDS if k not in ("workload", "algorithm")}})
            for dev, st in res["per_device"].items():
                per_device_rows.append({"workload": wf.name, "algorithm": algo, "device_id": dev,
                                        "requests": st["requests"], "avg_wait": st["avg_wait"],
                                        "max_wait": st["max_wait"]})
            for r in res["completed_requests"]:
                per_request_rows.append({"workload": wf.name, "algorithm": algo,
                                         "request_id": r.request_id, "device_id": r.device_id,
                                         "priority": r.priority, "arrival_cycle": r.arrival_cycle,
                                         "start_cycle": r.start_cycle, "finish_cycle": r.finish_cycle,
                                         "waiting_time": r.waiting_time})
            for cycle, dev in res["timeline"]:
                timeline_rows.append({"workload": wf.name, "algorithm": algo, "cycle": cycle, "grant": dev})

    write_csv(args.results_dir / "summary_results.csv", SUMMARY_FIELDS, summary)
    write_csv(args.results_dir / "per_device_results.csv",
              ["workload", "algorithm", "device_id", "requests", "avg_wait", "max_wait"], per_device_rows)
    write_csv(args.results_dir / "per_request_results.csv",
              ["workload", "algorithm", "request_id", "device_id", "priority", "arrival_cycle",
               "start_cycle", "finish_cycle", "waiting_time"], per_request_rows)
    write_csv(args.results_dir / "timeline.csv", ["workload", "algorithm", "cycle", "grant"], timeline_rows)

    sweep_rows: list[dict] = []
    if not args.no_sweep:
        for wf in workload_files:
            requests = load_workload(wf)
            for th in SWEEP_THRESHOLDS:
                res = run_simulation(requests, "priority_aging", th, args.starvation_limit)
                p0 = res["per_device"].get("P0_CPU", {}).get("avg_wait", 0.0)
                sweep_rows.append({"workload": wf.name, "aging_threshold": th,
                                   "avg_waiting_time": res["avg_waiting_time"],
                                   "max_waiting_time": res["max_waiting_time"],
                                   "p0_avg_wait": p0,
                                   "max_wait_low_priority": res["max_wait_low_priority"],
                                   "jain_fairness": res["jain_fairness"]})
        write_csv(args.results_dir / "threshold_sweep.csv",
                  ["workload", "aging_threshold", "avg_waiting_time", "max_waiting_time",
                   "p0_avg_wait", "max_wait_low_priority", "jain_fairness"], sweep_rows)

    if not args.no_plots:
        import plots
        if plots.HAS_MPL:
            plots.plot_per_device_wait(all_results, args.results_dir / "plot_per_device_wait.png")
            for wl, by_algo in all_results.items():
                for algo, res in by_algo.items():
                    stem = wl.replace(".csv", "")
                    if "burst" in stem:  # timeline detail hanya untuk workload burst (contoh di laporan)
                        plots.plot_timeline(res, f"{stem} | {algo}",
                                            args.results_dir / f"plot_timeline_{algo}.png")
            if sweep_rows:
                plots.plot_sweep(sweep_rows, args.results_dir / "plot_threshold_sweep.png")
        else:
            print("[INFO] matplotlib tidak terpasang: grafik dilewati (pip install matplotlib).")

    print(f"\nHasil tersimpan di: {args.results_dir}")


if __name__ == "__main__":
    main()
