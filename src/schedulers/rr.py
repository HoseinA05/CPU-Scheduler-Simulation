from typing import List, Optional, Deque
from collections import deque
from schedulers.base_scheduler import BaseScheduler
from process import Process


class RR(BaseScheduler):
    """Round Robin scheduler with configurable time quantum"""

    def __init__(self, time_quantum: int = 10):
        super().__init__(time_quantum=time_quantum, preemptive=True)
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

    def preempt_current(self, current_time: int) -> Optional[Process]:
        """Preempt current process after time quantum"""
        if self.current_process and self.current_process.remaining_time > 0:
            # Process still has work, move to back of queue
            self.current_process.state = Process.state.READY
            self.ready_queue.append(self.current_process)
            self.context_switches += 1

        self.current_process = None
        return self.get_next_process()
