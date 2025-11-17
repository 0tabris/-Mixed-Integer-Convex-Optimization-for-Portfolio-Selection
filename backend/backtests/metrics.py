"""
Performance metrics for backtesting.
"""
import numpy as np
import pandas as pd
from typing import Dict, Optional


class PerformanceMetrics:
    """
    Compute performance metrics for backtest results.
    """
    
    @staticmethod
    def compute_total_return(returns: pd.Series) -> float:
        """
        Compute total return.
        
        Args:
            returns: Returns series
            
        Returns:
            Total return
        """
        return float((1 + returns).prod() - 1)
    
    @staticmethod
    def compute_annualized_return(returns: pd.Series,
                                  periods_per_year: int = 252) -> float:
        """
        Compute annualized return.
        
        Args:
            returns: Returns series
            periods_per_year: Number of periods per year (252 for daily)
            
        Returns:
            Annualized return
        """
        total_return = PerformanceMetrics.compute_total_return(returns)
        n_periods = len(returns)
        years = n_periods / periods_per_year
        
        if years > 0:
            annualized = (1 + total_return) ** (1 / years) - 1
            return float(annualized)
        return 0.0
    
    @staticmethod
    def compute_volatility(returns: pd.Series,
                         periods_per_year: int = 252) -> float:
        """
        Compute annualized volatility.
        
        Args:
            returns: Returns series
            periods_per_year: Number of periods per year
            
        Returns:
            Annualized volatility
        """
        return float(returns.std() * np.sqrt(periods_per_year))
    
    @staticmethod
    def compute_sharpe_ratio(returns: pd.Series,
                            risk_free_rate: float = 0.0,
                            periods_per_year: int = 252) -> float:
        """
        Compute Sharpe ratio.
        
        Args:
            returns: Returns series
            risk_free_rate: Annual risk-free rate
            periods_per_year: Number of periods per year
            
        Returns:
            Sharpe ratio
        """
        excess_returns = returns - risk_free_rate / periods_per_year
        if excess_returns.std() == 0:
            return 0.0
        
        sharpe = np.sqrt(periods_per_year) * excess_returns.mean() / excess_returns.std()
        return float(sharpe)
    
    @staticmethod
    def compute_sortino_ratio(returns: pd.Series,
                             risk_free_rate: float = 0.0,
                             periods_per_year: int = 252) -> float:
        """
        Compute Sortino ratio (downside deviation).
        
        Args:
            returns: Returns series
            risk_free_rate: Annual risk-free rate
            periods_per_year: Number of periods per year
            
        Returns:
            Sortino ratio
        """
        excess_returns = returns - risk_free_rate / periods_per_year
        downside_returns = excess_returns[excess_returns < 0]
        
        if len(downside_returns) == 0 or downside_returns.std() == 0:
            return 0.0
        
        sortino = np.sqrt(periods_per_year) * excess_returns.mean() / downside_returns.std()
        return float(sortino)
    
    @staticmethod
    def compute_max_drawdown(cumulative_returns: pd.Series) -> Dict:
        """
        Compute maximum drawdown.
        
        Args:
            cumulative_returns: Cumulative returns series
            
        Returns:
            Dictionary with max_drawdown, drawdown_duration, etc.
        """
        running_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - running_max) / running_max
        
        max_drawdown = float(drawdown.min())
        max_drawdown_date = drawdown.idxmin()
        
        # Find drawdown duration
        drawdown_start = None
        for i in range(len(drawdown)):
            if drawdown.iloc[i] < -0.01:  # Start of drawdown
                if drawdown_start is None:
                    drawdown_start = drawdown.index[i]
            else:
                if drawdown_start is not None:
                    break
        
        return {
            'max_drawdown': max_drawdown,
            'max_drawdown_date': max_drawdown_date,
            'drawdown_start': drawdown_start
        }
    
    @staticmethod
    def compute_var(returns: pd.Series, confidence: float = 0.05) -> float:
        """
        Compute Value-at-Risk (VaR).
        
        Args:
            returns: Returns series
            confidence: Confidence level (default 5%)
            
        Returns:
            VaR (negative value)
        """
        return float(returns.quantile(confidence))
    
    @staticmethod
    def compute_cvar(returns: pd.Series, confidence: float = 0.05) -> float:
        """
        Compute Conditional Value-at-Risk (CVaR / Expected Shortfall).
        
        Args:
            returns: Returns series
            confidence: Confidence level (default 5%)
            
        Returns:
            CVaR (negative value)
        """
        var = PerformanceMetrics.compute_var(returns, confidence)
        cvar = returns[returns <= var].mean()
        return float(cvar)
    
    @staticmethod
    def compute_alpha_beta(portfolio_returns: pd.Series,
                          benchmark_returns: pd.Series,
                          risk_free_rate: float = 0.0,
                          periods_per_year: int = 252) -> Dict:
        """
        Compute alpha and beta vs benchmark.
        
        Args:
            portfolio_returns: Portfolio returns
            benchmark_returns: Benchmark returns
            risk_free_rate: Annual risk-free rate
            periods_per_year: Number of periods per year
            
        Returns:
            Dictionary with alpha, beta, and other metrics
        """
        # Align returns
        aligned = pd.DataFrame({
            'portfolio': portfolio_returns,
            'benchmark': benchmark_returns
        }).dropna()
        
        if len(aligned) < 2:
            return {
                'alpha': 0.0,
                'beta': 0.0,
                'correlation': 0.0,
                'r_squared': 0.0
            }
        
        portfolio = aligned['portfolio']
        benchmark = aligned['benchmark']
        
        # Compute beta
        covariance = np.cov(portfolio, benchmark)[0, 1]
        benchmark_variance = benchmark.var()
        
        if benchmark_variance == 0:
            beta = 0.0
        else:
            beta = float(covariance / benchmark_variance)
        
        # Compute alpha (annualized)
        portfolio_mean = portfolio.mean() * periods_per_year
        benchmark_mean = benchmark.mean() * periods_per_year
        alpha = float(portfolio_mean - (risk_free_rate + beta * (benchmark_mean - risk_free_rate)))
        
        # Correlation and R-squared
        correlation = float(portfolio.corr(benchmark))
        r_squared = float(correlation ** 2)
        
        return {
            'alpha': alpha,
            'beta': beta,
            'correlation': correlation,
            'r_squared': r_squared
        }
    
    @staticmethod
    def compute_turnover(weights_history: List[Dict]) -> Dict:
        """
        Compute turnover metrics.
        
        Args:
            weights_history: List of weight dictionaries with 'weights' key
            
        Returns:
            Dictionary with turnover metrics
        """
        if len(weights_history) < 2:
            return {
                'average_turnover': 0.0,
                'total_turnover': 0.0,
                'turnover_per_rebalance': []
            }
        
        turnovers = []
        for i in range(1, len(weights_history)):
            prev_weights = np.array(weights_history[i-1]['weights'])
            curr_weights = np.array(weights_history[i]['weights'])
            turnover = np.sum(np.abs(curr_weights - prev_weights))
            turnovers.append(turnover)
        
        return {
            'average_turnover': float(np.mean(turnovers)),
            'total_turnover': float(np.sum(turnovers)),
            'turnover_per_rebalance': [float(t) for t in turnovers]
        }
    
    @staticmethod
    def compute_net_return(returns: pd.Series,
                          transaction_costs: List[float]) -> pd.Series:
        """
        Compute net returns after transaction costs.
        
        Args:
            returns: Gross returns series
            transaction_costs: List of transaction costs per period
            
        Returns:
            Net returns series
        """
        net_returns = returns.copy()
        
        # Distribute transaction costs (simplified: apply at rebalance points)
        # For now, subtract average cost from each return
        if transaction_costs:
            avg_cost = np.mean(transaction_costs)
            net_returns = net_returns - avg_cost
        
        return net_returns
    
    @staticmethod
    def compute_all_metrics(backtest_result: Dict,
                           risk_free_rate: float = 0.0,
                           periods_per_year: int = 252) -> Dict:
        """
        Compute all performance metrics.
        
        Args:
            backtest_result: Backtest result dictionary
            risk_free_rate: Annual risk-free rate
            periods_per_year: Number of periods per year
            
        Returns:
            Dictionary with all metrics
        """
        returns = backtest_result['portfolio_returns']
        cumulative = (1 + returns).cumprod()
        
        metrics = {
            'return_metrics': {
                'total_return': PerformanceMetrics.compute_total_return(returns),
                'annualized_return': PerformanceMetrics.compute_annualized_return(returns, periods_per_year),
                'sharpe_ratio': PerformanceMetrics.compute_sharpe_ratio(returns, risk_free_rate, periods_per_year),
                'sortino_ratio': PerformanceMetrics.compute_sortino_ratio(returns, risk_free_rate, periods_per_year)
            },
            'risk_metrics': {
                'volatility': PerformanceMetrics.compute_volatility(returns, periods_per_year),
                'max_drawdown': PerformanceMetrics.compute_max_drawdown(cumulative),
                'var_5pct': PerformanceMetrics.compute_var(returns, 0.05),
                'cvar_5pct': PerformanceMetrics.compute_cvar(returns, 0.05)
            },
            'cost_metrics': {
                'total_transaction_costs': float(np.sum(backtest_result.get('transaction_costs', [0]))),
                'average_transaction_cost': float(np.mean(backtest_result.get('transaction_costs', [0]))) if backtest_result.get('transaction_costs') else 0.0
            }
        }
        
        # Turnover
        if 'portfolio_weights' in backtest_result:
            turnover_metrics = PerformanceMetrics.compute_turnover(backtest_result['portfolio_weights'])
            metrics['cost_metrics'].update(turnover_metrics)
        
        # Benchmark comparison
        if backtest_result.get('benchmark_returns') is not None:
            alpha_beta = PerformanceMetrics.compute_alpha_beta(
                returns,
                backtest_result['benchmark_returns'],
                risk_free_rate,
                periods_per_year
            )
            metrics['benchmark_metrics'] = alpha_beta
        
        # Net returns
        if backtest_result.get('transaction_costs'):
            net_returns = PerformanceMetrics.compute_net_return(
                returns,
                backtest_result['transaction_costs']
            )
            metrics['return_metrics']['net_annualized_return'] = PerformanceMetrics.compute_annualized_return(
                net_returns, periods_per_year
            )
        
        return metrics

