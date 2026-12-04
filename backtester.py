## backtester.py
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any
from config import Config
from data_loader import DataLoader
from communication_protocol import CommunicationProtocol
from analyst_team import (
    FundamentalAnalyst,
    SentimentAnalyst,
    NewsAnalyst,
    TechnicalAnalyst,
)
from researcher_team import BullishResearcher, BearishResearcher
from trader_agent import TraderAgent
from risk_manager import RiskManager
from fund_manager import FundManager
from baseline_strategies import BaselineStrategies


class Backtester:
    """
    Backtester class orchestrates the trading simulation for the TradingAgents framework.
    It runs the full agent pipeline for each trading day and tracks portfolio performance.
    """

    def __init__(self, data_loader: DataLoader, config: Config):
        """
        Initialize the Backtester with data loader and configuration.

        Args:
            data_loader: DataLoader instance for fetching market data
            config: Configuration object containing trading parameters
        """
        self.data_loader = data_loader
        self.config = config
        self.trading_config = config.trading_config
        self.comm_protocol = CommunicationProtocol()

        # Initialize agent teams
        self.fundamental_analyst = FundamentalAnalyst(config)
        self.sentiment_analyst = SentimentAnalyst(config)
        self.news_analyst = NewsAnalyst(config)
        self.technical_analyst = TechnicalAnalyst(config)
        self.bullish_researcher = BullishResearcher(config)
        self.bearish_researcher = BearishResearcher(config)
        self.trader_agent = TraderAgent(config)
        self.risk_manager = RiskManager(config)
        self.fund_manager = FundManager(config)
        self.baseline_strategies = BaselineStrategies(config)

        # Portfolio state
        self.cash = 0.0
        self.positions = {}  # symbol -> shares
        self.portfolio_history = []  # List of dicts with date and portfolio_value

    def run_trading_agents_strategy(
        self, symbols: List[str], start_date: str, end_date: str
    ) -> Dict[str, Any]:
        """
        Run the TradingAgents multi-agent strategy for the given period.

        Args:
            symbols: List of stock symbols to trade
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            Dictionary containing portfolio values over time and performance data
        """
        # Initialize portfolio
        initial_capital = self.trading_config.get("initial_capital", 300000)
        self.cash = initial_capital
        self.positions = {symbol: 0.0 for symbol in symbols}
        self.portfolio_history = []

        # Get trading days (business days between start and end)
        trading_days = self._get_trading_days(start_date, end_date)
        if not trading_days:
            print("No trading days in the specified range")
            return {"portfolio_values": []}

        # Pre-load historical prices for all symbols for the entire period
        # to avoid repeated API calls
        print(f"Pre-loading historical prices for {symbols} from {start_date} to {end_date}...")
        all_prices = self.data_loader.load_historical_prices(symbols, start_date, end_date)

        # Pre-load financial statements (static for the period)
        print("Pre-loading financial statements...")
        financials_cache = {}
        for symbol in symbols:
            financials_cache[symbol] = self.data_loader.load_financial_statements(symbol)

        debate_rounds = self.config.trading_config.get("communication", {}).get("debate_rounds", 3)

        # Run simulation for each trading day
        for day_idx, current_date in enumerate(trading_days):
            date_str = current_date.strftime("%Y-%m-%d")
            print(f"\n--- Processing {date_str} ({day_idx + 1}/{len(trading_days)}) ---")

            # Get price data up to current date for each symbol
            current_prices = {}
            for symbol in symbols:
                if symbol in all_prices:
                    df = all_prices[symbol]
                    # Filter to dates <= current_date
                    df = df[pd.to_datetime(df['Date']).dt.date <= current_date.date()]
                    if not df.empty:
                        current_prices[symbol] = df

            # Process each symbol
            for symbol in symbols:
                if symbol not in current_prices or current_prices[symbol].empty:
                    print(f"  No price data for {symbol} on {date_str}, skipping...")
                    continue

                try:
                    # Get today's close price for execution
                    today_data = current_prices[symbol][
                        pd.to_datetime(current_prices[symbol]['Date']).dt.strftime("%Y-%m-%d") == date_str
                    ]
                    if today_data.empty:
                        print(f"  No today's data for {symbol} on {date_str}, skipping...")
                        continue

                    close_price = today_data.iloc[0]['Close']

                    # Load day-specific data
                    print(f"  Loading data for {symbol}...")
                    news_data = self.data_loader.load_news_data(symbol, date_str)
                    sentiment_data = self.data_loader.load_social_sentiment(symbol, date_str)
                    financial_data = financials_cache.get(symbol, {})
                    indicators = self.data_loader.calculate_technical_indicators(symbol, current_prices)

                    # Run analyst team
                    print(f"  Running analyst team for {symbol}...")
                    analyst_reports = []

                    # Fundamental Analyst
                    fund_analysis = self.fundamental_analyst.analyze(symbol, financial_data)
                    fund_report = self.comm_protocol.create_analyst_report("fundamental", fund_analysis)
                    analyst_reports.append(fund_report)

                    # Sentiment Analyst
                    sent_analysis = self.sentiment_analyst.analyze(symbol, sentiment_data)
                    sent_report = self.comm_protocol.create_analyst_report("sentiment", sent_analysis)
                    analyst_reports.append(sent_report)

                    # News Analyst
                    news_analysis = self.news_analyst.analyze(symbol, news_data)
                    news_report = self.comm_protocol.create_analyst_report("news", news_analysis)
                    analyst_reports.append(news_report)

                    # Technical Analyst
                    tech_analysis = self.technical_analyst.analyze(symbol, current_prices, indicators)
                    tech_report = self.comm_protocol.create_analyst_report("technical", tech_analysis)
                    analyst_reports.append(tech_report)

                    # Run researcher team
                    print(f"  Running researcher team for {symbol}...")
                    bullish_opinion = self.bullish_researcher.form_opinion(analyst_reports)
                    bearish_opinion = self.bearish_researcher.form_opinion(analyst_reports)

                    # Debate rounds
                    for round_num in range(1, debate_rounds + 1):
                        bullish_opinion = self.bullish_researcher.debate(bearish_opinion, round_num)
                        bearish_opinion = self.bearish_researcher.debate(bullish_opinion, round_num)

                    # Create debate record (facilitator summary)
                    facilitator_summary = self._create_facilitator_summary(bullish_opinion, bearish_opinion)
                    debate_record = self.comm_protocol.create_debate_record(
                        bullish_opinion, bearish_opinion, facilitator_summary
                    )

                    # Run trader agent
                    print(f"  Running trader agent for {symbol}...")
                    trading_decision = self.trader_agent.make_decision(analyst_reports, debate_record)
                    trading_decision_doc = self.comm_protocol.create_trading_decision(
                        trading_decision, trading_decision.get("rationale", {})
                    )

                    # Run risk manager
                    print(f"  Running risk manager for {symbol}...")
                    risk_assessment = self.risk_manager.assess_risk(trading_decision)
                    adjusted_strategy = self.risk_manager.adjust_strategy(risk_assessment)
                    risk_assessment_doc = self.comm_protocol.create_risk_assessment(risk_assessment)

                    # Run fund manager
                    print(f"  Running fund manager for {symbol}...")
                    approved_trade = self.fund_manager.approve_trade(adjusted_strategy)
                    execution_result = self.fund_manager.execute_trade(approved_trade)

                    # Execute trade in our portfolio simulation
                    self._execute_trade_in_portfolio(symbol, execution_result, close_price, date_str)

                except Exception as e:
                    print(f"  Error processing {symbol} on {date_str}: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    continue

            # Record portfolio value at end of day
            self._record_portfolio_value(current_date, current_prices)

        return {
            "portfolio_values": self.portfolio_history,
            "final_cash": self.cash,
            "final_positions": self.positions
        }

    def _execute_trade_in_portfolio(
        self, symbol: str, execution_result: Dict[str, Any], close_price: float, date_str: str
    ) -> None:
        """
        Execute a trade in the simulated portfolio.

        Args:
            symbol: Stock symbol
            execution_result: Execution result from fund manager
            close_price: Today's closing price for the symbol
            date_str: Current date string
        """
        if not execution_result.get("approved", False):
            return

        action = execution_result.get("action", "HOLD")
        quantity_pct = execution_result.get("quantity_pct", 0.0)

        # Calculate current portfolio value
        portfolio_value = self.cash
        for sym, shares in self.positions.items():
            if shares > 0:
                # Use close_price for the symbol we're trading, for others we'd need their prices
                # For simplicity, we'll use the current symbol's price as proxy
                portfolio_value += shares * close_price

        if action == "BUY" and quantity_pct > 0:
            target_cash_amount = quantity_pct * portfolio_value
            actual_cash_amount = min(target_cash_amount, self.cash)

            if actual_cash_amount > 0 and close_price > 0:
                shares_to_buy = actual_cash_amount / close_price
                self.cash -= actual_cash_amount
                self.positions[symbol] += shares_to_buy
                print(f"    Executed BUY: {shares_to_buy:.2f} shares of {symbol} at ${close_price:.2f}")

        elif action == "SELL" and quantity_pct > 0:
            # Sell quantity_pct of portfolio value worth of this symbol
            target_cash_amount = quantity_pct * portfolio_value
            max_shares = self.positions.get(symbol, 0)
            max_cash = max_shares * close_price
            actual_cash_amount = min(target_cash_amount, max_cash)

            if actual_cash_amount > 0 and max_shares > 0 and close_price > 0:
                shares_to_sell = actual_cash_amount / close_price
                self.cash += actual_cash_amount
                self.positions[symbol] -= shares_to_sell
                print(f"    Executed SELL: {shares_to_sell:.2f} shares of {symbol} at ${close_price:.2f}")

        # HOLD does nothing

    def _record_portfolio_value(self, current_date: datetime, current_prices: Dict[str, Any]) -> None:
        """
        Record the portfolio value at the end of the day.

        Args:
            current_date: Current date
            current_prices: Dictionary of price DataFrames for each symbol
        """
        portfolio_value = self.cash
        current_date_str = current_date.strftime("%Y-%m-%d")
        for symbol, shares in self.positions.items():
            if shares > 0 and symbol in current_prices:
                # Get today's close price - compare using date strings for robustness
                df = current_prices[symbol]
                df_dates = pd.to_datetime(df['Date']).dt.strftime("%Y-%m-%d")
                today_data = df[df_dates == current_date_str]
                if not today_data.empty:
                    close_price = today_data.iloc[0]['Close']
                    portfolio_value += shares * close_price

        self.portfolio_history.append({
            "date": current_date_str,
            "portfolio_value": portfolio_value
        })
        print(f"  Portfolio value: ${portfolio_value:,.2f}")

    def _get_trading_days(self, start_date: str, end_date: str) -> List[datetime]:
        """
        Get list of trading days (business days) between start and end dates.

        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            List of datetime objects for each trading day
        """
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

        trading_days = []
        current = start
        while current <= end:
            # Skip weekends (Monday=0, Sunday=6)
            if current.weekday() < 5:
                trading_days.append(current)
            current += timedelta(days=1)

        return trading_days

    def _create_facilitator_summary(
        self, bullish_view: Dict[str, Any], bearish_view: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a facilitator summary from the debate.

        Args:
            bullish_view: Bullish researcher's final perspective
            bearish_view: Bearish researcher's final perspective

        Returns:
            Facilitator summary dictionary
        """
        bullish_conf = bullish_view.get("confidence", 0.5)
        bearish_conf = bearish_view.get("confidence", 0.5)

        if bullish_conf > bearish_conf + 0.1:
            consensus = "Bullish consensus reached"
            confidence_level = "high" if bullish_conf > 0.7 else "medium"
        elif bearish_conf > bullish_conf + 0.1:
            consensus = "Bearish consensus reached"
            confidence_level = "high" if bearish_conf > 0.7 else "medium"
        else:
            consensus = "No clear consensus - mixed views"
            confidence_level = "low"

        return {
            "consensus": consensus,
            "confidence_level": confidence_level,
            "bullish_confidence": bullish_conf,
            "bearish_confidence": bearish_conf
        }

    def run_baseline_strategy(
        self, strategy_name: str, symbols: List[str], start_date: str, end_date: str
    ) -> Dict[str, Any]:
        """
        Run a baseline strategy for comparison.

        Args:
            strategy_name: Name of the baseline strategy
            symbols: List of stock symbols
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            Dictionary containing portfolio values over time
        """
        # Load historical prices for all symbols
        prices = self.data_loader.load_historical_prices(symbols, start_date, end_date)

        # Run the appropriate baseline strategy
        if strategy_name == "BuyAndHold":
            result = self.baseline_strategies.buy_and_hold(symbols, prices)
        elif strategy_name == "MACD":
            result = self.baseline_strategies.macd_strategy(symbols, prices)
        elif strategy_name == "KDJRSI":
            result = self.baseline_strategies.kdj_rsi_strategy(symbols, prices)
        elif strategy_name == "ZMR":
            result = self.baseline_strategies.zmr_strategy(symbols, prices)
        elif strategy_name == "SMA":
            result = self.baseline_strategies.sma_strategy(symbols, prices)
        else:
            raise ValueError(f"Unknown baseline strategy: {strategy_name}")

        # Convert to expected format
        portfolio_values = []
        for pv in result.get("portfolio_values", []):
            portfolio_values.append({
                "date": pv["date"].strftime("%Y-%m-%d") if hasattr(pv["date"], "strftime") else str(pv["date"]),
                "portfolio_value": pv["portfolio_value"]
            })

        return {
            "portfolio_values": portfolio_values,
            "start_value": result.get("start_value", 0),
            "end_value": result.get("end_value", 0),
            "total_return": result.get("total_return", 0)
        }