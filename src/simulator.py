# src/simulator.py
import sys
from typing import List, Dict, Any
from process import Process, State
from schedulers.base_scheduler import BaseScheduler
from simulation_statistics import Statistics
from event import Event, EventQueue, EventType


class Simulator:
    """Discrete-event CPU scheduler simulator"""

    def __init__(self, scheduler: BaseScheduler, context_switch_time: int = 2):
        self.scheduler = scheduler
        self.context_switch_time = context_switch_time
        self.clock = 0
        self.event_queue = EventQueue()
        self.processes: List[Process] = []
        self.completed_processes: List[Process] = []
        self.waiting_processes: Dict[int, Process] = {}  # IO processes
        self.statistics = Statistics()
        self.is_context_switching = False
        self.context_switch_end_time = 0
        self.gantt_chart = []  # For visualization

        # Track CPU state
        self.cpu_idle_start = 0
        self.total_cpu_idle_time = 0

    def add_process(self, process: Process):
        """Add a process to the simulation"""
        self.processes.append(process)
        # Schedule arrival event
        self.event_queue.push(Event(
            time=process.arrival_time,
            type=EventType.PROCESS_ARRIVAL,
            process_id=process.pid,
            data=process
        ))

    def handle_arrival(self, process: Process):
        """Handle process arrival event"""
        process.state = State.READY
        self.scheduler.add_process(process)

        # If CPU is idle and not context switching, schedule it
        if not self.scheduler.current_process and not self.is_context_switching:
            self.schedule_next_process()

    def schedule_next_process(self):
        """Schedule next process on CPU"""
        if self.is_context_switching:
            return

        next_process = self.scheduler.get_next_process()
        if next_process:
            # Start context switch
            self.is_context_switching = True
            self.context_switch_end_time = self.clock + self.context_switch_time

            # Schedule CPU burst completion
            if self.scheduler.preemptive:
                execution_time = min(
                    next_process.remaining_time,
                    self.scheduler.time_quantum
                )
            else:
                execution_time = next_process.remaining_time

            self.event_queue.push(Event(
                time=self.context_switch_end_time + execution_time,
                type=EventType.CPU_BURST_COMPLETE,
                process_id=next_process.pid,
                data=execution_time
            ))

            # Update process state
            next_process.state = State.RUNNING
            if next_process.start_time is None:
                next_process.start_time = self.context_switch_end_time

            # Record in Gantt chart
            self.gantt_chart.append({
                'pid': next_process.pid,
                'start': self.context_switch_end_time,
                'duration': execution_time,
                'type': 'CPU'
            })

            # Update waiting time for processes in ready queue
            for ready_process in self.get_ready_processes():
                if ready_process.pid != next_process.pid:
                    ready_process.waiting_time += execution_time + self.context_switch_time

    def handle_cpu_burst_complete(self, process: Process, execution_time: int):
        """Handle completion of CPU burst"""
        self.is_context_switching = False

        # Update CPU busy time in statistics
        self.statistics.cpu_busy_time += execution_time

        # Execute the process
        actual_executed = process.execute(execution_time, self.clock)

        if process.state == State.TERMINATED:
            # Process completed
            self.completed_processes.append(process)
            self.statistics.add_process_stats(process)

            # Check if any process is waiting for IO
            self.check_io_completion()

            # Schedule next process
            self.schedule_next_process()
        else:
            # Process needs IO
            process.state = State.WAITING
            self.waiting_processes[process.pid] = process

            # Schedule IO completion
            io_completion_time = self.clock + process.io_burst_time
            self.event_queue.push(Event(
                time=io_completion_time,
                type=EventType.IO_COMPLETE,
                process_id=process.pid,
                data=process.io_burst_time
            ))

            # Record in Gantt chart
            self.gantt_chart.append({
                'pid': process.pid,
                'start': self.clock,
                'duration': process.io_burst_time,
                'type': 'IO'
            })

            # Check for preemption
            preempted = self.scheduler.preempt_current(self.clock)
            if preempted and preempted.pid != process.pid:
                # Different process was scheduled, need context switch
                self.is_context_switching = True
                self.context_switch_end_time = self.clock + self.context_switch_time
                self.event_queue.push(Event(
                    time=self.context_switch_end_time,
                    type=EventType.CONTEXT_SWITCH
                ))
            else:
                # Schedule next process
                self.schedule_next_process()

    def handle_io_complete(self, process: Process):
        """Handle completion of IO operation"""
        del self.waiting_processes[process.pid]
        process.state = State.READY
        process.total_io_time += process.io_burst_time
        self.scheduler.add_process(process)

        # Age processes (for priority scheduling)
        self.scheduler.age_processes(self.clock)

        # If CPU is idle, schedule this process
        if not self.scheduler.current_process and not self.is_context_switching:
            self.schedule_next_process()
        elif self.scheduler.preemptive:
            # Check for preemption
            self.scheduler.preempt_current(self.clock)

    def check_io_completion(self):
        """Check if any IO operations completed at current time"""
        completed = []
        for pid, process in list(self.waiting_processes.items()):
            # Simple check - in real simulation, this would be event-based
            pass
        return completed

    def get_ready_processes(self) -> List[Process]:
        """Get all processes in ready state"""
        ready = []
        for process in self.processes:
            if process.state == State.READY:
                ready.append(process)
        return ready

    def run(self):
        print(f"Starting simulation with {len(self.processes)} processes...")

        while not self.event_queue.is_empty():

            event = self.event_queue.pop()
            self.clock = event.time

            if event.type == EventType.PROCESS_ARRIVAL:
                self.handle_arrival(event.data)

            elif event.type == EventType.CPU_BURST_COMPLETE:
                process = next(
                    (p for p in self.processes if p.pid == event.process_id), None)
                if process:
                    self.handle_cpu_burst_complete(process, event.data)

            elif event.type == EventType.IO_COMPLETE:
                process = next(
                    (p for p in self.processes if p.pid == event.process_id), None)
                if process:
                    self.handle_io_complete(process)

            elif event.type == EventType.CONTEXT_SWITCH:
                self.is_context_switching = False
                self.schedule_next_process()

        self.statistics.total_simulation_time = self.clock
        self.statistics.calculate_system_stats(len(self.processes))

        print(f"Simulation completed at time {self.clock} ms")

    def get_statistics(self) -> Dict[str, Any]:
        """Get simulation statistics"""
        return self.statistics.get_summary()

    def print_gantt_chart(self, limit: int = 20):
        """Print Gantt chart for first N processes"""
        print("\n" + "="*60)
        print("GANTT CHART (First 20 events)")
        print("="*60)

        sorted_chart = sorted(
            self.gantt_chart, key=lambda x: x['start'])[:limit]

        current_time = 0
        for event in sorted_chart:
            if event['start'] > current_time:
                print(f"[{current_time}-{event['start']}] CS")

            type_symbol = 'C' if event['type'] == 'CPU' else 'I'
            print(f"[{event['start']}-{event['start'] + event['duration']}] "
                  f"P{event['pid']}{type_symbol}")
            current_time = event['start'] + event['duration']

        if current_time < self.clock:
            print(f"[{current_time}-{self.clock}] IDLE")
