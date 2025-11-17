"""
Visualization tools for backtesting.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Optional, List
import os

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)


class BacktestVisualizer:
    """
    Visualize backtest results.
    """
    
    def __init__(self, backtest_result: Dict):
        """
        Initialize visualizer.
        
        Args:
            backtest_result: Backtest result dictionary
        """
        self.result = backtest_result
        self.portfolio_returns = backtest_result['portfolio_returns']
        self.benchmark_returns = backtest_result.get('benchmark_returns')
        self.portfolio_weights = backtest_result.get('portfolio_weights', [])
    
    def plot_cumulative_returns(self, output_file: Optional[str] = None):
        """
        Plot cumulative returns.
        
        Args:
            output_file: Output file path (optional)
        """
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Portfolio cumulative returns
        portfolio_cumulative = (1 + self.portfolio_returns).cumprod()
        ax.plot(portfolio_cumulative.index, portfolio_cumulative.values,
               label='Portfolio', linewidth=2, color='blue')
        
        # Benchmark cumulative returns
        if self.benchmark_returns is not None:
            benchmark_cumulative = (1 + self.benchmark_returns).cumprod()
            ax.plot(benchmark_cumulative.index, benchmark_cumulative.values,
                   label='Benchmark', linewidth=2, color='red', linestyle='--')
        
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Cumulative Return', fontsize=12)
        ax.set_title('Cumulative Returns', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Saved plot to {output_file}")
        else:
            plt.show()
    
    def plot_drawdown(self, output_file: Optional[str] = None):
        """
        Plot drawdown chart.
        
        Args:
            output_file: Output file path (optional)
        """
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Compute drawdown
        cumulative = (1 + self.portfolio_returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        
        ax.fill_between(drawdown.index, drawdown.values, 0,
                       alpha=0.3, color='red', label='Drawdown')
        ax.plot(drawdown.index, drawdown.values,
               linewidth=1, color='darkred')
        
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Drawdown', fontsize=12)
        ax.set_title('Portfolio Drawdown', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.set_ylim(bottom=min(drawdown.min() * 1.1, -0.5))
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Saved plot to {output_file}")
        else:
            plt.show()
    
    def plot_portfolio_composition(self, output_file: Optional[str] = None,
                                   top_n: int = 10):
        """
        Plot portfolio composition heatmap.
        
        Args:
            output_file: Output file path (optional)
            top_n: Number of top holdings to show
        """
        if not self.portfolio_weights:
            print("No portfolio weights data available")
            return
        
        # Create weights DataFrame
        dates = [w['date'] for w in self.portfolio_weights]
        symbols = self.portfolio_weights[0].get('symbols', [])
        
        weights_matrix = np.array([w['weights'] for w in self.portfolio_weights])
        
        # Get top N assets by average weight
        avg_weights = weights_matrix.mean(axis=0)
        top_indices = np.argsort(-avg_weights)[:top_n]
        
        # Filter to top N
        weights_matrix = weights_matrix[:, top_indices]
        if symbols:
            top_symbols = [symbols[i] if i < len(symbols) else f"Asset {i}" 
                          for i in top_indices]
        else:
            top_symbols = [f"Asset {i}" for i in top_indices]
        
        # Create DataFrame
        weights_df = pd.DataFrame(weights_matrix, index=dates, columns=top_symbols)
        
        # Plot heatmap
        fig, ax = plt.subplots(figsize=(14, 8))
        sns.heatmap(weights_df.T, cmap='YlOrRd', annot=False, fmt='.2f',
                   cbar_kws={'label': 'Weight'}, ax=ax)
        
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Asset', fontsize=12)
        ax.set_title(f'Portfolio Composition (Top {top_n} Holdings)', 
                    fontsize=14, fontweight='bold')
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Saved plot to {output_file}")
        else:
            plt.show()
    
    def plot_turnover(self, output_file: Optional[str] = None):
        """
        Plot turnover time series.
        
        Args:
            output_file: Output file path (optional)
        """
        if len(self.portfolio_weights) < 2:
            print("Insufficient data for turnover plot")
            return
        
        # Compute turnover
        turnovers = []
        dates = []
        
        for i in range(1, len(self.portfolio_weights)):
            prev_weights = np.array(self.portfolio_weights[i-1]['weights'])
            curr_weights = np.array(self.portfolio_weights[i]['weights'])
            turnover = np.sum(np.abs(curr_weights - prev_weights))
            turnovers.append(turnover)
            dates.append(self.portfolio_weights[i]['date'])
        
        fig, ax = plt.subplots(figsize=(14, 6))
        
        ax.bar(dates, turnovers, alpha=0.7, color='steelblue', width=20)
        ax.axhline(y=np.mean(turnovers), color='red', linestyle='--',
                  label=f'Average: {np.mean(turnovers):.3f}')
        
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Turnover', fontsize=12)
        ax.set_title('Portfolio Turnover per Rebalance', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Saved plot to {output_file}")
        else:
            plt.show()
    
    def plot_returns_distribution(self, output_file: Optional[str] = None):
        """
        Plot returns distribution.
        
        Args:
            output_file: Output file path (optional)
        """
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Histogram
        axes[0].hist(self.portfolio_returns.values, bins=50, alpha=0.7, color='steelblue')
        axes[0].axvline(x=0, color='red', linestyle='--', linewidth=2)
        axes[0].set_xlabel('Return', fontsize=12)
        axes[0].set_ylabel('Frequency', fontsize=12)
        axes[0].set_title('Returns Distribution', fontsize=12, fontweight='bold')
        axes[0].grid(True, alpha=0.3)
        
        # Q-Q plot
        from scipy import stats
        stats.probplot(self.portfolio_returns.values, dist="norm", plot=axes[1])
        axes[1].set_title('Q-Q Plot (Normal)', fontsize=12, fontweight='bold')
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"Saved plot to {output_file}")
        else:
            plt.show()
    
    def generate_report(self, output_dir: str = "backtests/reports"):
        """
        Generate comprehensive backtest report.
        
        Args:
            output_dir: Output directory for reports
        """
        os.makedirs(output_dir, exist_ok=True)
        
        print("Generating backtest report...")
        
        # Generate all plots
        self.plot_cumulative_returns(os.path.join(output_dir, "cumulative_returns.png"))
        self.plot_drawdown(os.path.join(output_dir, "drawdown.png"))
        self.plot_portfolio_composition(os.path.join(output_dir, "composition.png"))
        self.plot_turnover(os.path.join(output_dir, "turnover.png"))
        self.plot_returns_distribution(os.path.join(output_dir, "returns_distribution.png"))
        
        print(f"Report generated in {output_dir}")



