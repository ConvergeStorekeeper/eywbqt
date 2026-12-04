# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
## baseline_strategies.py
import pandas as pd
import numpy as np
import ta
from typing import Dict, List, Any
from config import Config


class BaselineStrategies:
    """
    BaselineStrategies class implements traditional trading strategies 
    (Buy&Hold, MACD, KDJ+RSI, ZMR, SMA) for performance comparison.
    """

    def __init__(self, config: Config):
        """
        Initialize the BaselineStrategies with configuration.
        
        Args:
            config: Configuration object containing trading parameters
        """
        self.config = config
        self.trading_config = config.trading_config

    def buy_and_hold(self, symbols: List[str], prices: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """
        Implement Buy and Hold strategy: Invest equal amounts in all selected stocks 
        and hold them throughout the simulation period.
        
        Args:
            symbols: List of stock symbols (e.g., ["AAPL", "GOOGL"])
            prices: Dictionary mapping symbol to DataFrame with OHLCV data
            
        Returns:
            Dictionary containing portfolio value over time and performance metrics
        """
        # Get initial capital from config
        initial_capital = self.trading_config.get("initial_capital", 300000)
        
        # Calculate equal allocation per symbol
        allocation_per_symbol = initial_capital / len(symbols)
        
        # Initialize portfolio tracking
        portfolio_values = []
        positions = {}  # Track number of shares held for each symbol
        
        # Get all unique dates across all symbols
        all_dates = set()
        for symbol in symbols:
            if symbol in prices and not prices[symbol].empty:
                all_dates.update(prices[symbol]['Date'].dt.date)
        
        # Sort dates chronologically
        sorted_dates = sorted(list(all_dates))
        
        # Initialize positions at the beginning
        for symbol in symbols:
            if symbol in prices and not prices[symbol].empty:
                # Get first day's closing price
                first_day_data = prices[symbol].iloc[0]
                first_close = first_day_data['Close']
                # Calculate number of shares to buy
                shares = allocation_per_symbol / first_close
                positions[symbol] = shares
        
        # Calculate portfolio value for each day
        for date in sorted_dates:
            daily_value = 0.0
            
            for symbol in symbols:
                if symbol in positions and symbol in prices:
                    # Find price for this date
                    symbol_prices = prices[symbol]
                    date_match = symbol_prices[symbol_prices['Date'].dt.date == date]
                    
                    if not date_match.empty:
                        close_price = date_match.iloc[0]['Close']
                        daily_value += positions[symbol] * close_price
            
            portfolio_values.append({
                'date': date,
                'portfolio_value': daily_value
            })
        
        # Calculate final performance metrics
        if portfolio_values:
            start_value = portfolio_values[0]['portfolio_value']
            end_value = portfolio_values[-1]['portfolio_value']
            total_return = (end_value - start_value) / start_value if start_value > 0 else 0
        else:
            start_value = initial_capital
            end_value = initial_capital
            total_return = 0
        
        return {
            'strategy': 'BuyAndHold',
            'portfolio_values': portfolio_values,
            'start_value': start_value,
            'end_value': end_value,
            'total_return': total_return,
            'positions': positions
        }

    def macd_strategy(self, symbols: List[str], prices: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """
        Implement MACD Strategy: A trend-following momentum strategy that generates 
        buy and sell signals based on the crossover points between the MACD line and signal line.
        
        Args:
            symbols: List of stock symbols (e.g., ["AAPL", "GOOGL"])
            prices: Dictionary mapping symbol to DataFrame with OHLCV data
            
        Returns:
            Dictionary containing portfolio value over time and performance metrics
        """
        # Get trading parameters from config
        initial_capital = self.trading_config.get("initial_capital", 300000)
        commission_rate = self.trading_config.get("commission_rate", 0.001)
        slippage_factor = self.trading_config.get("slippage_factor", 0.0005)
        
        # Initialize portfolio tracking
        cash = initial_capital
        positions = {symbol: 0.0 for symbol in symbols}  # Number of shares held
        portfolio_values = []
        
        # Get all unique dates across all symbols
        all_dates = set()
        for symbol in symbols:
            if symbol in prices and not prices[symbol].empty:
                all_dates.update(prices[symbol]['Date'].dt.date)
        
        # Sort dates chronologically
        sorted_dates = sorted(list(all_dates))
        
        # Process each day
        for date in sorted_dates:
            daily_value = cash  # Start with cash value
            
            # Process each symbol for trading signals
            for symbol in symbols:
                if symbol not in prices or prices[symbol].empty:
                    continue
                
                # Get price data up to current date
                symbol_prices = prices[symbol]
                available_data = symbol_prices[symbol_prices['Date'].dt.date <= date]
                
                if len(available_data) < 26:  # Need enough data for MACD (typically 26 periods)
                    # Just add current position value to daily value
                    if symbol in positions and positions[symbol] > 0:
                        today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                        if not today_data.empty:
                            close_price = today_data.iloc[0]['Close']
                            daily_value += positions[symbol] * close_price
                    continue
                
                # Calculate MACD indicators
                close_series = available_data['Close']
                macd_indicator = ta.trend.MACD(close=close_series)
                
                macd_line = macd_indicator.macd()
                signal_line = macd_indicator.macd_signal()
                
                # Need at least 2 values to detect crossover
                if len(macd_line) < 2 or len(signal_line) < 2:
                    # Just add current position value to daily value
                    if symbol in positions and positions[symbol] > 0:
                        today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                        if not today_data.empty:
                            close_price = today_data.iloc[0]['Close']
                            daily_value += positions[symbol] * close_price
                    continue
                
                # Get latest values
                current_macd = macd_line.iloc[-1]
                current_signal = signal_line.iloc[-1]
                prev_macd = macd_line.iloc[-2]
                prev_signal = signal_line.iloc[-2]
                
                # Get today's price for execution
                today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                if today_data.empty:
                    # Just add current position value to daily value
                    if symbol in positions and positions[symbol] > 0:
                        close_price = available_data.iloc[-1]['Close']
                        daily_value += positions[symbol] * close_price
                    continue
                
                close_price = today_data.iloc[0]['Close']
                
                # Check for MACD crossover signals
                # Bullish crossover: MACD crosses above signal line
                if prev_macd <= prev_signal and current_macd > current_signal:
                    # Buy signal
                    if positions[symbol] <= 0:  # Not already long
                        # Calculate how much to invest (use remaining cash divided by remaining symbols)
                        remaining_symbols = len([s for s in symbols if s == symbol or positions[s] == 0])
                        if remaining_symbols > 0:
                            invest_amount = cash / remaining_symbols
                            # Account for commissions and slippage
                            cost = invest_amount * (1 + commission_rate + slippage_factor)
                            if cash >= cost:
                                shares_to_buy = invest_amount / close_price
                                positions[symbol] += shares_to_buy
                                cash -= cost
                
                # Bearish crossover: MACD crosses below signal line
                elif prev_macd >= prev_signal and current_macd < current_signal:
                    # Sell signal
                    if positions[symbol] > 0:  # Currently long
                        shares_to_sell = positions[symbol]
                        sell_amount = shares_to_sell * close_price
                        # Account for commissions and slippage
                        proceeds = sell_amount * (1 - commission_rate - slippage_factor)
                        positions[symbol] = 0
                        cash += proceeds
            
            # Calculate total portfolio value (cash + positions)
            for symbol in symbols:
                if symbol in positions and positions[symbol] > 0:
                    today_data = prices[symbol][prices[symbol]['Date'].dt.date == date]
                    if not today_data.empty:
                        close_price = today_data.iloc[0]['Close']
                        daily_value += positions[symbol] * close_price
            
            portfolio_values.append({
                'date': date,
                'portfolio_value': daily_value,
                'cash': cash,
                'positions_value': daily_value - cash
            })
        
        # Calculate final performance metrics
        if portfolio_values:
            start_value = portfolio_values[0]['portfolio_value']
            end_value = portfolio_values[-1]['portfolio_value']
            total_return = (end_value - start_value) / start_value if start_value > 0 else 0
        else:
            start_value = initial_capital
            end_value = initial_capital
            total_return = 0
        
        return {
            'strategy': 'MACD',
            'portfolio_values': portfolio_values,
            'start_value': start_value,
            'end_value': end_value,
            'total_return': total_return,
            'final_cash': cash,
            'final_positions': positions
        }

    def kdj_rsi_strategy(self, symbols: List[str], prices: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """
        Implement KDJ and RSI Strategy: A momentum strategy combining KDJ (stochastic oscillator) 
        and RSI (relative strength index) indicators to identify overbought and oversold conditions 
        for trading signals.
        
        Args:
            symbols: List of stock symbols (e.g., ["AAPL", "GOOGL"])
            prices: Dictionary mapping symbol to DataFrame with OHLCV data
            
        Returns:
            Dictionary containing portfolio value over time and performance metrics
        """
        # Get trading parameters from config
        initial_capital = self.trading_config.get("initial_capital", 300000)
        commission_rate = self.trading_config.get("commission_rate", 0.001)
        slippage_factor = self.trading_config.get("slippage_factor", 0.0005)
        
        # Initialize portfolio tracking
        cash = initial_capital
        positions = {symbol: 0.0 for symbol in symbols}  # Number of shares held
        portfolio_values = []
        
        # Get all unique dates across all symbols
        all_dates = set()
        for symbol in symbols:
            if symbol in prices and not prices[symbol].empty:
                all_dates.update(prices[symbol]['Date'].dt.date)
        
        # Sort dates chronologically
        sorted_dates = sorted(list(all_dates))
        
        # Process each day
        for date in sorted_dates:
            daily_value = cash  # Start with cash value
            
            # Process each symbol for trading signals
            for symbol in symbols:
                if symbol not in prices or prices[symbol].empty:
                    continue
                
                # Get price data up to current date
                symbol_prices = prices[symbol]
                available_data = symbol_prices[symbol_prices['Date'].dt.date <= date]
                
                if len(available_data) < 14:  # Need enough data for KDJ and RSI (typically 14 periods)
                    # Just add current position value to daily value
                    if symbol in positions and positions[symbol] > 0:
                        today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                        if not today_data.empty:
                            close_price = today_data.iloc[0]['Close']
                            daily_value += positions[symbol] * close_price
                    continue
                
                # Calculate KDJ and RSI indicators
                high_series = available_data['High']
                low_series = available_data['Low']
                close_series = available_data['Close']
                
                # Calculate Stochastic oscillator (KDJ)
                stoch_indicator = ta.momentum.StochasticOscillator(
                    high=high_series, low=low_series, close=close_series, window=14, smooth_window=3
                )
                k_percent = stoch_indicator.stoch()
                d_percent = stoch_indicator.stoch_signal()
                # J line is typically 3*K - 2*D
                j_percent = 3 * k_percent - 2 * d_percent
                
                # Calculate RSI
                rsi_indicator = ta.momentum.RSIIndicator(close=close_series, window=14)
                rsi_value = rsi_indicator.rsi()
                
                # Need at least 2 values to detect crossover
                if len(k_percent) < 2 or len(d_percent) < 2 or len(rsi_value) < 2:
                    # Just add current position value to daily value
                    if symbol in positions and positions[symbol] > 0:
                        today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                        if not today_data.empty:
                            close_price = today_data.iloc[0]['Close']
                            daily_value += positions[symbol] * close_price
                    continue
                
                # Get latest values
                current_k = k_percent.iloc[-1]
                current_d = d_percent.iloc[-1]
                current_j = j_percent.iloc[-1] if not j_percent.empty else 0
                current_rsi = rsi_value.iloc[-1]
                prev_k = k_percent.iloc[-2]
                prev_d = d_percent.iloc[-2]
                prev_rsi = rsi_value.iloc[-2]
                
                # Get today's price for execution
                today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                if today_data.empty:
                    # Just add current position value to daily value
                    if symbol in positions and positions[symbol] > 0:
                        close_price = available_data.iloc[-1]['Close']
                        daily_value += positions[symbol] * close_price
                    continue
                
                close_price = today_data.iloc[0]['Close']
                
                # Define overbought and oversold thresholds
                # For KDJ: typically overbought > 80, oversold < 20
                # For RSI: typically overbought > 70, oversold < 30
                k_overbought = 80
                k_oversold = 20
                rsi_overbought = 70
                rsi_oversold = 30
                
                # Check for bullish signal: both indicators moving from oversold to neutral/overbought
                bullish_signal = (
                    (prev_k <= k_oversold and current_k > k_oversold) or
                    (prev_rsi <= rsi_oversold and current_rsi > rsi_oversold)
                )
                
                # Check for bearish signal: both indicators moving from overbought to neutral/oversold
                bearish_signal = (
                    (prev_k >= k_overbought and current_k < k_overbought) or
                    (prev_rsi >= rsi_overbought and current_rsi < rsi_overbought)
                )
                
                if bullish_signal:
                    # Buy signal
                    if positions[symbol] <= 0:  # Not already long
                        remaining_symbols = len([s for s in symbols if s == symbol or positions[s] == 0])
                        if remaining_symbols > 0:
                            invest_amount = cash / remaining_symbols
                            cost = invest_amount * (1 + commission_rate + slippage_factor)
                            if cash >= cost:
                                shares_to_buy = invest_amount / close_price
                                positions[symbol] += shares_to_buy
                                cash -= cost
                
                elif bearish_signal:
                    # Sell signal
                    if positions[symbol] > 0:  # Currently long
                        shares_to_sell = positions[symbol]
                        sell_amount = shares_to_sell * close_price
                        proceeds = sell_amount * (1 - commission_rate - slippage_factor)
                        positions[symbol] = 0
                        cash += proceeds
            
            # Calculate total portfolio value (cash + positions)
            for symbol in symbols:
                if symbol in positions and positions[symbol] > 0:
                    today_data = prices[symbol][prices[symbol]['Date'].dt.date == date]
                    if not today_data.empty:
                        close_price = today_data.iloc[0]['Close']
                        daily_value += positions[symbol] * close_price
            
            portfolio_values.append({
                'date': date,
                'portfolio_value': daily_value,
                'cash': cash,
                'positions_value': daily_value - cash
            })
        
        # Calculate final performance metrics
        if portfolio_values:
            start_value = portfolio_values[0]['portfolio_value']
            end_value = portfolio_values[-1]['portfolio_value']
            total_return = (end_value - start_value) / start_value if start_value > 0 else 0
        else:
            start_value = initial_capital
            end_value = initial_capital
            total_return = 0
        
        return {
            'strategy': 'KDJRSI',
            'portfolio_values': portfolio_values,
            'start_value': start_value,
            'end_value': end_value,
            'total_return': total_return,
            'final_cash': cash,
            'final_positions': positions
        }

    def zmr_strategy(self, symbols: List[str], prices: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """
        Implement ZMR (Z-Score Mean Reversion) Strategy: A mean reversion strategy 
        that uses z-score of price relative to moving average to identify overbought/oversold conditions.
        
        Args:
            symbols: List of stock symbols (e.g., ["AAPL", "GOOGL"])
            prices: Dictionary mapping symbol to DataFrame with OHLCV data
            
        Returns:
            Dictionary containing portfolio value over time and performance metrics
        """
        # Get trading parameters from config
        initial_capital = self.trading_config.get("initial_capital", 300000)
        commission_rate = self.trading_config.get("commission_rate", 0.001)
        slippage_factor = self.trading_config.get("slippage_factor", 0.0005)
        
        # ZMR parameters
        lookback_period = 20  # Period for moving average and std
        z_entry_threshold = 2.0  # Z-score threshold for entry
        z_exit_threshold = 0.5   # Z-score threshold for exit
        
        # Initialize portfolio tracking
        cash = initial_capital
        positions = {symbol: 0.0 for symbol in symbols}
        portfolio_values = []
        
        # Get all unique dates across all symbols
        all_dates = set()
        for symbol in symbols:
            if symbol in prices and not prices[symbol].empty:
                all_dates.update(prices[symbol]['Date'].dt.date)
        
        sorted_dates = sorted(list(all_dates))
        
        # Process each day
        for date in sorted_dates:
            daily_value = cash
            
            for symbol in symbols:
                if symbol not in prices or prices[symbol].empty:
                    continue
                
                symbol_prices = prices[symbol]
                available_data = symbol_prices[symbol_prices['Date'].dt.date <= date]
                
                if len(available_data) < lookback_period:
                    if symbol in positions and positions[symbol] > 0:
                        today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                        if not today_data.empty:
                            close_price = today_data.iloc[0]['Close']
                            daily_value += positions[symbol] * close_price
                    continue
                
                close_series = available_data['Close']
                
                # Calculate rolling mean and std
                rolling_mean = close_series.rolling(window=lookback_period).mean()
                rolling_std = close_series.rolling(window=lookback_period).std()
                
                current_price = close_series.iloc[-1]
                current_mean = rolling_mean.iloc[-1]
                current_std = rolling_std.iloc[-1]
                
                if current_std == 0 or pd.isna(current_std) or pd.isna(current_mean):
                    if symbol in positions and positions[symbol] > 0:
                        today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                        if not today_data.empty:
                            close_price = today_data.iloc[0]['Close']
                            daily_value += positions[symbol] * close_price
                    continue
                
                # Calculate z-score
                z_score = (current_price - current_mean) / current_std
                
                # Get today's price for execution
                today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                if today_data.empty:
                    if symbol in positions and positions[symbol] > 0:
                        close_price = available_data.iloc[-1]['Close']
                        daily_value += positions[symbol] * close_price
                    continue
                
                close_price = today_data.iloc[0]['Close']
                
                # Mean reversion signals
                # Price significantly below mean (negative z-score) -> Buy
                if z_score < -z_entry_threshold and positions[symbol] <= 0:
                    remaining_symbols = len([s for s in symbols if s == symbol or positions[s] == 0])
                    if remaining_symbols > 0:
                        invest_amount = cash / remaining_symbols
                        cost = invest_amount * (1 + commission_rate + slippage_factor)
                        if cash >= cost:
                            shares_to_buy = invest_amount / close_price
                            positions[symbol] += shares_to_buy
                            cash -= cost
                
                # Price significantly above mean (positive z-score) -> Sell
                elif z_score > z_entry_threshold and positions[symbol] > 0:
                    shares_to_sell = positions[symbol]
                    sell_amount = shares_to_sell * close_price
                    proceeds = sell_amount * (1 - commission_rate - slippage_factor)
                    positions[symbol] = 0
                    cash += proceeds
                
                # Exit signal: z-score returns to near zero
                elif abs(z_score) < z_exit_threshold and positions[symbol] > 0:
                    shares_to_sell = positions[symbol]
                    sell_amount = shares_to_sell * close_price
                    proceeds = sell_amount * (1 - commission_rate - slippage_factor)
                    positions[symbol] = 0
                    cash += proceeds
            
            # Calculate total portfolio value
            for symbol in symbols:
                if symbol in positions and positions[symbol] > 0:
                    today_data = prices[symbol][prices[symbol]['Date'].dt.date == date]
                    if not today_data.empty:
                        close_price = today_data.iloc[0]['Close']
                        daily_value += positions[symbol] * close_price
            
            portfolio_values.append({
                'date': date,
                'portfolio_value': daily_value,
                'cash': cash,
                'positions_value': daily_value - cash
            })
        
        if portfolio_values:
            start_value = portfolio_values[0]['portfolio_value']
            end_value = portfolio_values[-1]['portfolio_value']
            total_return = (end_value - start_value) / start_value if start_value > 0 else 0
        else:
            start_value = initial_capital
            end_value = initial_capital
            total_return = 0
        
        return {
            'strategy': 'ZMR',
            'portfolio_values': portfolio_values,
            'start_value': start_value,
            'end_value': end_value,
            'total_return': total_return,
            'final_cash': cash,
            'final_positions': positions
        }

    def sma_strategy(self, symbols: List[str], prices: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """
        Implement SMA (Simple Moving Average) Crossover Strategy: A trend-following strategy 
        that generates buy/sell signals based on crossover of short-term and long-term SMAs.
        
        Args:
            symbols: List of stock symbols (e.g., ["AAPL", "GOOGL"])
            prices: Dictionary mapping symbol to DataFrame with OHLCV data
            
        Returns:
            Dictionary containing portfolio value over time and performance metrics
        """
        # Get trading parameters from config
        initial_capital = self.trading_config.get("initial_capital", 300000)
        commission_rate = self.trading_config.get("commission_rate", 0.001)
        slippage_factor = self.trading_config.get("slippage_factor", 0.0005)
        
        # SMA parameters
        short_window = 20
        long_window = 50
        
        # Initialize portfolio tracking
        cash = initial_capital
        positions = {symbol: 0.0 for symbol in symbols}
        portfolio_values = []
        
        # Get all unique dates across all symbols
        all_dates = set()
        for symbol in symbols:
            if symbol in prices and not prices[symbol].empty:
                all_dates.update(prices[symbol]['Date'].dt.date)
        
        sorted_dates = sorted(list(all_dates))
        
        # Process each day
        for date in sorted_dates:
            daily_value = cash
            
            for symbol in symbols:
                if symbol not in prices or prices[symbol].empty:
                    continue
                
                symbol_prices = prices[symbol]
                available_data = symbol_prices[symbol_prices['Date'].dt.date <= date]
                
                if len(available_data) < long_window:
                    if symbol in positions and positions[symbol] > 0:
                        today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                        if not today_data.empty:
                            close_price = today_data.iloc[0]['Close']
                            daily_value += positions[symbol] * close_price
                    continue
                
                close_series = available_data['Close']
                
                # Calculate SMAs
                sma_short = ta.trend.SMAIndicator(close=close_series, window=short_window).sma_indicator()
                sma_long = ta.trend.SMAIndicator(close=close_series, window=long_window).sma_indicator()
                
                if len(sma_short) < 2 or len(sma_long) < 2:
                    if symbol in positions and positions[symbol] > 0:
                        today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                        if not today_data.empty:
                            close_price = today_data.iloc[0]['Close']
                            daily_value += positions[symbol] * close_price
                    continue
                
                current_sma_short = sma_short.iloc[-1]
                current_sma_long = sma_long.iloc[-1]
                prev_sma_short = sma_short.iloc[-2]
                prev_sma_long = sma_long.iloc[-2]
                
                # Get today's price for execution
                today_data = symbol_prices[symbol_prices['Date'].dt.date == date]
                if today_data.empty:
                    if symbol in positions and positions[symbol] > 0:
                        close_price = available_data.iloc[-1]['Close']
                        daily_value += positions[symbol] * close_price
                    continue
                
                close_price = today_data.iloc[0]['Close']
                
                # Golden Cross: short SMA crosses above long SMA -> Buy
                if prev_sma_short <= prev_sma_long and current_sma_short > current_sma_long:
                    if positions[symbol] <= 0:
                        remaining_symbols = len([s for s in symbols if s == symbol or positions[s] == 0])
                        if remaining_symbols > 0:
                            invest_amount = cash / remaining_symbols
                            cost = invest_amount * (1 + commission_rate + slippage_factor)
                            if cash >= cost:
                                shares_to_buy = invest_amount / close_price
                                positions[symbol] += shares_to_buy
                                cash -= cost
                
                # Death Cross: short SMA crosses below long SMA -> Sell
                elif prev_sma_short >= prev_sma_long and current_sma_short < current_sma_long:
                    if positions[symbol] > 0:
                        shares_to_sell = positions[symbol]
                        sell_amount = shares_to_sell * close_price
                        proceeds = sell_amount * (1 - commission_rate - slippage_factor)
                        positions[symbol] = 0
                        cash += proceeds
            
            # Calculate total portfolio value
            for symbol in symbols:
                if symbol in positions and positions[symbol] > 0:
                    today_data = prices[symbol][prices[symbol]['Date'].dt.date == date]
                    if not today_data.empty:
                        close_price = today_data.iloc[0]['Close']
                        daily_value += positions[symbol] * close_price
            
            portfolio_values.append({
                'date': date,
                'portfolio_value': daily_value,
                'cash': cash,
                'positions_value': daily_value - cash
            })
        
        if portfolio_values:
            start_value = portfolio_values[0]['portfolio_value']
            end_value = portfolio_values[-1]['portfolio_value']
            total_return = (end_value - start_value) / start_value if start_value > 0 else 0
        else:
            start_value = initial_capital
            end_value = initial_capital
            total_return = 0
        
        return {
            'strategy': 'SMA',
            'portfolio_values': portfolio_values,
            'start_value': start_value,
            'end_value': end_value,
            'total_return': total_return,
            'final_cash': cash,
            'final_positions': positions
        }