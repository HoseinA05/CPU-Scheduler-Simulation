# src/process_generator.py
import random
import numpy as np
from typing import List, Optional
from process import Process


class ProcessGenerator:
    """Generates synthetic process workloads or loads from trace files"""

    @staticmethod
    def generate_random(
        num_processes: int = 100,
        seed: Optional[int] = None,
        arrival_lambda: float = 0.5,
        cpu_burst_mu: float = 20,
        cpu_burst_sigma: float = 20,
        io_min: int = 10,
        io_max: int = 100,
        priority_min: int = 1,
        priority_max: int = 10
    ) -> List[Process]:
        """
        Generate random processes using specified distributions

        Args:
            num_processes: Number of processes to generate
            seed: Random seed for reproducibility
            arrival_lambda: Lambda for exponential inter-arrival times
            cpu_burst_mu: Mean CPU burst time (normal distribution)
            cpu_burst_sigma: Std dev of CPU burst time
            io_min: Minimum I/O burst time
            io_max: Maximum I/O burst time
            priority_min: Minimum priority
            priority_max: Maximum priority
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

        processes = []
        current_time = 0

        for pid in range(num_processes):
            # Generate inter-arrival time (exponential distribution)
            if pid > 0:
                inter_arrival = min(
                    100, int(np.random.exponential(1/arrival_lambda)))
                current_time += inter_arrival

            # Generate CPU burst time (normal distribution)
            cpu_burst = int(np.random.normal(cpu_burst_mu, cpu_burst_sigma))
            cpu_burst = max(1, cpu_burst)  # Ensure positive

            # Generate I/O burst time (uniform distribution)
            io_burst = random.randint(io_min, io_max)

            # Generate priority (uniform distribution)
            priority = random.randint(priority_min, priority_max)

            process = Process(
                pid=pid,
                arrival_time=current_time,
                cpu_burst_time=cpu_burst,
                io_burst_time=io_burst,
                priority=priority
            )

            processes.append(process)

        return processes

    @staticmethod
    def generate_cpu_intensive(num_processes: int = 100, seed=None) -> List[Process]:
        """Generate CPU-intensive workload"""
        return ProcessGenerator.generate_random(
            num_processes=num_processes,
            seed=seed,
            cpu_burst_mu=80,  # Longer CPU bursts
            cpu_burst_sigma=15,
            io_min=5,
            io_max=30  # Shorter I/O bursts
        )

    @staticmethod
    def generate_io_intensive(num_processes: int = 100, seed=None) -> List[Process]:
        """Generate I/O-intensive workload"""
        return ProcessGenerator.generate_random(
            num_processes=num_processes,
            seed=seed,
            cpu_burst_mu=20,  # Shorter CPU bursts
            cpu_burst_sigma=10,
            io_min=50,
            io_max=150  # Longer I/O bursts
        )

    @staticmethod
    def load_from_file(filename: str) -> List[Process]:
        """
        Load processes from trace file

        File format: ProcessID, ArrivalTime, CPUBurst, IOBurst, Priority
        """
        processes = []

        try:
            with open(filename, 'r') as f:
                for line in f:
                    line = line.strip()
                    # Skip comments and empty lines
                    if not line or line.startswith('#'):
                        continue

                    try:
                        parts = [int(x.strip()) for x in line.split(',')]
                        if len(parts) >= 5:
                            pid, arrival, cpu_burst, io_burst, priority = parts[:5]
                            process = Process(
                                pid=pid,
                                arrival_time=arrival,
                                cpu_burst_time=cpu_burst,
                                io_burst_time=io_burst,
                                priority=priority
                            )
                            processes.append(process)
                    except ValueError:
                        print(f"Warning: Skipping invalid line: {line}")
                        continue

        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
            return []

        return processes

    @staticmethod
    def save_to_file(processes: List[Process], filename: str):
        """Save generated processes to a trace file"""
        with open(filename, 'w') as f:
            f.write("# ProcessID, ArrivalTime, CPUBurst, IOBurst, Priority\n")
            for process in processes:
                f.write(f"{process.pid},{process.arrival_time},{process.original_burst},"
                        f"{process.io_burst_time},{process.priority}\n")
