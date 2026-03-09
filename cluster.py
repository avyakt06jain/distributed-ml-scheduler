import heapq
import copy
import time

from worker import WorkerNode
from scheduler import Scheduler


def run_simulation(policy, jobs_template, worker_configs, verbose=True):
    jobs = copy.deepcopy(jobs_template)

    workers = [
        WorkerNode(w["worker_id"], w["total_cpu"])
        for w in worker_configs
    ]
    scheduler = Scheduler(workers, policy=policy)

    # event heap: (finish_time, seq, job, worker)
    event_heap = []
    seq = 0
    pending = sorted(jobs, key=lambda j: j.submission_time)
    current_time = pending[0].submission_time if pending else 0.0
    completed = []
    deferred = []

    wall_start = time.time()

    while pending or deferred or event_heap:
        # drain all completion events at or before current_time
        while event_heap and event_heap[0][0] <= current_time:
            finish_t, _, finished_job, worker = heapq.heappop(event_heap)
            completed.append(finished_job)
            if verbose:
                print(f"  [t={finish_t:.1f}] [done] {finished_job.job_id} on {worker.worker_id}")

        # try to dispatch arrived jobs
        arrived = [j for j in deferred + pending if j.submission_time <= current_time]
        not_arrived = [j for j in (deferred + pending) if j.submission_time > current_time]
        deferred = []
        pending = sorted(not_arrived, key=lambda j: j.submission_time)

        for job in arrived:
            worker_node, finish_time = scheduler.dispatch(job, current_time)
            if worker_node is None:
                deferred.append(job)
            else:
                heapq.heappush(event_heap, (finish_time, seq, job, worker_node))
                seq += 1

        if not pending and not deferred and not event_heap:
            break

        # advance simulated time
        candidates = []
        if event_heap:
            candidates.append(event_heap[0][0])
        if pending:
            candidates.append(pending[0].submission_time)
        if deferred:
            # need a worker to free up — jump to next completion event
            if event_heap:
                candidates.append(event_heap[0][0])
            else:
                # nothing running and nothing can be dispatched — deadlock
                break

        if candidates:
            current_time = min(candidates)

    wall_end = time.time()
    sim_makespan = max((j.completion_time for j in completed), default=0.0)
    sim_start_t = min((j.submission_time for j in jobs_template), default=0.0)

    print(f"  Wall time: {wall_end - wall_start:.3f}s | Simulated makespan: {sim_makespan - sim_start_t:.2f}s")
    return completed, workers, sim_start_t, sim_makespan
