from typing import Optional, Deque
from collections import deque
from schedulers.base_scheduler import BaseScheduler
from process import Process


class FCFS(BaseScheduler):
    """First-Come, First-Served (Non-preemptive) scheduler"""

    def __init__(self):
        super().__init__(preemptive=False)
        self.ready_queue: Deque[Process] = deque()

    def add_process(self, process: Process):
        """Add process to end of ready queue"""
        self.ready_queue.append(process)

    def get_next_process(self) -> Optional[Process]:
        """Get next process from front of queue"""
        if self.ready_queue:
            self.current_process = self.ready_queue.popleft()
            return self.current_process
        return None
