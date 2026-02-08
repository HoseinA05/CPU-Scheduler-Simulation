# src/main.py
from visualization import Visualization
from schedulers import FCFS, SJF, SRTF, RR, PriorityScheduler, PreemptivePriority
from process_generator import ProcessGenerator
from simulator import Simulator
import sys
import os
from typing import List, Dict, Any

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def select_scheduler() -> Any:
    """Let user select a scheduler algorithm"""
    print("\n" + "="*60)
    print("SELECT SCHEDULING ALGORITHM")
    print("="*60)
    print("1. First-Come, First-Served (FCFS) - Non-preemptive")
    print("2. Shortest Job First (SJF) - Non-preemptive")
    print("3. Shortest Remaining Time First (SRTF) - Preemptive")
    print("4. Round Robin (RR)")
    print("5. Priority Scheduling - Non-preemptive")
    print("6. Priority Scheduling - Preemptive")
    print("7. Run ALL algorithms (comparison)")

    choice = input("\nEnter choice (1-7): ").strip()

    if choice == '1':
        return FCFS()
    elif choice == '2':
        return SJF()
    elif choice == '3':
        return SRTF()
    elif choice == '4':
        quantum = int(
            input("Enter time quantum for RR (default 10): ") or "10")
        return RR(time_quantum=quantum)
    elif choice == '5':
        return PriorityScheduler()
    elif choice == '6':
        return PreemptivePriority()
    elif choice == '7':
        return 'ALL'
    else:
        print("Invalid choice, defaulting to FCFS")
        return FCFS()


def select_workload() -> List[Any]:
    """Let user select workload generation method"""
    print("\n" + "="*60)
    print("SELECT WORKLOAD TYPE")
    print("="*60)
    print("1. Random Mixed Workload (default)")
    print("2. CPU-Intensive Workload")
    print("3. I/O-Intensive Workload")
    print("4. Load from Trace File")

    choice = input("\nEnter choice (1-4): ").strip()
    num_processes = int(
        input("Enter number of processes (100-1000, default 500): ") or "500")

    if choice == '1':
        print(f"Generating {num_processes} random mixed processes...")
        return ProcessGenerator.generate_random(num_processes)
    elif choice == '2':
        print(f"Generating {num_processes} CPU-intensive processes...")
        return ProcessGenerator.generate_cpu_intensive(num_processes)
    elif choice == '3':
        print(f"Generating {num_processes} I/O-intensive processes...")
        return ProcessGenerator.generate_io_intensive(num_processes)
    elif choice == '4':
        filename = input("Enter trace file path: ").strip()
        if not filename:
            print("There is no file with this name!")
            return
        return ProcessGenerator.load_from_file(filename)
    else:
        print("Invalid choice, using random mixed workload")
        return ProcessGenerator.generate_random(num_processes)


def run_single_simulation(scheduler, processes, algorithm_name):
    """Run simulation with a single scheduler"""
    print(f"\n{'='*60}")
    print(f"RUNNING {algorithm_name}")
    print(f"{'='*60}")

    simulator = Simulator(scheduler, context_switch_time=2)
    for process in processes:
        simulator.add_process(process)

    simulator.run()
    stats = simulator.get_statistics()

    # Print Gantt chart for first 20 events
    if len(processes) <= 20:
        simulator.print_gantt_chart()

    # Print statistics
    simulator.statistics.print_summary()

    return {
        'name': algorithm_name,
        'stats': stats['system_stats'],
        'gantt': simulator.gantt_chart[:20] if len(simulator.gantt_chart) > 20 else simulator.gantt_chart
    }


