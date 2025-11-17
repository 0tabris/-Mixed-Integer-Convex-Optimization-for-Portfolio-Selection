"""
Data management for backtesting.
"""
import sys
import os
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging

# Add project root to path
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

logger = logging.getLogger(__name__)


class BacktestDataManager:
    """
    Manage market data for backtesting.
    """
    
    def __init__(self):
        """Initialize data manager."""
        self.data_cache = {}
    
    def fetch_market_data(self, symbols: List[str],
                         start_date: str,
                         end_date: str,
                         use_cache: bool = True) -> pd.DataFrame:
        """
        Fetch market data for symbols.
        
        Args:
            symbols: List of stock symbols
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            use_cache: Use cached data if available
            
        Returns:
            DataFrame with prices (columns: symbols, index: dates)
        """
        cache_key = f"{','.join(sorted(symbols))}_{start_date}_{end_date}"
        
        if use_cache and cache_key in self.data_cache:
            logger.info(f"Using cached data for {len(symbols)} symbols")
            return self.data_cache[cache_key].copy()
        
        try:
            import yfinance as yf
            
            logger.info(f"Fetching data for {len(symbols)} symbols from {start_date} to {end_date}")
            data = yf.download(symbols, start=start_date, end=end_date, progress=False)
            
            if data.empty:
                raise ValueError("No data downloaded")
            
            # Handle multi-level columns
            if isinstance(data.columns, pd.MultiIndex):
                if 'Close' in data.columns.levels[0]:
                    prices = data['Close']
                else:
                    prices = data.xs('Close', level=0, axis=1) if 'Close' in data.columns.levels[0] else data.iloc[:, 0]
            else:
                prices = data
            
            # Ensure symbols are columns
            if len(symbols) == 1:
                prices = pd.DataFrame(prices, columns=[symbols[0]])
            
            # Cache data
            if use_cache:
                self.data_cache[cache_key] = prices.copy()
            
            return prices
            
        except ImportError:
            raise ImportError("yfinance required for market data fetching")
        except Exception as e:
            logger.error(f"Error fetching data: {str(e)}", exc_info=True)
            raise
    
    def compute_returns(self, prices: pd.DataFrame,
                       method: str = 'simple') -> pd.DataFrame:
        """
        Compute returns from prices.
        
        Args:
            prices: Price DataFrame
            method: 'simple' or 'log'
            
        Returns:
            Returns DataFrame
        """
        if method == 'simple':
            returns = prices.pct_change().dropna()
        elif method == 'log':
            returns = np.log(prices / prices.shift(1)).dropna()
        else:
            raise ValueError(f"Unknown method: {method}")
        
        return returns
    
    def prepare_rolling_window(self, prices: pd.DataFrame,
                               in_sample_days: int,
                               out_of_sample_days: int,
                               start_date: Optional[str] = None,
                               end_date: Optional[str] = None) -> List[Dict]:
        """
        Prepare rolling window data for backtesting.
        
        Args:
            prices: Price DataFrame
            in_sample_days: Number of days for in-sample period
            out_of_sample_days: Number of days for out-of-sample period
            start_date: Start date (optional, defaults to first date)
            end_date: End date (optional, defaults to last date)
            
        Returns:
            List of window dictionaries with in-sample and out-of-sample data
        """
        if start_date:
            prices = prices[prices.index >= start_date]
        if end_date:
            prices = prices[prices.index <= end_date]
        
        windows = []
        current_date = prices.index[0]
        last_date = prices.index[-1]
        
        while current_date < last_date:
            # In-sample period
            in_sample_end = current_date + timedelta(days=in_sample_days)
            in_sample_data = prices[(prices.index >= current_date) & 
                                   (prices.index < in_sample_end)]
            
            if len(in_sample_data) < in_sample_days * 0.8:  # Require at least 80% of days
                current_date = in_sample_end
                continue
            
            # Out-of-sample period
            out_of_sample_start = in_sample_end
            out_of_sample_end = out_of_sample_start + timedelta(days=out_of_sample_days)
            out_of_sample_data = prices[(prices.index >= out_of_sample_start) & 
                                       (prices.index < out_of_sample_end)]
            
            if len(out_of_sample_data) == 0:
                break
            
            windows.append({
                'window_id': len(windows),
                'in_sample_start': current_date,
                'in_sample_end': in_sample_end,
                'out_of_sample_start': out_of_sample_start,
                'out_of_sample_end': out_of_sample_end,
                'in_sample_prices': in_sample_data,
                'out_of_sample_prices': out_of_sample_data,
                'in_sample_returns': self.compute_returns(in_sample_data),
                'out_of_sample_returns': self.compute_returns(out_of_sample_data)
            })
            
            # Move to next window (can overlap or be adjacent)
            current_date = out_of_sample_start
        
        logger.info(f"Prepared {len(windows)} rolling windows")
        return windows
    
    def fetch_benchmark_data(self, benchmark_symbol: str,
                            start_date: str,
                            end_date: str) -> pd.DataFrame:
        """
        Fetch benchmark data (e.g., S&P 500).
        
        Args:
            benchmark_symbol: Benchmark symbol (e.g., '^GSPC' for S&P 500)
            start_date: Start date
            end_date: End date
            
        Returns:
            Benchmark price DataFrame
        """
        return self.fetch_market_data([benchmark_symbol], start_date, end_date, use_cache=True)
    
    def estimate_parameters(self, returns: pd.DataFrame,
                            method: str = 'sample') -> Dict:
        """
        Estimate expected returns and covariance from historical data.
        
        Args:
            returns: Returns DataFrame
            method: Estimation method ('sample', 'shrinkage', 'factor')
            
        Returns:
            Dictionary with expected_returns and covariance
        """
        if method == 'sample':
            # Sample mean and covariance
            expected_returns = returns.mean().values * 252  # Annualized
            covariance = returns.cov().values * 252  # Annualized
            
            return {
                'expected_returns': expected_returns,
                'covariance': covariance,
                'method': 'sample'
            }
        
        elif method == 'shrinkage':
            # Shrinkage estimator (simplified)
            sample_mean = returns.mean().values * 252
            sample_cov = returns.cov().values * 252
            
            # Shrink towards identity
            shrinkage = 0.5
            n = len(sample_mean)
            target = np.eye(n) * np.trace(sample_cov) / n
            
            shrunk_cov = (1 - shrinkage) * sample_cov + shrinkage * target
            
            return {
                'expected_returns': sample_mean,
                'covariance': shrunk_cov,
                'method': 'shrinkage',
                'shrinkage': shrinkage
            }
        
        else:
            raise ValueError(f"Unknown method: {method}")
    
    def preprocess_data(self, prices: pd.DataFrame,
                       min_periods: int = 20,
                       fill_method: str = 'forward') -> pd.DataFrame:
        """
        Preprocess price data.
        
        Args:
            prices: Price DataFrame
            min_periods: Minimum number of periods required
            fill_method: Method to fill missing values ('forward', 'backward', 'interpolate')
            
        Returns:
            Preprocessed DataFrame
        """
        # Remove symbols with insufficient data
        valid_symbols = prices.columns[prices.notna().sum() >= min_periods]
        prices = prices[valid_symbols]
        
        # Fill missing values
        if fill_method == 'forward':
            prices = prices.fillna(method='ffill')
        elif fill_method == 'backward':
            prices = prices.fillna(method='bfill')
        elif fill_method == 'interpolate':
            prices = prices.interpolate()
        
        # Drop remaining NaN
        prices = prices.dropna()
        
        return prices



