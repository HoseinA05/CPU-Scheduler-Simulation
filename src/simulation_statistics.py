import statistics
from typing import List, Dict, Any
from process import Process


class Statistics:
    """Collects and calculates performance metrics"""

    def __init__(self):
        self.process_stats: List[Dict[str, Any]] = []
        self.system_stats: Dict[str, Any] = {}
        self.cpu_busy_time = 0
        self.total_simulation_time = 0
        self.process_completed_times = []

    def add_process_stats(self, process: Process):
        """Add statistics for a completed process"""
        stats = {
            'pid': process.pid,
            'arrival_time': process.arrival_time,
            'burst_time': process.original_burst,
            'completion_time': process.completion_time,
            'turnaround_time': process.turnaround_time,
            'waiting_time': process.waiting_time,
            'response_time': process.response_time,
            'priority': process.priority
        }
        self.process_stats.append(stats)
        self.process_completed_times.append(process.completion_time)

    def calculate_system_stats(self, total_processes: int):
        """Calculate system-wide statistics"""
        if not self.process_stats:
            return

        turnaround_times = [s['turnaround_time'] for s in self.process_stats]
        waiting_times = [s['waiting_time'] for s in self.process_stats]
        response_times = [s['response_time'] for s in self.process_stats]

        self.system_stats = {
            'total_processes': total_processes,
            'completed_processes': len(self.process_stats),
            'avg_turnaround_time': statistics.mean(turnaround_times) if turnaround_times else 0,
            'avg_waiting_time': statistics.mean(waiting_times) if waiting_times else 0,
            'avg_response_time': statistics.mean(response_times) if response_times else 0,
            'std_turnaround_time': statistics.stdev(turnaround_times) if len(turnaround_times) > 1 else 0,
            'std_waiting_time': statistics.stdev(waiting_times) if len(waiting_times) > 1 else 0,
            'cpu_utilization': (self.cpu_busy_time / max(1, self.total_simulation_time)) * 100,
            'throughput': (len(self.process_stats) / max(1, self.total_simulation_time)) * 1000,
        }

        # Calculate Jain's Fairness Index
        if turnaround_times:
            min_tat = min(turnaround_times)
            normalized_times = [tat / max(min_tat, 1)
                                for tat in turnaround_times]
            sum_normalized = sum(normalized_times)
            sum_squared_normalized = sum(t * t for t in normalized_times)
            n = len(normalized_times)
            self.system_stats['fairness_index'] = (
                sum_normalized ** 2) / (n * sum_squared_normalized) if sum_squared_normalized > 0 else 1
        else:
            self.system_stats['fairness_index'] = 1

    def get_summary(self) -> Dict[str, Any]:
        """Get summary of all statistics"""
        return {
            'process_stats': self.process_stats,
            'system_stats': self.system_stats
        }

    def print_summary(self):
        """Print formatted summary of statistics"""
        print("\n" + "="*60)
        print("SIMULATION STATISTICS SUMMARY")
        print("="*60)

        if self.system_stats:
            print(f"\nSystem-wide Metrics:")
            print(
                f"  Completed Processes: {self.system_stats['completed_processes']}/{self.system_stats['total_processes']}")
            print(
                f"  Average Turnaround Time: {self.system_stats['avg_turnaround_time']:.2f} ms")
            print(
                f"  Average Waiting Time: {self.system_stats['avg_waiting_time']:.2f} ms")
            print(
                f"  Average Response Time: {self.system_stats['avg_response_time']:.2f} ms")
            print(
                f"  CPU Utilization: {self.system_stats['cpu_utilization']:.2f}%")
            print(
                f"  Throughput: {self.system_stats['throughput']:.2f} processes/second")
            print(
                f"  Fairness Index: {self.system_stats['fairness_index']:.3f}")
            print(
                f"  Standard Deviation (Turnaround): {self.system_stats['std_turnaround_time']:.2f}")
            print(
                f"  Standard Deviation (Waiting): {self.system_stats['std_waiting_time']:.2f}")

        print(f"\nCPU Busy Time: {self.cpu_busy_time} ms")
        print(f"Total Simulation Time: {self.total_simulation_time} ms")
        print("="*60)