def run_all_algorithms(processes):
    """Run all scheduling algorithms for comparison"""
    algorithms = [
        (FCFS(), "FCFS"),
        (SJF(), "SJF (Non-preemptive)"),
        (SRTF(), "SRTF (Preemptive SJF)"),
        (RR(time_quantum=10), "RR (Quantum=10)"),
        (RR(time_quantum=20), "RR (Quantum=20)"),
        (RR(time_quantum=50), "RR (Quantum=50)"),
        (PriorityScheduler(), "Priority (Non-preemptive)"),
        (PreemptivePriority(), "Priority (Preemptive)")
    ]

    results = []
    for scheduler, name in algorithms:
        result = run_single_simulation(scheduler, processes, name)
        results.append(result)

    # Display comparison
    print("\n" + "="*80)
    print("ALGORITHM COMPARISON SUMMARY")
    print("="*80)
    print(f"{'Algorithm':<25} {'Avg TAT':<10} {'Avg WT':<10} {'Avg RT':<10} "
          f"{'CPU Util %':<12} {'Throughput':<12} {'Fairness':<10}")
    print("-"*80)

    for result in results:
        stats = result['stats']
        print(f"{result['name']:<25} "
              f"{stats['avg_turnaround_time']:<10.2f} "
              f"{stats['avg_waiting_time']:<10.2f} "
              f"{stats['avg_response_time']:<10.2f} "
              f"{stats['cpu_utilization']:<12.2f} "
              f"{stats['throughput']:<12.2f} "
              f"{stats['fairness_index']:<10.3f}")

    return results


def main():
    print("\n" + "="*60)
    print("CPU SCHEDULER SIMULATION PROJECT")
    print("="*60)

    # Select workload
    processes = select_workload()

    if not processes:
        print("Error: No processes loaded. Exiting.")
        return

    print(f"\nLoaded {len(processes)} processes")

    # Select scheduler
    scheduler = select_scheduler()

    if scheduler == 'ALL':
        results = run_all_algorithms(processes)

        # Ask if user wants visualizations
        viz_choice = input("\nGenerate visualization graphs? (y/n): ").lower()
        if viz_choice == 'y':
            viz = Visualization()
            viz.plot_comparison(results)
            viz.plot_metric_trends(results)
    else:
        # Run single algorithm
        algorithm_name = scheduler.__class__.__name__
        result = run_single_simulation(scheduler, processes, algorithm_name)

        # Ask if user wants Gantt chart visualization
        if len(processes) <= 20:
            viz_choice = input(
                "\nDisplay Gantt chart visualization? (y/n): ").lower()
            if viz_choice == 'y':
                viz = Visualization()
                viz.plot_gantt_chart(result['gantt'], result['name'])


def run_experiments():
    """Run experiments as specified in the document"""
    print("\n" + "="*60)
    print("RUNNING EXPERIMENTS FROM DOCUMENT")
    print("="*60)

    experiments = [
        ("Baseline Comparison - 500 mixed processes",
         lambda: ProcessGenerator.generate_random(500)),
        ("CPU-Intensive Workload - 500 processes",
         lambda: ProcessGenerator.generate_cpu_intensive(500)),
        ("I/O-Intensive Workload - 500 processes",
         lambda: ProcessGenerator.generate_io_intensive(500)),
        ("Scalability Test - 100 processes",
         lambda: ProcessGenerator.generate_random(100)),
        ("Scalability Test - 1000 processes",
         lambda: ProcessGenerator.generate_random(1000))
    ]

    for exp_name, workload_func in experiments:
        print(f"\n\n{exp_name}")
        print("-"*60)

        processes = workload_func()
        results = run_all_algorithms(processes)

        # Save results to file
        import json
        filename = f"results/{exp_name.replace(' ', '_').replace('-', '_')}.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, default=str)

        print(f"Results saved to {filename}")


if __name__ == "__main__":
    # Create necessary directories
    os.makedirs("data/trace_files", exist_ok=True)
    os.makedirs("results", exist_ok=True)

    # Generate sample trace file if it doesn't exist
    sample_file = "data/trace_files/sample.txt"
    if not os.path.exists(sample_file):
        sample_processes = [
            (0, 0, 30, 50, 5),
            (1, 5, 20, 30, 3),
            (2, 10, 60, 80, 7),
            (3, 15, 10, 20, 2),
            (4, 20, 40, 60, 6),
            (5, 25, 25, 40, 4),
            (6, 30, 35, 55, 8),
            (7, 35, 15, 25, 1),
            (8, 40, 50, 70, 9),
            (9, 45, 20, 30, 3)
        ]
        with open(sample_file, 'w') as f:
            f.write("# ProcessID, ArrivalTime, CPUBurst, IOBurst, Priority\n")
            for pid, at, cpu, io, pri in sample_processes:
                f.write(f"{pid},{at},{cpu},{io},{pri}\n")

    print("Select mode:")
    print("1. Interactive Simulation")
    print("2. Run All Experiments from Document")
    mode = input("Enter choice (1 or 2): ").strip()

    if mode == '2':
        run_experiments()
    else:
        main()
