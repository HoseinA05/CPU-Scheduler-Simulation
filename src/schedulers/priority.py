from typing import Optional
import heapq
from schedulers.base_scheduler import BaseScheduler
from process import Process


class PriorityScheduler(BaseScheduler):
    """Priority scheduler with aging mechanism"""

    def __init__(self, preemptive: bool = False, aging_interval: int = 5):
        super().__init__(preemptive=preemptive)
        self.aging_interval = aging_interval
        self.ready_queue = []
        self.time_since_last_aging = 0

    def add_process(self, process: Process):
        """Add process to heap based on priority"""
        heapq.heappush(self.ready_queue,
                       (process.priority, process.pid, process))

    def get_next_process(self) -> Optional[Process]:
        """Get process with highest priority (lowest number)"""
        if self.ready_queue:
            _, _, process = heapq.heappop(self.ready_queue)
            self.current_process = process
            return process
        return None

    def preempt_current(self, current_time: int) -> Optional[Process]:
        """Preempt if a higher priority job arrives"""
        if self.preemptive and self.current_process and self.ready_queue:
            # Check if there's a job with higher priority (lower number)
            highest_pri, _, _ = self.ready_queue[0]
            if highest_pri < self.current_process.priority:
                # Preempt current process
                old_process = self.current_process
                old_process.state = Process.state.READY
                self.add_process(old_process)
                self.current_process = None
                return self.get_next_process()
        return self.current_process

    def age_processes(self, current_time: int):
        """Age processes to prevent starvation"""
        self.time_since_last_aging += 1
        if self.time_since_last_aging >= self.aging_interval:
            # Increase priority of waiting processes (decrease number)
            temp_queue = []
            while self.ready_queue:
                priority, pid, process = heapq.heappop(self.ready_queue)
                process.age += 1
                if process.age >= 2:  # Age every 2 aging intervals
                    process.priority = max(
                        1, process.priority - 1)  # Increase priority
                    process.age = 0
                temp_queue.append((process.priority, process.pid, process))

            # Rebuild heap
            for item in temp_queue:
                heapq.heappush(self.ready_queue, item)

            self.time_since_last_aging = 0


class PreemptivePriority(PriorityScheduler):
    """Preemptive Priority scheduler"""

    def __init__(self, aging_interval: int = 5):
        super().__init__(preemptive=True, aging_interval=aging_interval)
