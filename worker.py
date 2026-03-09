import heapq


class WorkerNode:
    def __init__(self, worker_id, total_cpu):
        self.worker_id = worker_id
        self.total_cpu = total_cpu
        self.available_cpu = total_cpu
        self.current_load = 0
        # min-heap of (finish_time, cpu_released) for running jobs
        self._running = []
        self.total_busy_time = 0.0

    def _drain_completed(self, current_time):
        while self._running and self._running[0][0] <= current_time:
            finish_t, cpu_released = heapq.heappop(self._running)
            self.available_cpu += cpu_released
            self.current_load -= cpu_released

    def can_fit(self, job, current_time=0.0):
        self._drain_completed(current_time)
        return self.available_cpu >= job.cpu_required

    def submit_job(self, job, current_time):
        self._drain_completed(current_time)
        job.start_time = current_time
        job.completion_time = current_time + job.duration
        self.available_cpu -= job.cpu_required
        self.current_load += job.cpu_required
        self.total_busy_time += job.cpu_required * job.duration
        heapq.heappush(self._running, (job.completion_time, job.cpu_required))
        return job.completion_time

    def job_completed(self, job):
        # resource release is handled lazily via _drain_completed
        pass

    def next_free_time(self):
        if not self._running:
            return 0.0
        return self._running[0][0]

    def utilization(self, total_sim_time):
        if total_sim_time <= 0:
            return 0.0
        max_cpu_time = self.total_cpu * total_sim_time
        return self.total_busy_time / max_cpu_time

    def __repr__(self):
        return f"WorkerNode({self.worker_id}, cpu={self.total_cpu}, avail={self.available_cpu})"
