import csv


class MetricsCollector:
    def __init__(self):
        self.records = []

    def record(self, policy, jobs, workers, sim_start, sim_end):
        total_time = sim_end - sim_start
        latencies = [j.latency() for j in jobs if j.latency() is not None]
        wait_times = [j.wait_time() for j in jobs if j.wait_time() is not None]

        total_possible_cpu_time = sum(w.total_cpu for w in workers) * total_time
        actual_cpu_time = sum(j.cpu_required * j.duration for j in jobs)
        utilization = actual_cpu_time / total_possible_cpu_time if total_possible_cpu_time > 0 else 0

        avg_latency = sum(latencies) / len(latencies) if latencies else 0
        avg_wait = sum(wait_times) / len(wait_times) if wait_times else 0

        record = {
            "policy": policy,
            "total_time": round(total_time, 2),
            "avg_latency": round(avg_latency, 2),
            "avg_wait_time": round(avg_wait, 2),
            "utilization": round(utilization, 3),
            "num_jobs": len(jobs),
        }
        self.records.append(record)
        return record

    def save_csv(self, filepath):
        if not self.records:
            return
        fieldnames = list(self.records[0].keys())
        with open(filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.records)
        print(f"Results saved to {filepath}")

    def print_summary(self):
        print("\n" + "=" * 60)
        print(f"{'Policy':<18} {'Total(s)':<10} {'AvgLat(s)':<12} {'Utilization'}")
        print("=" * 60)
        for r in self.records:
            print(
                f"{r['policy']:<18} {r['total_time']:<10} {r['avg_latency']:<12} {r['utilization']:.1%}"
            )
        print("=" * 60)
