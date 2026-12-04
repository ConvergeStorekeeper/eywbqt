# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
## analyst_team.py
import json
from typing import Dict, Any, List
from agent_base import AgentBase
from config import Config
from communication_protocol import CommunicationProtocol


class FundamentalAnalyst(AgentBase):
    """
    Fundamental Analyst agent that analyzes financial statements and key metrics
    to assess the intrinsic value and financial health of a company.
    """

    def __init__(self, config: Config):
        """
        Initialize the FundamentalAnalyst agent.

        Args:
            config: Configuration object containing LLM and other settings
        """
        super().__init__(
            name="Fundamental Analyst",
            role="fundamental_analyst",
            config=config
        )
        self.comm_protocol = CommunicationProtocol()

    def analyze(self, symbol: str, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze financial data and provide fundamental assessment.

        Args:
            symbol: Stock symbol (e.g., "AAPL")
            financial_data: Dictionary containing financial statements and key metrics

        Returns:
            Dictionary representing the fundamental analysis
        """
        # Prepare context from financial data
        context = self._prepare_financial_context(symbol, financial_data)

        # Construct prompt for fundamental analysis
        prompt = f"""
You are a Fundamental Analyst in a financial trading firm. Your task is to analyze the provided 
financial data for {symbol} and provide a comprehensive fundamental assessment.

Financial Data:
{context}

Based on this data, provide a fundamental analysis covering:
1. Valuation assessment (P/E, P/B, PEG ratios relative to industry/sector)
2. Financial health (debt levels, liquidity, profitability margins)
3. Growth trends (revenue, earnings growth)
4. Return metrics (ROE, ROA)
5. Key strengths and weaknesses
6. Overall fundamental outlook

Your response MUST be a valid JSON object with the following structure:
{{
  "symbol": "{symbol}",
  "analysis_type": "fundamental",
  "valuation": {{
    "pe_ratio": float,
    "forward_pe": float,
    "peg_ratio": float,
    "price_to_book": float,
    "assessment": "UNDERVALUED" or "FAIRLY_VALUED" or "OVERVALUED"
  }},
  "financial_health": {{
    "debt_to_equity": float,
    "current_ratio": float,
    "quick_ratio": float,
    "profit_margin": float,
    "operating_margin": float,
    "assessment": "STRONG" or "ADEQUATE" or "WEAK"
  }},
  "growth": {{
    "revenue_growth": float,
    "earnings_growth": float,
    "assessment": "HIGH" or "MODERATE" or "LOW"
  }},
  "returns": {{
    "roe": float,
    "roa": float,
    "assessment": "EXCELLENT" or "GOOD" or "POOR"
  }},
  "key_strengths": [string],
  "key_weaknesses": [string],
  "insights": [string],
  "recommendations": [string],
  "key_metrics": {{
    "pe_ratio": float,
    "roe": float,
    "debt_to_equity": float
  }}
}}
"""

        try:
            # Use quick-thinking model for faster analysis
            model = self.config.llm_config.get("models", {}).get("quick_thinking", "gpt-4o-mini")
            response = self._call_llm(prompt, model)
            analysis = self._parse_json_response(response)
            return self._validate_analysis(analysis, symbol, "fundamental")
        except Exception as e:
            print(f"Error in FundamentalAnalyst.analyze for {symbol}: {str(e)}")
            return self._get_default_analysis(symbol, "fundamental")

    def _prepare_financial_context(self, symbol: str, financial_data: Dict[str, Any]) -> str:
        """Prepare financial data context for the LLM prompt."""
        key_metrics = financial_data.get("key_metrics", {})
        income_stmt = financial_data.get("income_statement", {})
        balance_sheet = financial_data.get("balance_sheet", {})
        cash_flow = financial_data.get("cash_flow", {})

        def convert_timestamps(obj):
            """Recursively convert Timestamp keys to strings."""
            if isinstance(obj, dict):
                return {str(k): convert_timestamps(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_timestamps(item) for item in obj]
            return obj

        context_parts = [
            f"SYMBOL: {symbol}",
            f"KEY METRICS: {json.dumps(key_metrics, indent=2)}",
        ]

        if income_stmt:
            income_stmt_converted = convert_timestamps(income_stmt)
            context_parts.append(f"INCOME STATEMENT (latest): {json.dumps(dict(list(income_stmt_converted.items())[:5]), indent=2)}")
        if balance_sheet:
            balance_sheet_converted = convert_timestamps(balance_sheet)
            context_parts.append(f"BALANCE SHEET (latest): {json.dumps(dict(list(balance_sheet_converted.items())[:5]), indent=2)}")
        if cash_flow:
            cash_flow_converted = convert_timestamps(cash_flow)
            context_parts.append(f"CASH FLOW (latest): {json.dumps(dict(list(cash_flow_converted.items())[:5]), indent=2)}")

        return "\n\n".join(context_parts)

    def _validate_analysis(self, analysis: Dict[str, Any], symbol: str, analysis_type: str) -> Dict[str, Any]:
        """Validate and ensure the analysis dictionary has the required structure."""
        validated = {
            "symbol": symbol,
            "analysis_type": analysis_type,
            "valuation": analysis.get("valuation", {
                "pe_ratio": 0.0,
                "forward_pe": 0.0,
                "peg_ratio": 0.0,
                "price_to_book": 0.0,
                "assessment": "UNKNOWN"
            }),
            "financial_health": analysis.get("financial_health", {
                "debt_to_equity": 0.0,
                "current_ratio": 0.0,
                "quick_ratio": 0.0,
                "profit_margin": 0.0,
                "operating_margin": 0.0,
                "assessment": "UNKNOWN"
            }),
            "growth": analysis.get("growth", {
                "revenue_growth": 0.0,
                "earnings_growth": 0.0,
                "assessment": "UNKNOWN"
            }),
            "returns": analysis.get("returns", {
                "roe": 0.0,
                "roa": 0.0,
                "assessment": "UNKNOWN"
            }),
            "key_strengths": analysis.get("key_strengths", ["Data unavailable"]),
            "key_weaknesses": analysis.get("key_weaknesses", ["Data unavailable"]),
            "insights": analysis.get("insights", ["Analysis unavailable"]),
            "recommendations": analysis.get("recommendations", ["No recommendation"]),
            "key_metrics": analysis.get("key_metrics", {
                "pe_ratio": 0.0,
                "roe": 0.0,
                "debt_to_equity": 0.0
            })
        }

        # Ensure lists are actually lists
        for key in ["key_strengths", "key_weaknesses", "insights", "recommendations"]:
            if not isinstance(validated[key], list):
                validated[key] = [str(validated[key])] if validated[key] else []

        return validated

    def _get_default_analysis(self, symbol: str, analysis_type: str) -> Dict[str, Any]:
        """Return a default analysis structure in case of errors."""
        return {
            "symbol": symbol,
            "analysis_type": analysis_type,
            "valuation": {
                "pe_ratio": 0.0,
                "forward_pe": 0.0,
                "peg_ratio": 0.0,
                "price_to_book": 0.0,
                "assessment": "UNKNOWN"
            },
            "financial_health": {
                "debt_to_equity": 0.0,
                "current_ratio": 0.0,
                "quick_ratio": 0.0,
                "profit_margin": 0.0,
                "operating_margin": 0.0,
                "assessment": "UNKNOWN"
            },
            "growth": {
                "revenue_growth": 0.0,
                "earnings_growth": 0.0,
                "assessment": "UNKNOWN"
            },
            "returns": {
                "roe": 0.0,
                "roa": 0.0,
                "assessment": "UNKNOWN"
            },
            "key_strengths": ["Unable to analyze - data or processing error"],
            "key_weaknesses": ["Unable to analyze - data or processing error"],
            "insights": ["Fundamental analysis could not be completed"],
            "recommendations": ["Insufficient data for recommendation"],
            "key_metrics": {
                "pe_ratio": 0.0,
                "roe": 0.0,
                "debt_to_equity": 0.0
            }
        }


class SentimentAnalyst(AgentBase):
    """
    Sentiment Analyst agent that analyzes social media sentiment data
    to gauge market sentiment toward a stock.
    """

    def __init__(self, config: Config):
        """
        Initialize the SentimentAnalyst agent.

        Args:
            config: Configuration object containing LLM and other settings
        """
        super().__init__(
            name="Sentiment Analyst",
            role="sentiment_analyst",
            config=config
        )
        self.comm_protocol = CommunicationProtocol()

    def analyze(self, symbol: str, sentiment_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze sentiment data and provide sentiment assessment.

        Args:
            symbol: Stock symbol (e.g., "AAPL")
            sentiment_data: Dictionary containing sentiment scores and metadata

        Returns:
            Dictionary representing the sentiment analysis
        """
        # Prepare context from sentiment data
        context = self._prepare_sentiment_context(symbol, sentiment_data)

        # Construct prompt for sentiment analysis
        prompt = f"""
You are a Sentiment Analyst in a financial trading firm. Your task is to analyze the provided 
social media sentiment data for {symbol} and provide a comprehensive sentiment assessment.

Sentiment Data:
{context}

Based on this data, provide a sentiment analysis covering:
1. Overall sentiment score interpretation
2. Confidence in the sentiment reading
3. Volume and balance of positive vs negative mentions
4. Key themes in social media discussions
5. Potential impact on stock price
6. Overall sentiment outlook

Your response MUST be a valid JSON object with the following structure:
{{
  "symbol": "{symbol}",
  "analysis_type": "sentiment",
  "sentiment_score": float,
  "confidence": float,
  "positive_mentions": int,
  "negative_mentions": int,
  "total_mentions": int,
  "sentiment_assessment": "VERY_BULLISH" or "BULLISH" or "NEUTRAL" or "BEARISH" or "VERY_BEARISH",
  "key_themes": [string],
  "insights": [string],
  "recommendations": [string],
  "key_metrics": {{
    "sentiment_score": float,
    "confidence": float
  }}
}}
"""

        try:
            model = self.config.llm_config.get("models", {}).get("sentiment_analysis", "gpt-4o-mini")
            response = self._call_llm(prompt, model)
            analysis = self._parse_json_response(response)
            return self._validate_analysis(analysis, symbol, "sentiment")
        except Exception as e:
            print(f"Error in SentimentAnalyst.analyze for {symbol}: {str(e)}")
            return self._get_default_analysis(symbol, "sentiment")

    def _prepare_sentiment_context(self, symbol: str, sentiment_data: Dict[str, Any]) -> str:
        """Prepare sentiment data context for the LLM prompt."""
        return json.dumps(sentiment_data, indent=2)

    def _validate_analysis(self, analysis: Dict[str, Any], symbol: str, analysis_type: str) -> Dict[str, Any]:
        """Validate and ensure the analysis dictionary has the required structure."""
        validated = {
            "symbol": symbol,
            "analysis_type": analysis_type,
            "sentiment_score": max(-1.0, min(1.0, float(analysis.get("sentiment_score", 0.0)))),
            "confidence": max(0.0, min(1.0, float(analysis.get("confidence", 0.0)))),
            "positive_mentions": max(0, int(analysis.get("positive_mentions", 0))),
            "negative_mentions": max(0, int(analysis.get("negative_mentions", 0))),
            "total_mentions": max(0, int(analysis.get("total_mentions", 0))),
            "sentiment_assessment": analysis.get("sentiment_assessment", "NEUTRAL"),
            "key_themes": analysis.get("key_themes", ["No themes identified"]),
            "insights": analysis.get("insights", ["No insights available"]),
            "recommendations": analysis.get("recommendations", ["No recommendation"]),
            "key_metrics": analysis.get("key_metrics", {
                "sentiment_score": 0.0,
                "confidence": 0.0
            })
        }

        # Ensure lists are actually lists
        for key in ["key_themes", "insights", "recommendations"]:
            if not isinstance(validated[key], list):
                validated[key] = [str(validated[key])] if validated[key] else []

        return validated

    def _get_default_analysis(self, symbol: str, analysis_type: str) -> Dict[str, Any]:
        """Return a default analysis structure in case of errors."""
        return {
            "symbol": symbol,
            "analysis_type": analysis_type,
            "sentiment_score": 0.0,
            "confidence": 0.0,
            "positive_mentions": 0,
            "negative_mentions": 0,
            "total_mentions": 0,
            "sentiment_assessment": "NEUTRAL",
            "key_themes": ["Unable to analyze - data or processing error"],
            "insights": ["Sentiment analysis could not be completed"],
            "recommendations": ["Insufficient data for recommendation"],
            "key_metrics": {
                "sentiment_score": 0.0,
                "confidence": 0.0
            }
        }


class NewsAnalyst(AgentBase):
    """
    News Analyst agent that analyzes financial news articles
    to assess their potential impact on stock prices.
    """

    def __init__(self, config: Config):
        """
        Initialize the NewsAnalyst agent.

        Args:
            config: Configuration object containing LLM and other settings
        """
        super().__init__(
            name="News Analyst",
            role="news_analyst",
            config=config
        )
        self.comm_protocol = CommunicationProtocol()

    def analyze(self, symbol: str, news_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze news data and provide news impact assessment.

        Args:
            symbol: Stock symbol (e.g., "AAPL")
            news_data: List of news articles with metadata

        Returns:
            Dictionary representing the news analysis
        """
        # Prepare context from news data
        context = self._prepare_news_context(symbol, news_data)

        # Construct prompt for news analysis
        prompt = f"""
You are a News Analyst in a financial trading firm. Your task is to analyze the provided 
news articles for {symbol} and assess their potential impact on the stock price.

News Articles:
{context}

Based on this data, provide a news analysis covering:
1. Overall news sentiment and impact
2. Key positive and negative news items
3. Relevance and credibility of sources
4. Potential catalysts or risks from news
5. Time sensitivity of news (breaking vs. old)
6. Overall news outlook

Your response MUST be a valid JSON object with the following structure:
{{
  "symbol": "{symbol}",
  "analysis_type": "news",
  "news_impact_score": float,
  "relevance": float,
  "positive_news_count": int,
  "negative_news_count": int,
  "neutral_news_count": int,
  "total_articles": int,
  "news_assessment": "VERY_POSITIVE" or "POSITIVE" or "NEUTRAL" or "NEGATIVE" or "VERY_NEGATIVE",
  "key_catalysts": [string],
  "key_risks": [string],
  "insights": [string],
  "recommendations": [string],
  "key_metrics": {{
    "news_impact_score": float,
    "relevance": float
  }}
}}
"""

        try:
            model = self.config.llm_config.get("models", {}).get("quick_thinking", "gpt-4o-mini")
            response = self._call_llm(prompt, model)
            analysis = self._parse_json_response(response)
            return self._validate_analysis(analysis, symbol, "news")
        except Exception as e:
            print(f"Error in NewsAnalyst.analyze for {symbol}: {str(e)}")
            return self._get_default_analysis(symbol, "news")

    def _prepare_news_context(self, symbol: str, news_data: List[Dict[str, Any]]) -> str:
        """Prepare news data context for the LLM prompt."""
        if not news_data:
            return "No news articles available for this symbol and date."

        context_parts = [f"Total articles: {len(news_data)}"]
        for i, article in enumerate(news_data[:10]):  # Limit to first 10 articles
            context_parts.append(f"""
Article {i+1}:
- Title: {article.get('title', 'N/A')}
- Publisher: {article.get('publisher', 'N/A')}
- Summary: {article.get('summary', 'N/A')}
- Source: {article.get('source', 'N/A')}
- Publish Time: {article.get('publish_time', 'N/A')}
""")
        return "\n".join(context_parts)

    def _validate_analysis(self, analysis: Dict[str, Any], symbol: str, analysis_type: str) -> Dict[str, Any]:
        """Validate and ensure the analysis dictionary has the required structure."""
        validated = {
            "symbol": symbol,
            "analysis_type": analysis_type,
            "news_impact_score": max(-1.0, min(1.0, float(analysis.get("news_impact_score", 0.0)))),
            "relevance": max(0.0, min(1.0, float(analysis.get("relevance", 0.0)))),
            "positive_news_count": max(0, int(analysis.get("positive_news_count", 0))),
            "negative_news_count": max(0, int(analysis.get("negative_news_count", 0))),
            "neutral_news_count": max(0, int(analysis.get("neutral_news_count", 0))),
            "total_articles": max(0, int(analysis.get("total_articles", 0))),
            "news_assessment": analysis.get("news_assessment", "NEUTRAL"),
            "key_catalysts": analysis.get("key_catalysts", ["No catalysts identified"]),
            "key_risks": analysis.get("key_risks", ["No risks identified"]),
            "insights": analysis.get("insights", ["No insights available"]),
            "recommendations": analysis.get("recommendations", ["No recommendation"]),
            "key_metrics": analysis.get("key_metrics", {
                "news_impact_score": 0.0,
                "relevance": 0.0
            })
        }

        # Ensure lists are actually lists
        for key in ["key_catalysts", "key_risks", "insights", "recommendations"]:
            if not isinstance(validated[key], list):
                validated[key] = [str(validated[key])] if validated[key] else []

        return validated

    def _get_default_analysis(self, symbol: str, analysis_type: str) -> Dict[str, Any]:
        """Return a default analysis structure in case of errors."""
        return {
            "symbol": symbol,
            "analysis_type": analysis_type,
            "news_impact_score": 0.0,
            "relevance": 0.0,
            "positive_news_count": 0,
            "negative_news_count": 0,
            "neutral_news_count": 0,
            "total_articles": 0,
            "news_assessment": "NEUTRAL",
            "key_catalysts": ["Unable to analyze - data or processing error"],
            "key_risks": ["Unable to analyze - data or processing error"],
            "insights": ["News analysis could not be completed"],
            "recommendations": ["Insufficient data for recommendation"],
            "key_metrics": {
                "news_impact_score": 0.0,
                "relevance": 0.0
            }
        }


class TechnicalAnalyst(AgentBase):
    """
    Technical Analyst agent that analyzes price data and technical indicators
    to identify trends, patterns, and trading signals.
    """

    def __init__(self, config: Config):
        """
        Initialize the TechnicalAnalyst agent.

        Args:
            config: Configuration object containing LLM and other settings
        """
        super().__init__(
            name="Technical Analyst",
            role="technical_analyst",
            config=config
        )
        self.comm_protocol = CommunicationProtocol()

    def analyze(self, symbol: str, price_data: Dict[str, Any], indicators: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze technical indicators and price data to provide technical assessment.

        Args:
            symbol: Stock symbol (e.g., "AAPL")
            price_data: Dictionary containing OHLCV price data
            indicators: Dictionary containing calculated technical indicators

        Returns:
            Dictionary representing the technical analysis
        """
        # Prepare context from technical data
        context = self._prepare_technical_context(symbol, price_data, indicators)

        # Construct prompt for technical analysis
        prompt = f"""
You are a Technical Analyst in a financial trading firm. Your task is to analyze the provided 
technical indicators and price data for {symbol} and provide a comprehensive technical assessment.

Technical Data:
{context}

Based on this data, provide a technical analysis covering:
1. Trend analysis (moving averages, MACD)
2. Momentum indicators (RSI, stochastic)
3. Volume analysis
4. Support and resistance levels
5. Chart patterns (if identifiable)
6. Key technical signals (buy/sell/hold)
7. Overall technical outlook

Your response MUST be a valid JSON object with the following structure:
{{
  "symbol": "{symbol}",
  "analysis_type": "technical",
  "trend": {{
    "direction": "BULLISH" or "BEARISH" or "SIDEWAYS",
    "strength": "STRONG" or "MODERATE" or "WEAK",
    "sma_20": float,
    "sma_50": float,
    "ema_12": float,
    "ema_26": float
  }},
  "momentum": {{
    "rsi": float,
    "rsi_signal": "OVERSOLD" or "NEUTRAL" or "OVERBOUGHT",
    "macd": float,
    "macd_signal": float,
    "macd_diff": float,
    "macd_signal_type": "BULLISH" or "BEARISH" or "NEUTRAL"
  }},
  "volume": {{
    "volume_trend": "INCREASING" or "DECREASING" or "STABLE",
    "volume_vs_avg": float
  }},
  "support_resistance": {{
    "support_level": float,
    "resistance_level": float
  }},
  "technical_signal": "STRONG_BUY" or "BUY" or "HOLD" or "SELL" or "STRONG_SELL",
  "insights": [string],
  "recommendations": [string],
  "key_metrics": {{
    "rsi": float,
    "macd": float,
    "signal": float
  }}
}}
"""

        try:
            model = self.config.llm_config.get("models", {}).get("quick_thinking", "gpt-4o-mini")
            response = self._call_llm(prompt, model)
            analysis = self._parse_json_response(response)
            return self._validate_analysis(analysis, symbol, "technical")
        except Exception as e:
            print(f"Error in TechnicalAnalyst.analyze for {symbol}: {str(e)}")
            return self._get_default_analysis(symbol, "technical")

    def _prepare_technical_context(self, symbol: str, price_data: Dict[str, Any], indicators: Dict[str, Any]) -> str:
        """Prepare technical data context for the LLM prompt."""
        
        def convert_numpy(obj):
            """Recursively convert numpy types to native Python types."""
            if isinstance(obj, dict):
                return {k: convert_numpy(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy(item) for item in obj]
            elif hasattr(obj, 'item'):  # numpy scalar
                return obj.item()
            return obj
        
        indicators_converted = convert_numpy(indicators)
        
        context_parts = [
            f"SYMBOL: {symbol}",
            f"TECHNICAL INDICATORS: {json.dumps(indicators_converted, indent=2)}",
        ]

        # Add recent price data summary
        if isinstance(price_data, dict) and symbol in price_data:
            df = price_data[symbol]
        else:
            df = price_data

        if hasattr(df, 'tail'):
            recent = df.tail(5)
            context_parts.append(f"RECENT PRICE ACTION (last 5 days):")
            context_parts.append(recent[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']].to_string())

        return "\n\n".join(context_parts)

    def _validate_analysis(self, analysis: Dict[str, Any], symbol: str, analysis_type: str) -> Dict[str, Any]:
        """Validate and ensure the analysis dictionary has the required structure."""
        validated = {
            "symbol": symbol,
            "analysis_type": analysis_type,
            "trend": analysis.get("trend", {
                "direction": "SIDEWAYS",
                "strength": "WEAK",
                "sma_20": 0.0,
                "sma_50": 0.0,
                "ema_12": 0.0,
                "ema_26": 0.0
            }),
            "momentum": analysis.get("momentum", {
                "rsi": 50.0,
                "rsi_signal": "NEUTRAL",
                "macd": 0.0,
                "macd_signal": 0.0,
                "macd_diff": 0.0,
                "macd_signal_type": "NEUTRAL"
            }),
            "volume": analysis.get("volume", {
                "volume_trend": "STABLE",
                "volume_vs_avg": 1.0
            }),
            "support_resistance": analysis.get("support_resistance", {
                "support_level": 0.0,
                "resistance_level": 0.0
            }),
            "technical_signal": analysis.get("technical_signal", "HOLD"),
            "insights": analysis.get("insights", ["No insights available"]),
            "recommendations": analysis.get("recommendations", ["No recommendation"]),
            "key_metrics": analysis.get("key_metrics", {
                "rsi": 0.0,
                "macd": 0.0,
                "signal": 0.0
            })
        }

        # Ensure lists are actually lists
        for key in ["insights", "recommendations"]:
            if not isinstance(validated[key], list):
                validated[key] = [str(validated[key])] if validated[key] else []

        return validated

    def _get_default_analysis(self, symbol: str, analysis_type: str) -> Dict[str, Any]:
        """Return a default analysis structure in case of errors."""
        return {
            "symbol": symbol,
            "analysis_type": analysis_type,
            "trend": {
                "direction": "SIDEWAYS",
                "strength": "WEAK",
                "sma_20": 0.0,
                "sma_50": 0.0,
                "ema_12": 0.0,
                "ema_26": 0.0
            },
            "momentum": {
                "rsi": 50.0,
                "rsi_signal": "NEUTRAL",
                "macd": 0.0,
                "macd_signal": 0.0,
                "macd_diff": 0.0,
                "macd_signal_type": "NEUTRAL"
            },
            "volume": {
                "volume_trend": "STABLE",
                "volume_vs_avg": 1.0
            },
            "support_resistance": {
                "support_level": 0.0,
                "resistance_level": 0.0
            },
            "technical_signal": "HOLD",
            "insights": ["Technical analysis could not be completed"],
            "recommendations": ["Insufficient data for recommendation"],
            "key_metrics": {
                "rsi": 0.0,
                "macd": 0.0,
                "signal": 0.0
            }
        }