from abc import ABC, abstractmethod
from typing import List, Optional
from process import Process


class BaseScheduler(ABC):
    """Abstract base class for all CPU schedulers"""

    def __init__(self, time_quantum: int = 10, preemptive: bool = False):
        self.time_quantum = time_quantum
        self.preemptive = preemptive
        self.ready_queue: List[Process] = []
        self.current_process: Optional[Process] = None
        self.context_switches = 0

    @abstractmethod
    def add_process(self, process: Process):
        """Add a process to the scheduler"""
        pass

    @abstractmethod
    def get_next_process(self) -> Optional[Process]:
        """Get the next process to execute"""
        pass

    def preempt_current(self, current_time: int) -> Optional[Process]:
        """Preempt current process if needed. Base implementation returns None."""
        return None  # Default non-preemptive behavior

    def is_empty(self) -> bool:
        """Check if ready queue is empty"""
        return len(self.ready_queue) == 0 and self.current_process is None

    def get_queue_length(self) -> int:
        """Get current queue length"""
        return len(self.ready_queue)

    def age_processes(self, current_time: int):
        """Age processes in ready queue (for priority scheduling)"""
        # Base implementation does nothing
        pass
