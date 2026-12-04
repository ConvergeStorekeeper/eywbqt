# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import numpy as np
import math
from typing import List
from datetime import datetime


class EvaluationMetrics:
    """
    EvaluationMetrics class calculates performance metrics including 
    Cumulative Return, Annualized Return, Sharpe Ratio, and Maximum Drawdown.
    This is an independent mathematical implementation.
    """

    def __init__(self):
        """Initialize the EvaluationMetrics calculator."""
        # No specific initialization needed
        pass

    def calculate_cumulative_return(self, portfolio_values: List[float]) -> float:
        """
        Calculate the cumulative return over the simulation period.
        
        CR = (V_end - V_start) / V_start × 100%
        
        Args:
            portfolio_values: List of portfolio values over time
            
        Returns:
            Cumulative return as a percentage (e.g., 15.5 for 15.5%)
        """
        if not portfolio_values or len(portfolio_values) < 2:
            return 0.0
            
        start_value = portfolio_values[0]
        end_value = portfolio_values[-1]
        
        if start_value == 0:
            return 0.0
            
        cumulative_return = ((end_value - start_value) / start_value) * 100
        return cumulative_return

    def calculate_annualized_return(self, portfolio_values: List[float], 
                                  start_date: str, end_date: str) -> float:
        """
        Calculate the annualized return over the simulation period.
        
        AR = (V_end / V_start)^(1/N) - 1 × 100%
        Where N is the number of years in the simulation.
        
        Args:
            portfolio_values: List of portfolio values over time
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            Annualized return as a percentage (e.g., 15.5 for 15.5%)
        """
        if not portfolio_values or len(portfolio_values) < 2:
            return 0.0
            
        start_value = portfolio_values[0]
        end_value = portfolio_values[-1]
        
        if start_value == 0:
            return 0.0
            
        # Calculate number of years
        try:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            days = (end_dt - start_dt).days
            years = days / 365.0
            
            # Avoid division by zero
            if years <= 0:
                years = 1.0
        except ValueError:
            # If date parsing fails, assume 1 year
            years = 1.0
        
        # Calculate annualized return
        total_return_ratio = end_value / start_value
        if total_return_ratio <= 0:
            return 0.0
            
        annualized_return = (math.pow(total_return_ratio, 1/years) - 1) * 100
        return annualized_return

    def calculate_sharpe_ratio(self, returns: List[float], 
                              risk_free_rate: float = 0.02) -> float:
        """
        Calculate the Sharpe ratio measuring risk-adjusted return.
        
        SR = (R̄ - Rf) / σ
        Where R̄ is the average portfolio return, Rf is the risk-free rate, 
        and σ is the standard deviation of the portfolio returns.
        
        Args:
            returns: List of periodic returns (e.g., daily returns)
            risk_free_rate: Annual risk-free rate as a decimal (e.g., 0.02 for 2%)
            
        Returns:
            Sharpe ratio (typically annualized)
        """
        if not returns or len(returns) < 2:
            return 0.0
            
        # Convert returns to numpy array for calculations
        returns_array = np.array(returns)
        
        # Calculate average return
        avg_return = np.mean(returns_array)
        
        # Convert annual risk-free rate to periodic rate
        # Assuming returns are daily, we convert annual rate to daily
        periods_per_year = 252  # Trading days per year
        periodic_risk_free = risk_free_rate / periods_per_year
        
        # Calculate excess returns
        excess_returns = returns_array - periodic_risk_free
        
        # Calculate Sharpe ratio
        std_excess = np.std(excess_returns)
        if std_excess == 0:
            return 0.0
            
        sharpe_ratio = np.mean(excess_returns) / std_excess
        
        # Annualize the Sharpe ratio
        annualized_sharpe = sharpe_ratio * math.sqrt(periods_per_year)
        
        return annualized_sharpe

    def calculate_max_drawdown(self, portfolio_values: List[float]) -> float:
        """
        Calculate the maximum drawdown.
        
        MDD = max((Peak_t - Trough_t) / Peak_t) × 100%
        Where t∈[0,T]
        
        Args:
            portfolio_values: List of portfolio values over time
            
        Returns:
            Maximum drawdown as a percentage (e.g., 15.5 for 15.5%)
        """
        if not portfolio_values or len(portfolio_values) < 2:
            return 0.0
            
        # Convert to numpy array for calculations
        values = np.array(portfolio_values)
        
        # Calculate running maximum (peak)
        running_max = np.maximum.accumulate(values)
        
        # Calculate drawdown at each point
        # Drawdown = (Peak - Current) / Peak
        drawdown = (running_max - values) / running_max
        
        # Handle division by zero (when peak is 0)
        drawdown = np.where(running_max == 0, 0, drawdown)
        
        # Get maximum drawdown
        max_drawdown = np.max(drawdown) * 100
        
        return max_drawdown
