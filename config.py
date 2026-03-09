NUM_WORKERS = 3

WORKER_CONFIGS = [
    {"worker_id": "worker_1", "total_cpu": 4},
    {"worker_id": "worker_2", "total_cpu": 2},
    {"worker_id": "worker_3", "total_cpu": 6},
]

NUM_JOBS = 50
JOB_CPU_MIN = 1
JOB_CPU_MAX = 4
JOB_DURATION_MIN = 1
JOB_DURATION_MAX = 5

RANDOM_SEED = 42

RESULTS_CSV = "experiments/results.csv"
PLOTS_DIR = "plots"
