import random
import time
from job import Job


def generate_jobs(num_jobs, cpu_min, cpu_max, duration_min, duration_max, seed=42):
    rng = random.Random(seed)
    jobs = []
    base_time = time.time()

    for i in range(num_jobs):
        cpu = rng.randint(cpu_min, cpu_max)
        memory = rng.randint(1, 8)
        duration = round(rng.uniform(duration_min, duration_max), 2)
        submission_time = base_time + rng.uniform(0, 2)

        jobs.append(Job(
            job_id=f"job_{i+1:03d}",
            cpu_required=cpu,
            memory_required=memory,
            duration=duration,
            submission_time=submission_time,
        ))

    return jobs
