# src/visualization.py
import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict


class Visualization:
    """Basic visualization for simulation results"""

    def __init__(self):
        plt.style.use('seaborn-v0_8-darkgrid')
        self.colors = plt.cm.Set3(np.linspace(0, 1, 12))

    def plot_gantt_chart(self, gantt_data: List[Dict], algorithm_name: str):
        """Plot Gantt chart for processes"""
        if not gantt_data:
            print("No Gantt chart data available")
            return

        fig, ax = plt.subplots(figsize=(12, 6))

        # Group by process
        process_events = {}
        for event in gantt_data:
            pid = event['pid']
            if pid not in process_events:
                process_events[pid] = []
            process_events[pid].append(event)

        # Plot each process
        y_pos = 0
        yticks = []
        yticklabels = []

        for pid in sorted(process_events.keys()):
            for event in process_events[pid]:
                color = 'skyblue' if event['type'] == 'CPU' else 'lightcoral'
                label = 'CPU' if event['type'] == 'CPU' else 'IO'

                ax.barh(y=y_pos,
                        width=event['duration'],
                        left=event['start'],
                        height=0.6,
                        color=color,
                        edgecolor='black',
                        label=label if y_pos == 0 else "")

                # Add text
                ax.text(event['start'] + event['duration']/2,
                        y_pos,
                        f"P{pid}",
                        ha='center', va='center',
                        fontsize=8, fontweight='bold')

            yticks.append(y_pos)
            yticklabels.append(f'P{pid}')
            y_pos += 1

        ax.set_yticks(yticks)
        ax.set_yticklabels(yticklabels)
        ax.set_xlabel('Time (ms)')
        ax.set_title(f'Gantt Chart - {algorithm_name}')

        # Create custom legend
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='skyblue', edgecolor='black', label='CPU Burst'),
            Patch(facecolor='lightcoral', edgecolor='black', label='I/O Burst')
        ]
        ax.legend(handles=legend_elements, loc='upper right')

        plt.tight_layout()
        plt.savefig(f'results/gantt_{algorithm_name}.png', dpi=150)
        plt.show()

    def plot_comparison(self, results: List[Dict]):
        """Plot bar chart comparing algorithms"""
        if not results:
            return

        algorithms = [r['name'] for r in results]
        metrics = ['avg_turnaround_time', 'avg_waiting_time',
                   'avg_response_time', 'cpu_utilization']
        metric_names = ['Avg Turnaround Time', 'Avg Waiting Time',
                        'Avg Response Time', 'CPU Utilization (%)']

        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        axes = axes.flatten()

        for idx, (metric, name) in enumerate(zip(metrics, metric_names)):
            values = [r['stats'][metric] for r in results]

            if metric == 'cpu_utilization':
                axes[idx].bar(algorithms, values, color=self.colors)
                axes[idx].set_ylabel('Percentage (%)')
            else:
                axes[idx].bar(algorithms, values, color=self.colors)
                axes[idx].set_ylabel('Time (ms)')

            axes[idx].set_title(name)
            axes[idx].tick_params(axis='x', rotation=45)
            axes[idx].grid(True, alpha=0.3)

        plt.suptitle('CPU Scheduling Algorithms Comparison',
                     fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig('results/algorithm_comparison.png', dpi=150)
        plt.show()

    def plot_metric_trends(self, results: List[Dict]):
        """Plot line graphs for metric trends"""
        if not results:
            return

        # Extract RR algorithms with different time quanta
        rr_results = [r for r in results if 'RR' in r['name']]
        if len(rr_results) >= 3:
            fig, ax = plt.subplots(figsize=(10, 6))

            quanta = []
            turnaround = []
            waiting = []
            response = []

            for result in rr_results:
                # Extract quantum from name
                import re
                match = re.search(r'Quantum=(\d+)', result['name'])
                if match:
                    quanta.append(int(match.group(1)))
                    turnaround.append(result['stats']['avg_turnaround_time'])
                    waiting.append(result['stats']['avg_waiting_time'])
                    response.append(result['stats']['avg_response_time'])

            if quanta:
                ax.plot(quanta, turnaround, 'o-', linewidth=2,
                        markersize=8, label='Turnaround Time')
                ax.plot(quanta, waiting, 's-', linewidth=2,
                        markersize=8, label='Waiting Time')
                ax.plot(quanta, response, '^-', linewidth=2,
                        markersize=8, label='Response Time')

                ax.set_xlabel('Time Quantum (ms)')
                ax.set_ylabel('Time (ms)')
                ax.set_title('Round Robin Performance vs Time Quantum')
                ax.legend()
                ax.grid(True, alpha=0.3)

                plt.tight_layout()
                plt.savefig('results/rr_trends.png', dpi=150)
                plt.show()
