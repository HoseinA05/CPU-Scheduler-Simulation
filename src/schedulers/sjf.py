from typing import Optional
import heapq
from schedulers.base_scheduler import BaseScheduler
from process import Process


class SJF(BaseScheduler):
    """Shortest Job First scheduler"""

    def __init__(self, preemptive: bool = False):
        super().__init__(preemptive=preemptive)
        self.ready_queue = []  # Min-heap based on remaining time

    def add_process(self, process: Process):
        """Add process to heap based on remaining time"""
        heapq.heappush(self.ready_queue,
                       (process.remaining_time, process.pid, process))

    def get_next_process(self) -> Optional[Process]:
        """Get process with shortest remaining time"""
        if self.ready_queue:
            _, _, process = heapq.heappop(self.ready_queue)
            self.current_process = process
            return process
        return None

    def preempt_current(self, current_time: int) -> Optional[Process]:
        """Preempt if a shorter job arrives (for SRTF - preemptive version)"""
        if self.preemptive and self.current_process and self.ready_queue:
            # Check if there's a job with shorter remaining time
            shortest_remaining, _, _ = self.ready_queue[0]
            if shortest_remaining < self.current_process.remaining_time:
                # Preempt current process
                old_process = self.current_process
                old_process.state = Process.state.READY
                self.add_process(old_process)
                self.current_process = None
                return self.get_next_process()
        return self.current_process


class SRTF(SJF):
    """Shortest Remaining Time First (Preemptive SJF)"""

    def __init__(self):
        super().__init__(preemptive=True)
