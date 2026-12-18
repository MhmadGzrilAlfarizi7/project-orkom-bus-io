import csv
from dataclasses import dataclass
from pathlib import Path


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


def load_workload(filepath: str | Path) -> list[Request]:
    """Membaca file CSV workload ke dalam list objek Request."""
    requests: list[Request] = []
    with open(filepath, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            requests.append(
                Request(
                    request_id=row["request_id"].strip(),
                    device_id=row["device_id"].strip(),
                    priority=int(row["priority"]),
                    arrival_cycle=int(row["arrival_cycle"]),
                    duration_cycles=int(row["duration_cycles"]),
                )
            )
    return requests


def run_simulation(
    requests: list[Request],
    algorithm: str = "fixed_priority",
    aging_threshold: int = 5,
    starvation_limit: int = 8,
) -> dict:
    """
    Menjalankan simulasi arbitrasi bus (non-preemptive).
    algorithm: 'fixed_priority' atau 'priority_aging'
    """
    pending_all = [
        Request(
            request_id=r.request_id,
            device_id=r.device_id,
            priority=r.priority,
            arrival_cycle=r.arrival_cycle,
            duration_cycles=r.duration_cycles,
        )
        for r in requests
    ]
    pending_all.sort(key=lambda r: (r.arrival_cycle, r.request_id))

    ready_queue: list[Request] = []
    completed: list[Request] = []
    timeline: list[tuple[int, str]] = []  # (cycle, device_id atau 'IDLE')

    current_cycle = 0
    bus_busy_timer = 0
    active_request: Request | None = None
    total_requests = len(pending_all)

    while len(completed) < total_requests:
        arrived = [r for r in pending_all if r.arrival_cycle == current_cycle]
        ready_queue.extend(arrived)
        pending_all = [r for r in pending_all if r.arrival_cycle != current_cycle]

        if bus_busy_timer > 0 and active_request is not None:
            timeline.append((current_cycle, active_request.device_id))
            bus_busy_timer -= 1
            if bus_busy_timer == 0:
                active_request.finish_cycle = current_cycle + 1
                completed.append(active_request)
                active_request = None
            current_cycle += 1
            continue

        if ready_queue:
            if algorithm == "fixed_priority":
                ready_queue.sort(key=lambda r: (r.priority, r.arrival_cycle, r.request_id))
            elif algorithm == "priority_aging":
                def effective_priority(r: Request) -> tuple[int, int, str]:
                    wait = current_cycle - r.arrival_cycle
                    boost = wait // aging_threshold if aging_threshold > 0 else 0
                    eff_prio = max(0, r.priority - boost)
                    return (eff_prio, r.arrival_cycle, r.request_id)

                ready_queue.sort(key=effective_priority)
            else:
                raise ValueError(f"Algoritma tidak dikenal: {algorithm}")

            active_request = ready_queue.pop(0)
            active_request.start_cycle = current_cycle
            timeline.append((current_cycle, active_request.device_id))

            bus_busy_timer = active_request.duration_cycles - 1
            if bus_busy_timer == 0:
                active_request.finish_cycle = current_cycle + 1
                completed.append(active_request)
                active_request = None
        else:
            timeline.append((current_cycle, "IDLE"))

        current_cycle += 1

    total_cycles = current_cycle
    waits = [r.waiting_time for r in completed]
    avg_wait = sum(waits) / len(waits) if waits else 0.0
    max_wait = max(waits) if waits else 0
    throughput = len(completed) / total_cycles if total_cycles > 0 else 0.0
    starvation_count = sum(1 for w in waits if w >= starvation_limit)

    return {
        "algorithm": algorithm,
        "total_cycles": total_cycles,
        "completed_requests": completed,
        "avg_waiting_time": round(avg_wait, 2),
        "max_waiting_time": max_wait,
        "throughput": round(throughput, 4),
        "starvation_count": starvation_count,
        "timeline": timeline,
    }


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    workload_files = [
        base_dir / "workloads" / "workload_1_balanced.csv",
        base_dir / "workloads" / "workload_2_burst_high.csv",
        base_dir / "workloads" / "workload_3_heavy_random.csv",
    ]

    for wf in workload_files:
        if not wf.exists():
            print(f"[SKIP] File tidak ditemukan: {wf}")
            continue

        requests = load_workload(wf)
        print("=" * 65)
        print(f"Workload: {wf.name}")
        print("=" * 65)

        for algo in ("fixed_priority", "priority_aging"):
            res = run_simulation(requests, algorithm=algo, aging_threshold=5, starvation_limit=8)
            print(f"  Algoritma         : {res['algorithm']}")
            print(f"  Total Siklus      : {res['total_cycles']}")
            print(f"  Avg Waiting Time  : {res['avg_waiting_time']} siklus")
            print(f"  Max Waiting Time  : {res['max_waiting_time']} siklus")
            print(f"  Throughput        : {res['throughput']} req/siklus")
            print(f"  Starvation (>=8)  : {res['starvation_count']} request")
            print("-" * 65)


if __name__ == "__main__":
    main()
