"""
Visualization tools for benchmark results.
"""
import sys
import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Optional
import pandas as pd

# Add project root to path
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)


class BenchmarkVisualizer:
    """
    Visualize benchmark results.
    """
    
    def __init__(self, results: List[Dict]):
        """
        Initialize visualizer.
        
        Args:
            results: List of benchmark results
        """
        self.results = results
        self.df = self._results_to_dataframe()
    
    def _results_to_dataframe(self) -> pd.DataFrame:
        """Convert results to pandas DataFrame."""
        rows = []
        
        for result in self.results:
            problem_id = result.get('problem_id', 'unknown')
            n_assets = result.get('n_assets', 0)
            
            for solver_name, solver_result in result.get('solvers', {}).items():
                rows.append({
                    'problem_id': problem_id,
                    'n_assets': n_assets,
                    'solver': solver_name,
                    'status': solver_result.get('status', 'unknown'),
                    'solution_time': solver_result.get('solution_time'),
                    'memory_used_mb': solver_result.get('memory_used_mb'),
                    'objective_value': solver_result.get('objective_value'),
                    'optimality_gap_pct': solver_result.get('optimality_gap_pct')
                })
        
        return pd.DataFrame(rows)
    
    def plot_solution_time_vs_size(self, output_file: Optional[str] = None):
        """
        Plot solution time vs problem size.
        
        Args:
            output_file: Output file path (optional)
        """
        # Filter successful results
        df_success = self.df[self.df['status'] == 'optimal'].copy()
        
        if df_success.empty:
            print("No successful results to plot")
            return
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Group by solver and problem size
        for solver in df_success['solver'].unique():
            solver_data = df_success[df_success['solver'] == solver]
            grouped = solver_data.groupby('n_assets')['solution_time'].agg(['mean', 'std'])
            
            ax.errorbar(grouped.index, grouped['mean'], yerr=grouped['std'],
                       marker='o', label=solver, capsize=5, capthick=2)
        
        ax.set_xlabel('Problem Size (Number of Assets)', fontsize=12)
        ax.set_ylabel('Solution Time (seconds)', fontsize=12)
        ax.set_title('Solution Time vs Problem Size', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.set_xscale('log')
        ax.set_yscale('log')
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Saved plot to {output_file}")
        else:
            plt.show()
    
    def plot_memory_usage(self, output_file: Optional[str] = None):
        """
        Plot memory usage by solver and problem size.
        
        Args:
            output_file: Output file path (optional)
        """
        df_success = self.df[self.df['status'] == 'optimal'].copy()
        
        if df_success.empty or df_success['memory_used_mb'].isna().all():
            print("No memory data to plot")
            return
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Box plot
        sns.boxplot(data=df_success, x='n_assets', y='memory_used_mb', hue='solver', ax=ax)
        
        ax.set_xlabel('Problem Size (Number of Assets)', fontsize=12)
        ax.set_ylabel('Memory Usage (MB)', fontsize=12)
        ax.set_title('Memory Usage by Solver and Problem Size', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Saved plot to {output_file}")
        else:
            plt.show()
    
    def plot_optimality_gap_trajectory(self, problem_id: str, output_file: Optional[str] = None):
        """
        Plot optimality gap trajectory for a specific problem.
        
        Args:
            problem_id: Problem ID
            output_file: Output file path (optional)
        """
        problem_results = [r for r in self.results if r.get('problem_id') == problem_id]
        
        if not problem_results:
            print(f"No results found for problem {problem_id}")
            return
        
        result = problem_results[0]
        
        # Extract gap data if available
        gaps = {}
        for solver_name, solver_result in result.get('solvers', {}).items():
            if 'optimality_gap_pct' in solver_result:
                gaps[solver_name] = solver_result['optimality_gap_pct']
        
        if not gaps:
            print("No optimality gap data available")
            return
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        solvers = list(gaps.keys())
        gap_values = [gaps[s] for s in solvers]
        
        ax.bar(solvers, gap_values, color=sns.color_palette("husl", len(solvers)))
        ax.set_ylabel('Optimality Gap (%)', fontsize=12)
        ax.set_xlabel('Solver', fontsize=12)
        ax.set_title(f'Optimality Gap Comparison - Problem {problem_id}', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Saved plot to {output_file}")
        else:
            plt.show()
    
    def plot_performance_comparison(self, output_file: Optional[str] = None):
        """
        Plot comprehensive performance comparison.
        
        Args:
            output_file: Output file path (optional)
        """
        df_success = self.df[self.df['status'] == 'optimal'].copy()
        
        if df_success.empty:
            print("No successful results to plot")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. Solution time by solver
        sns.boxplot(data=df_success, x='solver', y='solution_time', ax=axes[0, 0])
        axes[0, 0].set_title('Solution Time by Solver', fontweight='bold')
        axes[0, 0].set_yscale('log')
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # 2. Memory usage by solver
        if not df_success['memory_used_mb'].isna().all():
            sns.boxplot(data=df_success, x='solver', y='memory_used_mb', ax=axes[0, 1])
            axes[0, 1].set_title('Memory Usage by Solver', fontweight='bold')
            axes[0, 1].tick_params(axis='x', rotation=45)
        else:
            axes[0, 1].text(0.5, 0.5, 'No memory data', ha='center', va='center')
            axes[0, 1].set_title('Memory Usage by Solver', fontweight='bold')
        
        # 3. Success rate by problem size
        success_by_size = self.df.groupby(['n_assets', 'solver'])['status'].apply(
            lambda x: (x == 'optimal').sum() / len(x) * 100
        ).reset_index(name='success_rate')
        
        if not success_by_size.empty:
            pivot = success_by_size.pivot(index='n_assets', columns='solver', values='success_rate')
            pivot.plot(kind='bar', ax=axes[1, 0], width=0.8)
            axes[1, 0].set_title('Success Rate by Problem Size', fontweight='bold')
            axes[1, 0].set_xlabel('Problem Size')
            axes[1, 0].set_ylabel('Success Rate (%)')
            axes[1, 0].legend(title='Solver')
            axes[1, 0].tick_params(axis='x', rotation=0)
        
        # 4. Average time by problem size
        avg_time_by_size = df_success.groupby(['n_assets', 'solver'])['solution_time'].mean().reset_index()
        if not avg_time_by_size.empty:
            pivot = avg_time_by_size.pivot(index='n_assets', columns='solver', values='solution_time')
            pivot.plot(kind='bar', ax=axes[1, 1], width=0.8, logy=True)
            axes[1, 1].set_title('Average Solution Time by Problem Size', fontweight='bold')
            axes[1, 1].set_xlabel('Problem Size')
            axes[1, 1].set_ylabel('Average Time (seconds, log scale)')
            axes[1, 1].legend(title='Solver')
            axes[1, 1].tick_params(axis='x', rotation=0)
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Saved plot to {output_file}")
        else:
            plt.show()
    
    def generate_report(self, output_dir: str = "benchmarks/reports"):
        """
        Generate comprehensive benchmark report with all visualizations.
        
        Args:
            output_dir: Output directory for reports
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        print("Generating benchmark report...")
        
        # Generate all plots
        self.plot_solution_time_vs_size(os.path.join(output_dir, "solution_time_vs_size.png"))
        self.plot_memory_usage(os.path.join(output_dir, "memory_usage.png"))
        self.plot_performance_comparison(os.path.join(output_dir, "performance_comparison.png"))
        
        # Generate summary statistics
        df_success = self.df[self.df['status'] == 'optimal'].copy()
        
        if not df_success.empty:
            summary = df_success.groupby('solver').agg({
                'solution_time': ['mean', 'median', 'std'],
                'memory_used_mb': ['mean', 'median'],
                'optimality_gap_pct': 'mean'
            }).round(4)
            
            summary.to_csv(os.path.join(output_dir, "summary_statistics.csv"))
            print(f"Summary statistics saved to {output_dir}/summary_statistics.csv")
        
        print(f"Report generated in {output_dir}")



