from enum import Enum
from dataclasses import dataclass, field
from typing import Optional


class State(Enum):
    READY = 1
    RUNNING = 2
    WAITING = 3
    TERMINATED = 4


@dataclass
class Process:
    """Process Control Block (PCB) structure"""
    pid: int
    arrival_time: int
    cpu_burst_time: int
    io_burst_time: int
    priority: int
    remaining_time: int = field(init=False)
    original_burst: int = field(init=False)
    state: State = State.READY
    waiting_time: int = 0
    turnaround_time: int = 0
    response_time: int = -1  # -1 means not responded yet
    start_time: Optional[int] = None
    completion_time: Optional[int] = None
    last_cpu_time: int = 0
    total_io_time: int = 0
    queue_level: int = 0  # For MLFQ
    age: int = 0  # For aging mechanism

    def __post_init__(self):
        self.remaining_time = self.cpu_burst_time
        self.original_burst = self.cpu_burst_time

    def execute(self, time_slice: int, current_time: int) -> int:
        """Execute the process for given time slice, returns actual time used"""
        if self.response_time == -1:
            self.response_time = current_time - self.arrival_time

        execution_time = min(self.remaining_time, time_slice)
        self.remaining_time -= execution_time

        if self.remaining_time == 0:
            self.state = State.TERMINATED
            self.completion_time = current_time + execution_time
            self.turnaround_time = self.completion_time - self.arrival_time

        return execution_time

    def age_process(self):
        """Increase age for priority scheduling"""
        self.age += 1
        if self.age > 5:  # Every 5 time units, increase priority
            self.priority = max(1, self.priority - 1)
            self.age = 0

    def __str__(self):
        return f"P{self.pid}: AT={self.arrival_time}, BT={self.original_burst}, RT={self.remaining_time}, Pri={self.priority}"
