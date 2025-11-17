"""
Portfolio stability analysis.
"""
import numpy as np
import pandas as pd
from typing import Dict, List
from scipy.stats import pearsonr


class PortfolioStability:
    """
    Analyze portfolio stability across time.
    """
    
    @staticmethod
    def compute_weight_correlation(weights_history: List[Dict]) -> float:
        """
        Compute average correlation of weights across periods.
        
        Args:
            weights_history: List of weight dictionaries
            
        Returns:
            Average correlation
        """
        if len(weights_history) < 2:
            return 1.0
        
        correlations = []
        for i in range(len(weights_history) - 1):
            w1 = np.array(weights_history[i]['weights'])
            w2 = np.array(weights_history[i+1]['weights'])
            
            if w1.std() > 0 and w2.std() > 0:
                corr, _ = pearsonr(w1, w2)
                correlations.append(corr)
        
        return float(np.mean(correlations)) if correlations else 1.0
    
    @staticmethod
    def compute_tracking_error(portfolio_returns: pd.Series,
                               benchmark_returns: pd.Series) -> float:
        """
        Compute tracking error (std of active returns).
        
        Args:
            portfolio_returns: Portfolio returns
            benchmark_returns: Benchmark returns
            
        Returns:
            Tracking error (annualized)
        """
        # Align returns
        aligned = pd.DataFrame({
            'portfolio': portfolio_returns,
            'benchmark': benchmark_returns
        }).dropna()
        
        if len(aligned) < 2:
            return 0.0
        
        active_returns = aligned['portfolio'] - aligned['benchmark']
        tracking_error = active_returns.std() * np.sqrt(252)  # Annualized
        return float(tracking_error)
    
    @staticmethod
    def compute_weight_stability(weights_history: List[Dict]) -> Dict:
        """
        Compute weight stability metrics.
        
        Args:
            weights_history: List of weight dictionaries
            
        Returns:
            Dictionary with stability metrics
        """
        if len(weights_history) < 2:
            return {
                'average_correlation': 1.0,
                'weight_volatility': 0.0,
                'holding_period': 0.0
            }
        
        # Convert to DataFrame
        weights_df = pd.DataFrame([w['weights'] for w in weights_history])
        
        # Average correlation
        avg_corr = PortfolioStability.compute_weight_correlation(weights_history)
        
        # Weight volatility (std of weights over time)
        weight_volatility = float(weights_df.std(axis=0).mean())
        
        # Average holding period (simplified: based on weight changes)
        weight_changes = weights_df.diff().abs().sum(axis=1)
        avg_change = weight_changes.mean()
        holding_period = 1.0 / (avg_change + 1e-6)  # Inverse of turnover
        
        return {
            'average_correlation': avg_corr,
            'weight_volatility': weight_volatility,
            'holding_period': holding_period
        }
    
    @staticmethod
    def compute_composition_changes(weights_history: List[Dict],
                                   threshold: float = 0.01) -> Dict:
        """
        Analyze portfolio composition changes.
        
        Args:
            weights_history: List of weight dictionaries
            threshold: Minimum weight to consider an asset "held"
            
        Returns:
            Dictionary with composition metrics
        """
        if len(weights_history) < 2:
            return {
                'assets_added': 0,
                'assets_removed': 0,
                'assets_stable': 0,
                'composition_stability': 1.0
            }
        
        # Get held assets for each period
        held_assets = []
        for weights_dict in weights_history:
            weights = np.array(weights_dict['weights'])
            held = set(np.where(weights >= threshold)[0])
            held_assets.append(held)
        
        # Compute changes
        assets_added = 0
        assets_removed = 0
        assets_stable = 0
        
        for i in range(1, len(held_assets)):
            prev_held = held_assets[i-1]
            curr_held = held_assets[i]
            
            added = curr_held - prev_held
            removed = prev_held - curr_held
            stable = prev_held & curr_held
            
            assets_added += len(added)
            assets_removed += len(removed)
            assets_stable += len(stable)
        
        n_periods = len(held_assets) - 1
        if n_periods > 0:
            avg_stable = assets_stable / n_periods
            avg_total = (len(held_assets[0]) + len(held_assets[-1])) / 2
            composition_stability = avg_stable / (avg_total + 1e-6)
        else:
            composition_stability = 1.0
        
        return {
            'assets_added': assets_added,
            'assets_removed': assets_removed,
            'assets_stable': assets_stable,
            'composition_stability': float(composition_stability)
        }
    
    @staticmethod
    def compute_turnover_analysis(weights_history: List[Dict]) -> Dict:
        """
        Analyze turnover patterns.
        
        Args:
            weights_history: List of weight dictionaries
            
        Returns:
            Dictionary with turnover analysis
        """
        if len(weights_history) < 2:
            return {
                'average_turnover': 0.0,
                'turnover_volatility': 0.0,
                'max_turnover': 0.0,
                'min_turnover': 0.0
            }
        
        turnovers = []
        for i in range(1, len(weights_history)):
            prev_weights = np.array(weights_history[i-1]['weights'])
            curr_weights = np.array(weights_history[i]['weights'])
            turnover = np.sum(np.abs(curr_weights - prev_weights))
            turnovers.append(turnover)
        
        return {
            'average_turnover': float(np.mean(turnovers)),
            'turnover_volatility': float(np.std(turnovers)),
            'max_turnover': float(np.max(turnovers)),
            'min_turnover': float(np.min(turnovers)),
            'turnover_series': [float(t) for t in turnovers]
        }
    
    @staticmethod
    def compute_all_stability_metrics(backtest_result: Dict,
                                    benchmark_returns: pd.Series = None) -> Dict:
        """
        Compute all stability metrics.
        
        Args:
            backtest_result: Backtest result dictionary
            benchmark_returns: Benchmark returns (optional)
            
        Returns:
            Dictionary with all stability metrics
        """
        weights_history = backtest_result.get('portfolio_weights', [])
        
        metrics = {
            'weight_stability': PortfolioStability.compute_weight_stability(weights_history),
            'composition_changes': PortfolioStability.compute_composition_changes(weights_history),
            'turnover_analysis': PortfolioStability.compute_turnover_analysis(weights_history)
        }
        
        # Tracking error if benchmark available
        if benchmark_returns is not None and 'portfolio_returns' in backtest_result:
            tracking_error = PortfolioStability.compute_tracking_error(
                backtest_result['portfolio_returns'],
                benchmark_returns
            )
            metrics['tracking_error'] = tracking_error
        
        return metrics



