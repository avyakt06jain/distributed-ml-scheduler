import time


class Job:
    def __init__(self, job_id, cpu_required, memory_required, duration, submission_time):
        self.job_id = job_id
        self.cpu_required = cpu_required
        self.memory_required = memory_required
        self.duration = duration          # simulated seconds
        self.submission_time = submission_time
        self.start_time = None
        self.completion_time = None

    def latency(self):
        if self.start_time is None or self.completion_time is None:
            return None
        return self.completion_time - self.submission_time

    def wait_time(self):
        if self.start_time is None:
            return None
        return self.start_time - self.submission_time

    def __repr__(self):
        return (
            f"Job(id={self.job_id}, cpu={self.cpu_required}, "
            f"mem={self.memory_required}, dur={self.duration:.1f})"
        )
