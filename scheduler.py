class Scheduler:
    def __init__(self, workers, policy="round_robin"):
        self.workers = workers
        self.policy = policy
        self.rr_index = 0

    def _pick_round_robin(self, job, current_time):
        for _ in range(len(self.workers)):
            candidate = self.workers[self.rr_index % len(self.workers)]
            self.rr_index = (self.rr_index + 1) % len(self.workers)
            if candidate.can_fit(job, current_time):
                return candidate
        return None

    def _pick_least_loaded(self, job, current_time):
        eligible = [w for w in self.workers if w.can_fit(job, current_time)]
        if not eligible:
            return None
        return min(eligible, key=lambda w: w.current_load)

    def _pick_resource_aware(self, job, current_time):
        eligible = [w for w in self.workers if w.can_fit(job, current_time)]
        if not eligible:
            return None
        return max(eligible, key=lambda w: w.available_cpu)

    def dispatch(self, job, current_time):
        if self.policy == "round_robin":
            worker = self._pick_round_robin(job, current_time)
        elif self.policy == "least_loaded":
            worker = self._pick_least_loaded(job, current_time)
        elif self.policy == "resource_aware":
            worker = self._pick_resource_aware(job, current_time)
        else:
            raise ValueError(f"Unknown policy: {self.policy}")

        if worker is None:
            return None, None

        finish_time = worker.submit_job(job, current_time)
        print(f"  [t={current_time:.1f}] [{self.policy}] {job.job_id} -> {worker.worker_id} (finish@{finish_time:.1f})")
        return worker, finish_time
