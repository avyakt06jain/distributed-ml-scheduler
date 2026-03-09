import sys
import os

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from job_generator import generate_jobs
from cluster import run_simulation
from metrics import MetricsCollector
import config

PLOTS_DIR = os.path.join(PROJECT_ROOT, "plots")
RESULTS_CSV = os.path.join(PROJECT_ROOT, "experiments", "results.csv")
POLICIES = ["round_robin", "least_loaded", "resource_aware"]
COLORS = ["#4C72B0", "#DD8452", "#55A868"]


def run_all(jobs_template, worker_configs):
    collector = MetricsCollector()
    all_worker_utils = {}

    for policy in POLICIES:
        print(f"\n{'='*55}")
        print(f"  Policy: {policy.upper()}")
        print(f"{'='*55}")

        completed_jobs, workers, sim_start, sim_end = run_simulation(
            policy, jobs_template, worker_configs
        )
        record = collector.record(policy, completed_jobs, workers, sim_start, sim_end)

        total_time = sim_end - sim_start
        all_worker_utils[policy] = {
            w.worker_id: w.utilization(total_time) for w in workers
        }

    return collector, all_worker_utils


def plot_completion_time(records, plots_dir):
    os.makedirs(plots_dir, exist_ok=True)

    policies = [r["policy"] for r in records]
    total_times = [r["total_time"] for r in records]
    avg_latencies = [r["avg_latency"] for r in records]
    avg_waits = [r["avg_wait_time"] for r in records]

    labels = [p.replace("_", "\n") for p in policies]
    x = np.arange(len(policies))
    width = 0.26

    fig, ax = plt.subplots(figsize=(9, 6))
    fig.patch.set_facecolor("#f8f9fa")
    ax.set_facecolor("#f8f9fa")

    b1 = ax.bar(x - width, total_times,    width, label="Makespan (total)", color=COLORS[0], edgecolor="white", linewidth=0.8)
    b2 = ax.bar(x,          avg_latencies, width, label="Avg job latency",  color=COLORS[1], edgecolor="white", linewidth=0.8)
    b3 = ax.bar(x + width,  avg_waits,     width, label="Avg wait time",    color=COLORS[2], edgecolor="white", linewidth=0.8)

    for bar in [*b1, *b2, *b3]:
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.3,
            f"{h:.1f}s",
            ha="center", va="bottom", fontsize=8, color="#333333",
        )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_ylabel("Simulated Time (seconds)", fontsize=11)
    ax.set_title("Completion Time vs Scheduling Policy", fontsize=13, fontweight="bold", pad=14)
    ax.legend(fontsize=10, framealpha=0.85)
    ax.grid(axis="y", linestyle="--", alpha=0.5, color="#cccccc")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(0, max(total_times) * 1.2)

    plt.tight_layout()
    out_path = os.path.join(plots_dir, "completion_time_plot.png")
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {out_path}")


def plot_worker_utilization(all_worker_utils, worker_configs, plots_dir):
    os.makedirs(plots_dir, exist_ok=True)

    worker_ids = [w["worker_id"] for w in worker_configs]
    worker_cpus = {w["worker_id"]: w["total_cpu"] for w in worker_configs}

    x = np.arange(len(worker_ids))
    width = 0.25
    offsets = [-width, 0, width]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("#f8f9fa")
    ax.set_facecolor("#f8f9fa")

    for idx, policy in enumerate(POLICIES):
        utils = [all_worker_utils[policy].get(wid, 0) for wid in worker_ids]
        bars = ax.bar(
            x + offsets[idx], utils, width,
            label=policy.replace("_", " ").title(),
            color=COLORS[idx],
            edgecolor="white", linewidth=0.8,
        )
        for bar, u in zip(bars, utils):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                u + 0.012,
                f"{u:.0%}",
                ha="center", va="bottom", fontsize=8, color="#333333",
            )

    cpu_labels = [f"{wid}\n(cpu={worker_cpus[wid]})" for wid in worker_ids]
    ax.set_xticks(x)
    ax.set_xticklabels(cpu_labels, fontsize=11)
    ax.set_ylabel("CPU Utilization", fontsize=11)
    ax.set_ylim(0, 1.2)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.set_title("Worker Utilization by Scheduling Policy", fontsize=13, fontweight="bold", pad=14)
    ax.legend(fontsize=10, framealpha=0.85)
    ax.grid(axis="y", linestyle="--", alpha=0.5, color="#cccccc")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    out_path = os.path.join(plots_dir, "worker_utilization_plot.png")
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {out_path}")


def main():
    print("Generating workload...")
    jobs = generate_jobs(
        num_jobs=config.NUM_JOBS,
        cpu_min=config.JOB_CPU_MIN,
        cpu_max=config.JOB_CPU_MAX,
        duration_min=config.JOB_DURATION_MIN,
        duration_max=config.JOB_DURATION_MAX,
        seed=config.RANDOM_SEED,
    )
    print(f"Generated {len(jobs)} jobs.")

    collector, all_worker_utils = run_all(jobs, config.WORKER_CONFIGS)

    collector.print_summary()
    collector.save_csv(RESULTS_CSV)

    print("\nGenerating plots...")
    plot_completion_time(collector.records, PLOTS_DIR)
    plot_worker_utilization(all_worker_utils, config.WORKER_CONFIGS, PLOTS_DIR)
    print("Done.")


if __name__ == "__main__":
    main()
