# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
## main.py
import os
import yaml
from datetime import datetime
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
from backtester import Backtester
from evaluation_metrics import EvaluationMetrics
from baseline_strategies import BaselineStrategies


def main() -> None:
    """
    Main entry point for the TradingAgents framework.
    Initializes components, runs backtests, and reports performance.
    """
    # Load configuration
    config = Config("config.yaml")
    
    # Initialize core components
    data_loader = DataLoader(config)
    communication_protocol = CommunicationProtocol()
    
    # Initialize analyst team
    fundamental_analyst = FundamentalAnalyst(config)
    sentiment_analyst = SentimentAnalyst(config)
    news_analyst = NewsAnalyst(config)
    technical_analyst = TechnicalAnalyst(config)
    
    # Initialize researcher team
    bullish_researcher = BullishResearcher(config)
    bearish_researcher = BearishResearcher(config)
    
    # Initialize trading agents
    trader_agent = TraderAgent(config)
    risk_manager = RiskManager(config)
    fund_manager = FundManager(config)
    
    # Initialize evaluation and baseline components
    backtester = Backtester(data_loader, config)
    evaluation_metrics = EvaluationMetrics()
    baseline_strategies = BaselineStrategies(config)
    
    # Get trading parameters from config
    symbols = config.data_config.get("symbols", ["AAPL"])
    start_date = config.data_config.get("start_date", "2024-01-01")
    end_date = config.data_config.get("end_date", "2024-03-29")
    initial_capital = config.trading_config.get("initial_capital", 300000)
    
    print(f"Starting TradingAgents backtest for {symbols} from {start_date} to {end_date}")
    print(f"Initial capital: ${initial_capital:,.2f}")
    
    # Run TradingAgents strategy
    print("\nRunning TradingAgents strategy...")
    ta_results = backtester.run_trading_agents_strategy(symbols, start_date, end_date)
    
    # Run baseline strategies
    print("Running baseline strategies...")
    baseline_results = {}
    for strategy_name in config.trading_config.get("backtesting", {}).get(
        "baseline_strategies", ["BuyAndHold", "MACD", "KDJRSI", "ZMR", "SMA"]
    ):
        print(f"  Running {strategy_name} strategy...")
        baseline_results[strategy_name] = backtester.run_baseline_strategy(
            strategy_name, symbols, start_date, end_date
        )
    
    # Calculate and display performance metrics
    print("\n" + "="*60)
    print("BACKTESTING RESULTS")
    print("="*60)
    
    # Prepare results for evaluation
    all_results = {"TradingAgents": ta_results}
    all_results.update(baseline_results)
    
    # Calculate metrics for each strategy
    metrics_summary = {}
    for strategy_name, results in all_results.items():
        portfolio_values = [day["portfolio_value"] for day in results.get("portfolio_values", [])]
        if not portfolio_values:
            print(f"Warning: No portfolio values for {strategy_name}")
            continue
        
        # Calculate metrics
        cr = evaluation_metrics.calculate_cumulative_return(portfolio_values)
        ar = evaluation_metrics.calculate_annualized_return(
            portfolio_values, start_date, end_date
        )
        # Calculate daily returns for Sharpe ratio
        daily_returns = []
        for i in range(1, len(portfolio_values)):
            daily_return = (portfolio_values[i] - portfolio_values[i-1]) / portfolio_values[i-1]
            daily_returns.append(daily_return)
        sr = evaluation_metrics.calculate_sharpe_ratio(
            daily_returns, 
            risk_free_rate=config.trading_config.get("risk_free_rate", 0.02)
        )
        mdd = evaluation_metrics.calculate_max_drawdown(portfolio_values)
        
        metrics_summary[strategy_name] = {
            "Cumulative Return (%)": cr,
            "Annualized Return (%)": ar,
            "Sharpe Ratio": sr,
            "Maximum Drawdown (%)": mdd,
            "End Value ($)": portfolio_values[-1] if portfolio_values else 0,
        }
    
    # Print results table
    print(f"{'Strategy':<20} {'CR (%)':>10} {'AR (%)':>10} {'Sharpe':>10} {'MDD (%)':>10} {'End Value':>15}")
    print("-"*80)
    for strategy_name, metrics in metrics_summary.items():
        print(
            f"{strategy_name:<20} "
            f"{metrics['Cumulative Return (%)']:>10.2f} "
            f"{metrics['Annualized Return (%)']:>10.2f} "
            f"{metrics['Sharpe Ratio']:>10.2f} "
            f"{metrics['Maximum Drawdown (%)']:>10.2f} "
            f"${metrics['End Value ($)']:>14,.2f}"
        )
    
    # Calculate improvement over best baseline
    if "TradingAgents" in metrics_summary and len(baseline_results) > 0:
        baseline_cr = [
            metrics["Cumulative Return (%)"] 
            for name, metrics in metrics_summary.items() 
            if name != "TradingAgents"
        ]
        if baseline_cr:
            best_baseline_cr = max(baseline_cr)
            ta_cr = metrics_summary["TradingAgents"]["Cumulative Return (%)"]
            improvement = ta_cr - best_baseline_cr
            print("\n" + "-"*80)
            print(
                f"TradingAgents outperformed best baseline by: {improvement:.2f}% "
                f"(CR: {ta_cr:.2f}% vs {best_baseline_cr:.2f}%)"
            )
    
    print("="*80)
    print("Backtesting completed successfully.")


if __name__ == "__main__":
    # Load config to check which API key is needed
    import yaml
    with open("config.yaml", 'r') as f:
        config_data = yaml.safe_load(f)
    
    provider = config_data.get("llm", {}).get("provider", "openai").lower()
    
    # Provider to required env var mapping (None = local, no key needed)
    PROVIDER_ENV_VARS = {
        "openai": "OPENAI_API_KEY",
        "openrouter": "OPENROUTER_API_KEY",
        "groq": "GROQ_API_KEY",
        "together": "TOGETHER_API_KEY",
        "deepinfra": "DEEPINFRA_API_KEY",
        "fireworks": "FIREWORKS_API_KEY",
        "cerebras": "CEREBRAS_API_KEY",
        "huggingface": "HF_API_KEY",
        "ollama": None,
        "lmstudio": None,
    }
    
    # Provider to signup URL mapping
    PROVIDER_URLS = {
        "openai": "https://platform.openai.com/api-keys",
        "openrouter": "https://openrouter.ai/keys",
        "groq": "https://console.groq.com/keys",
        "together": "https://api.together.xyz/settings/api-keys",
        "deepinfra": "https://deepinfra.com/dash/api_keys",
        "fireworks": "https://fireworks.ai/account/api-keys",
        "cerebras": "https://cloud.cerebras.ai/api-keys",
        "huggingface": "https://huggingface.co/settings/tokens",
        "ollama": "https://ollama.ai",
        "lmstudio": "https://lmstudio.ai",
    }
    
    if provider == "auto":
        # Auto mode: Config class will handle validation
        pass
    elif provider in PROVIDER_ENV_VARS:
        env_var = PROVIDER_ENV_VARS[provider]
        if env_var and env_var not in os.environ:
            url = PROVIDER_URLS.get(provider, "the provider's website")
            raise EnvironmentError(
                f"{env_var} environment variable must be set for {provider} provider. "
                f"Get one from {url}"
            )
        elif not env_var:
            # Local provider - just warn
            print(f"Using local provider: {provider}. Ensure the local server is running.")
    else:
        supported = ", ".join(sorted(PROVIDER_ENV_VARS.keys())) + ", auto"
        raise ValueError(f"Unsupported provider: {provider}. Supported: {supported}")
    
    main()
