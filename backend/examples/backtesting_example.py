"""
Backtesting example.
"""
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.backtests.engine import BacktestEngine
from backend.backtests.metrics import PerformanceMetrics
from backend.backtests.visualize import BacktestVisualizer


def main():
    """Run backtesting example."""
    print("Backtesting Example")
    print("=" * 50)
    
    # Initialize engine
    engine = BacktestEngine()
    
    # Run backtest
    print("\nRunning backtest...")
    print("This may take a few minutes...")
    
    try:
        result = engine.run_backtest(
            symbols=['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'META'],
            start_date='2020-01-01',
            end_date='2023-12-31',
            in_sample_days=252,      # 1 year
            out_of_sample_days=63,   # ~3 months
            rebalance_frequency='monthly',
            constraints={
                'cardinality': 5,
                'long_only': True,
                'max_weight': 0.3
            },
            benchmark_symbol='^GSPC'  # S&P 500
        )
        
        # Compute metrics
        print("\nComputing performance metrics...")
        metrics = PerformanceMetrics.compute_all_metrics(result)
        
        # Display results
        print("\n" + "=" * 50)
        print("BACKTEST RESULTS")
        print("=" * 50)
        
        print("\nReturn Metrics:")
        return_metrics = metrics['return_metrics']
        print(f"  Total Return: {return_metrics['total_return']:.2%}")
        print(f"  Annualized Return: {return_metrics['annualized_return']:.2%}")
        print(f"  Sharpe Ratio: {return_metrics['sharpe_ratio']:.2f}")
        print(f"  Sortino Ratio: {return_metrics['sortino_ratio']:.2f}")
        
        print("\nRisk Metrics:")
        risk_metrics = metrics['risk_metrics']
        print(f"  Volatility: {risk_metrics['volatility']:.2%}")
        print(f"  Max Drawdown: {risk_metrics['max_drawdown']['max_drawdown']:.2%}")
        print(f"  VaR (5%): {risk_metrics['var_5pct']:.2%}")
        print(f"  CVaR (5%): {risk_metrics['cvar_5pct']:.2%}")
        
        if 'benchmark_metrics' in metrics:
            print("\nBenchmark Comparison:")
            bench_metrics = metrics['benchmark_metrics']
            print(f"  Alpha: {bench_metrics['alpha']:.2%}")
            print(f"  Beta: {bench_metrics['beta']:.2f}")
            print(f"  Correlation: {bench_metrics['correlation']:.2f}")
            print(f"  R-squared: {bench_metrics['r_squared']:.2f}")
        
        print("\nCost Metrics:")
        cost_metrics = metrics['cost_metrics']
        print(f"  Total Transaction Costs: {cost_metrics['total_transaction_costs']:.4f}")
        print(f"  Average Turnover: {cost_metrics.get('average_turnover', 0):.4f}")
        
        # Generate visualizations
        print("\nGenerating visualizations...")
        visualizer = BacktestVisualizer(result)
        visualizer.generate_report("backtests/reports")
        print("Visualizations saved to backtests/reports/")
        
    except Exception as e:
        print(f"\nError: {str(e)}")
        print("Note: This example requires yfinance and market data access.")
    
    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()

