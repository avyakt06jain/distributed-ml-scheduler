# Distributed ML Training Scheduler Simulator

A Python simulation of how machine learning training jobs are scheduled across a heterogeneous distributed compute cluster. Models three scheduling policies and compares their performance using a discrete-event simulation engine.

```
         +----------------+
         |   Scheduler    |
         +-------+--------+
                 |
     +-----------+-----------+
     |           |           |
+----+----+ +----+----+ +----+----+
|Worker 1 | |Worker 2 | |Worker 3 |
| cpu = 4 | | cpu = 2 | | cpu = 6 |
+---------+ +---------+ +---------+
```

## Motivation

Poor scheduling in distributed ML infrastructure leads to idle machines, long job queues, and wasted GPU/CPU resources. This project simulates a cluster scheduler to explore how different assignment strategies affect makespan, job latency, and per-worker utilization across heterogeneous machines.

## Project Structure

```
distributed-ml-scheduler/
├── config.py             # Cluster and workload configuration
├── job.py                # Job data model
├── job_generator.py      # Synthetic workload generator
├── worker.py             # WorkerNode with parallel CPU slot tracking
├── scheduler.py          # Round Robin, Least Loaded, Resource Aware policies
├── cluster.py            # Discrete-event simulation engine
├── metrics.py            # Metrics collection and CSV export
├── experiments/
│   ├── run_experiment.py # Main runner: simulates all policies, saves plots
│   └── results.csv       # Output metrics (generated)
├── plots/
│   ├── completion_time_plot.png     # (generated)
│   └── worker_utilization_plot.png  # (generated)
├── requirements.txt
└── README.md
```

## Scheduling Policies

| Policy | Strategy |
|---|---|
| **Round Robin** | Assigns jobs sequentially across workers, cycling through the list |
| **Least Loaded** | Assigns to the worker with the lowest current CPU load |
| **Resource Aware** | Assigns to the worker with the most available CPU capacity |

## System Design

**Discrete-Event Simulation (DES):** Rather than using real `time.sleep()`, the engine runs a priority min-heap of `(finish_time, job, worker)` events. Virtual time advances to the next event — the full experiment runs in milliseconds.

**Parallel Worker Capacity:** Each `WorkerNode` tracks running jobs via a min-heap of CPU release times. `can_fit()` lazily drains completed slots at the current virtual time, accurately modeling parallel job execution within CPU limits.

**Heterogeneous Cluster:** Workers have different CPU capacities (`cpu=4`, `cpu=2`, `cpu=6`), creating the imbalanced environment where scheduling policy choices have measurable impact.

## Setup

```bash
pip install -r requirements.txt
```

## Running

```bash
python experiments/run_experiment.py
```

Works from any directory. Outputs:

- Console: per-job dispatch events + summary table
- `experiments/results.csv` — metrics per policy
- `plots/completion_time_plot.png` — makespan, avg latency, avg wait time
- `plots/worker_utilization_plot.png` — per-worker CPU utilization by policy

## Configuration

Edit `config.py` to adjust the cluster or workload:

```python
WORKER_CONFIGS = [
    {"worker_id": "worker_1", "total_cpu": 4},
    {"worker_id": "worker_2", "total_cpu": 2},
    {"worker_id": "worker_3", "total_cpu": 6},
]

NUM_JOBS = 50
JOB_CPU_MIN, JOB_CPU_MAX = 1, 4
JOB_DURATION_MIN, JOB_DURATION_MAX = 1, 5  # simulated seconds
```

## Example Results

```
Policy             Total(s)   AvgLat(s)    Utilization
============================================================
round_robin        34.26      13.16        89.6%
least_loaded       34.26      13.16        89.6%
resource_aware     36.33      12.57        84.5%
============================================================
```

CSV output (`experiments/results.csv`):

| policy | total_time | avg_latency | avg_wait_time | utilization | num_jobs |
|---|---|---|---|---|---|
| round_robin | 34.26 | 13.16 | 10.08 | 0.896 | 50 |
| least_loaded | 34.26 | 13.16 | 10.08 | 0.896 | 50 |
| resource_aware | 36.33 | 12.57 | 9.48 | 0.845 | 50 |

## Key Observations

- **Round Robin** and **Least Loaded** achieve identical makespan on this workload — both distribute jobs fairly across the 3-worker cluster.
- **Resource Aware** reduces average job latency (12.57s vs 13.16s) by routing jobs to workers with more CPU headroom, reducing wait time for CPU-heavy jobs. Its slightly higher makespan reflects how it concentrates load on the largest worker (`worker_3`, cpu=6).
- All policies reach >84% cluster utilization, indicating the DES engine accurately captures parallel execution within CPU constraints.
