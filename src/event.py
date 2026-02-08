from dataclasses import dataclass
from enum import Enum
import heapq
from typing import Any


class EventType(Enum):
    PROCESS_ARRIVAL = 1
    CPU_BURST_COMPLETE = 2
    IO_COMPLETE = 3
    TIMER_INTERRUPT = 4
    CONTEXT_SWITCH = 5


@dataclass(order=True)
class Event:
    """Event for discrete event simulation"""
    time: int
    type: EventType = None
    process_id: int = None
    data: Any = None

    def __post_init__(self):
        if self.type is None:
            raise ValueError("Event type must be specified")


class EventQueue:
    """Priority queue for simulation events"""

    def __init__(self):
        self.queue = []
        self.event_count = 0

    def push(self, event: Event):
        """Add event to queue"""
        heapq.heappush(self.queue, (event.time, self.event_count, event))
        self.event_count += 1

    def pop(self) -> Event:
        """Remove and return next event"""
        if self.queue:
            _, _, event = heapq.heappop(self.queue)
            return event
        return None

    def is_empty(self) -> bool:
        """Check if queue is empty"""
        return len(self.queue) == 0

    def peek(self) -> Event:
        """Look at next event without removing"""
        if self.queue:
            return self.queue[0][2]
        return None
