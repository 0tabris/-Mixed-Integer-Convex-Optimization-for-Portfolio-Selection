"""
Backtesting engine.
"""
import sys
import os
import numpy as np
import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime
import logging

# Add project root to path
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.backtests.data import BacktestDataManager
from backend.services.solver_service import SolverService

logger = logging.getLogger(__name__)


class BacktestEngine:
    """
    Backtesting engine for portfolio optimization.
    """
    
    def __init__(self, solver_options: Optional[Dict] = None):
        """
        Initialize backtesting engine.
        
        Args:
            solver_options: Solver configuration options
        """
        self.data_manager = BacktestDataManager()
        self.solver_service = SolverService()
        self.solver_options = solver_options or {}
        self.results = []
    
    def run_backtest(self, symbols: List[str],
                    start_date: str,
                    end_date: str,
                    in_sample_days: int = 252,  # 1 year
                    out_of_sample_days: int = 63,  # ~3 months
                    rebalance_frequency: str = 'monthly',
                    constraints: Optional[Dict] = None,
                    benchmark_symbol: Optional[str] = None) -> Dict:
        """
        Run backtest on given symbols and date range.
        
        Args:
            symbols: List of stock symbols
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            in_sample_days: Days for in-sample period
            out_of_sample_days: Days for out-of-sample period
            rebalance_frequency: 'daily', 'weekly', 'monthly', 'quarterly'
            constraints: Portfolio constraints
            benchmark_symbol: Benchmark symbol (e.g., '^GSPC')
            
        Returns:
            Backtest results dictionary
        """
        logger.info(f"Starting backtest for {len(symbols)} symbols from {start_date} to {end_date}")
        
        # Fetch market data
        prices = self.data_manager.fetch_market_data(symbols, start_date, end_date)
        prices = self.data_manager.preprocess_data(prices)
        
        # Update symbols to valid ones
        symbols = list(prices.columns)
        
        # Prepare rolling windows
        windows = self.data_manager.prepare_rolling_window(
            prices, in_sample_days, out_of_sample_days
        )
        
        if not windows:
            raise ValueError("No valid windows found for backtesting")
        
        # Fetch benchmark if provided
        benchmark_returns = None
        if benchmark_symbol:
            try:
                benchmark_prices = self.data_manager.fetch_benchmark_data(
                    benchmark_symbol, start_date, end_date
                )
                benchmark_returns = self.data_manager.compute_returns(benchmark_prices)
            except Exception as e:
                logger.warning(f"Could not fetch benchmark data: {str(e)}")
        
        # Run backtest for each window
        portfolio_returns = []
        portfolio_weights = []
        rebalance_dates = []
        transaction_costs = []
        
        for window in windows:
            try:
                # Estimate parameters from in-sample data
                params = self.data_manager.estimate_parameters(
                    window['in_sample_returns'],
                    method='sample'
                )
                
                # Solve optimization problem
                problem_data = {
                    'assets': list(range(len(symbols))),
                    'expected_returns': params['expected_returns'],
                    'covariance_matrix': params['covariance'],
                    'constraints': constraints or {}
                }
                
                solution = self.solver_service.solve(
                    assets=problem_data['assets'],
                    expected_returns=params['expected_returns'],
                    covariance_matrix=params['covariance'],
                    constraints=constraints or {},
                    solver_options=self.solver_options
                )
                
                if solution['status'] != 'optimal':
                    logger.warning(f"Window {window['window_id']}: Optimization failed")
                    continue
                
                weights = np.array(solution['solution'])
                
                # Compute out-of-sample returns
                out_of_sample_returns = window['out_of_sample_returns']
                portfolio_window_returns = (out_of_sample_returns.values @ weights)
                
                # Store results
                portfolio_returns.extend(portfolio_window_returns)
                portfolio_weights.append({
                    'date': window['out_of_sample_start'],
                    'weights': weights.tolist(),
                    'symbols': symbols
                })
                rebalance_dates.append(window['out_of_sample_start'])
                
                # Compute transaction costs (simplified)
                if len(portfolio_weights) > 1:
                    prev_weights = np.array(portfolio_weights[-2]['weights'])
                    turnover = np.sum(np.abs(weights - prev_weights))
                    transaction_cost = turnover * 0.001  # 0.1% transaction cost
                    transaction_costs.append(transaction_cost)
                else:
                    transaction_costs.append(0.0)
                
            except Exception as e:
                logger.error(f"Error in window {window['window_id']}: {str(e)}", exc_info=True)
                continue
        
        # Create results DataFrame
        if portfolio_returns:
            # Align dates with returns
            all_dates = []
            for window in windows:
                all_dates.extend(window['out_of_sample_returns'].index.tolist())
            
            # Take first len(portfolio_returns) dates
            dates = all_dates[:len(portfolio_returns)]
            
            portfolio_returns_series = pd.Series(portfolio_returns, index=dates)
            
            # Compute benchmark returns if available
            benchmark_returns_series = None
            if benchmark_returns is not None:
                # Align benchmark returns with portfolio dates
                benchmark_returns_series = benchmark_returns.reindex(dates).iloc[:, 0]
            
            result = {
                'symbols': symbols,
                'start_date': start_date,
                'end_date': end_date,
                'portfolio_returns': portfolio_returns_series,
                'benchmark_returns': benchmark_returns_series,
                'portfolio_weights': portfolio_weights,
                'rebalance_dates': rebalance_dates,
                'transaction_costs': transaction_costs,
                'windows': len(windows),
                'constraints': constraints
            }
            
            self.results.append(result)
            return result
        else:
            raise ValueError("No valid portfolio returns generated")
    
    def run_multiple_backtests(self, configs: List[Dict]) -> List[Dict]:
        """
        Run multiple backtests with different configurations.
        
        Args:
            configs: List of backtest configuration dictionaries
            
        Returns:
            List of backtest results
        """
        results = []
        
        for i, config in enumerate(configs):
            logger.info(f"Running backtest {i+1}/{len(configs)}")
            try:
                result = self.run_backtest(**config)
                results.append(result)
            except Exception as e:
                logger.error(f"Backtest {i+1} failed: {str(e)}", exc_info=True)
                continue
        
        return results
    
    def get_cumulative_returns(self, result: Dict) -> pd.Series:
        """
        Compute cumulative returns from backtest result.
        
        Args:
            result: Backtest result dictionary
            
        Returns:
            Cumulative returns Series
        """
        returns = result['portfolio_returns']
        cumulative = (1 + returns).cumprod()
        return cumulative
    
    def get_cumulative_benchmark(self, result: Dict) -> Optional[pd.Series]:
        """
        Compute cumulative benchmark returns.
        
        Args:
            result: Backtest result dictionary
            
        Returns:
            Cumulative benchmark returns Series or None
        """
        if result.get('benchmark_returns') is not None:
            benchmark = result['benchmark_returns']
            cumulative = (1 + benchmark).cumprod()
            return cumulative
        return None



