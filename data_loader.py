# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
import yfinance as yf
import pandas as pd
import numpy as np
import requests
import ta
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import time
from config import Config


class DataLoader:
    """
    DataLoader class handles all data acquisition and preprocessing tasks.
    It loads historical prices using yfinance, fetches news data from APIs,
    retrieves social sentiment scores, loads financial statements, and
    calculates technical indicators using the ta library.
    """

    def __init__(self, config: Config):
        """
        Initialize the DataLoader with configuration.
        
        Args:
            config: Configuration object containing API keys and data parameters
        """
        self.config = config
        self.data_config = config.data_config
        self._price_cache = {}  # Cache for historical price data
        self._news_cache = {}   # Cache for news data
        self._sentiment_cache = {}  # Cache for sentiment data
        self._financial_cache = {}  # Cache for financial statements
        
        # Initialize session for API requests
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'TradingAgents/1.0 (Financial Trading Framework)'
        })

    def load_historical_prices(self, symbols: List[str], 
                             start_date: str, 
                             end_date: str) -> Dict[str, pd.DataFrame]:
        """
        Load historical price data for multiple symbols.
        
        Args:
            symbols: List of stock symbols (e.g., ["AAPL", "GOOGL"])
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            Dictionary mapping symbol to DataFrame with OHLCV data
        """
        # Create cache key
        cache_key = f"{'-'.join(sorted(symbols))}_{start_date}_{end_date}"
        
        # Return cached data if available
        if cache_key in self._price_cache:
            return self._price_cache[cache_key]
        
        price_data = {}
        
        for symbol in symbols:
            try:
                # Download data using yfinance
                ticker = yf.Ticker(symbol)
                df = ticker.history(start=start_date, end=end_date)
                
                # Ensure we have the required columns
                if df.empty:
                    raise ValueError(f"No data found for symbol {symbol}")
                
                # Reset index to have Date as a column
                df = df.reset_index()
                
                # Ensure we have the standard OHLCV columns
                required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
                if not all(col in df.columns for col in required_columns):
                    # Try to get data with different column naming
                    df = ticker.history(start=start_date, end=end_date, auto_adjust=False, back_adjust=False)
                    df = df.reset_index()
                
                # Add Adjusted Close if not present (yfinance usually provides it)
                if 'Adj Close' not in df.columns and 'Close' in df.columns:
                    df['Adj Close'] = df['Close']
                
                price_data[symbol] = df
                
                # Add a small delay to avoid hitting rate limits
                time.sleep(0.1)
                
            except Exception as e:
                print(f"Error loading historical prices for {symbol}: {str(e)}")
                # Create an empty DataFrame with expected columns as fallback
                date_range = pd.date_range(start=start_date, end=end_date, freq='D')
                price_data[symbol] = pd.DataFrame({
                    'Date': date_range,
                    'Open': 0.0,
                    'High': 0.0,
                    'Low': 0.0,
                    'Close': 0.0,
                    'Volume': 0.0,
                    'Adj Close': 0.0
                })
        
        # Cache the results
        self._price_cache[cache_key] = price_data
        return price_data

    def load_news_data(self, symbol: str, date: str) -> List[Dict[str, Any]]:
        """
        Load news data for a specific symbol and date.
        
        Args:
            symbol: Stock symbol (e.g., "AAPL")
            date: Date in YYYY-MM-DD format
            
        Returns:
            List of news articles with metadata
        """
        # Create cache key
        cache_key = f"{symbol}_{date}_news"
        
        # Return cached data if available
        if cache_key in self._news_cache:
            return self._news_cache[cache_key]
        
        news_articles = []
        
        # Try to get news from multiple sources
        news_sources = self.data_config.get("news_sources", [
            "Bloomberg", "Yahoo", "EODHD", "FinnHub", "Reddit"
        ])
        
        # For now, we'll implement a placeholder that tries to get data from free sources
        # In a production system, you would integrate with actual news APIs
        
        try:
            # Try to get news from Yahoo Finance (free)
            ticker = yf.Ticker(symbol)
            news = ticker.news
            
            # Filter news for the specific date
            target_date = datetime.strptime(date, "%Y-%m-%d").date()
            
            for article in news:
                # Convert timestamp to date
                article_datetime = datetime.fromtimestamp(article.get('providerPublishTime', 0))
                article_date = article_datetime.date()
                
                if article_date == target_date:
                    news_articles.append({
                        "title": article.get('title', ''),
                        "publisher": article.get('publisher', ''),
                        "link": article.get('link', ''),
                        "publish_time": article_datetime.isoformat(),
                        "summary": article.get('summary', ''),
                        "source": "Yahoo Finance"
                    })
        except Exception as e:
            print(f"Error loading news data for {symbol} on {date}: {str(e)}")
            # Return empty list as fallback
        
        # If we still don't have news, try to get some general market news
        if not news_articles:
            try:
                # Get general market news as fallback
                market_ticker = yf.Ticker("^GSPC")  # S&P 500
                market_news = market_ticker.news
                
                target_date = datetime.strptime(date, "%Y-%m-%d").date()
                
                for article in market_news[:5]:  # Limit to 5 articles
                    article_datetime = datetime.fromtimestamp(article.get('providerPublishTime', 0))
                    article_date = article_datetime.date()
                    
                    if article_date == target_date:
                        news_articles.append({
                            "title": article.get('title', ''),
                            "publisher": article.get('publisher', ''),
                            "link": article.get('link', ''),
                            "publish_time": article_datetime.isoformat(),
                            "summary": article.get('summary', ''),
                            "source": "Yahoo Finance (Market)",
                            "related_symbol": symbol
                        })
            except Exception as e:
                print(f"Error loading market news for {symbol} on {date}: {str(e)}")
        
        # Cache the results
        self._news_cache[cache_key] = news_articles
        return news_articles

    def load_social_sentiment(self, symbol: str, date: str) -> Dict[str, Any]:
        """
        Load social media sentiment data for a specific symbol and date.
        
        Args:
            symbol: Stock symbol (e.g., "AAPL")
            date: Date in YYYY-MM-DD format
            
        Returns:
            Dictionary containing sentiment scores and metadata
        """
        # Create cache key
        cache_key = f"{symbol}_{date}_sentiment"
        
        # Return cached data if available
        if cache_key in self._sentiment_cache:
            return self._sentiment_cache[cache_key]
        
        # Default sentiment data structure
        sentiment_data = {
            "symbol": symbol,
            "date": date,
            "sentiment_score": 0.0,  # Neutral sentiment
            "confidence": 0.0,
            "positive_mentions": 0,
            "negative_mentions": 0,
            "total_mentions": 0,
            "sources": []
        }
        
        try:
            # Try to get sentiment from StockTwits API (free tier)
            url = f"https://api.stocktwits.com/api/2/streams/symbol/{symbol}.json"
            params = {
                'limit': 30  # Get recent messages
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                messages = data.get('messages', [])
                
                target_date = datetime.strptime(date, "%Y-%m-%d").date()
                
                sentiment_scores = []
                positive_count = 0
                negative_count = 0
                
                for message in messages:
                    # Convert timestamp to date
                    message_time = datetime.strptime(
                        message.get('created_at', ''), 
                        '%Y-%m-%dT%H:%M:%SZ'
                    )
                    message_date = message_time.date()
                    
                    if message_date == target_date:
                        # Extract sentiment if available
                        sentiment_info = message.get('entities', {}).get('sentiment', {})
                        if sentiment_info:
                            sentiment = sentiment_info.get('basic')
                            if sentiment == 'Bullish':
                                sentiment_scores.append(1.0)
                                positive_count += 1
                            elif sentiment == 'Bearish':
                                sentiment_scores.append(-1.0)
                                negative_count += 1
                            else:  # Neutral
                                sentiment_scores.append(0.0)
                        else:
                            # No sentiment info available
                            sentiment_scores.append(0.0)
                
                total_mentions = len(sentiment_scores)
                
                if total_mentions > 0:
                    avg_sentiment = sum(sentiment_scores) / total_mentions
                    confidence = min(1.0, total_mentions / 30.0)  # Higher confidence with more mentions
                    
                    sentiment_data.update({
                        "sentiment_score": avg_sentiment,
                        "confidence": confidence,
                        "positive_mentions": positive_count,
                        "negative_mentions": negative_count,
                        "total_mentions": total_mentions,
                        "sources": ["StockTwits"]
                    })
        except Exception as e:
            print(f"Error loading social sentiment for {symbol} on {date}: {str(e)}")
            # Return default neutral sentiment as fallback
        
        # Cache the results
        self._sentiment_cache[cache_key] = sentiment_data
        return sentiment_data

    def load_financial_statements(self, symbol: str) -> Dict[str, Any]:
        """
        Load financial statements and key metrics for a symbol.
        
        Args:
            symbol: Stock symbol (e.g., "AAPL")
            
        Returns:
            Dictionary containing financial statements and key metrics
        """
        # Create cache key
        cache_key = f"{symbol}_financials"
        
        # Return cached data if available
        if cache_key in self._financial_cache:
            return self._financial_cache[cache_key]
        
        financial_data = {
            "symbol": symbol,
            "income_statement": {},
            "balance_sheet": {},
            "cash_flow": {},
            "key_metrics": {}
        }
        
        try:
            # Get ticker object
            ticker = yf.Ticker(symbol)
            
            # Get financial statements
            financial_data["income_statement"] = ticker.income_stmt.to_dict() if not ticker.income_stmt.empty else {}
            financial_data["balance_sheet"] = ticker.balance_sheet.to_dict() if not ticker.balance_sheet.empty else {}
            financial_data["cash_flow"] = ticker.cashflow.to_dict() if not ticker.cashflow.empty else {}
            
            # Get key metrics
            info = ticker.info
            
            # Extract key financial metrics
            financial_data["key_metrics"] = {
                "market_cap": info.get('marketCap', 0),
                "pe_ratio": info.get('trailingPE', 0),
                "forward_pe": info.get('forwardPE', 0),
                "peg_ratio": info.get('pegRatio', 0),
                "price_to_book": info.get('priceToBook', 0),
                "debt_to_equity": info.get('debtToEquity', 0),
                "roe": info.get('returnOnEquity', 0),
                "roa": info.get('returnOnAssets', 0),
                "profit_margin": info.get('profitMargins', 0),
                "operating_margin": info.get('operatingMargins', 0),
                "revenue_growth": info.get('revenueGrowth', 0),
                "earnings_growth": info.get('earningsGrowth', 0),
                "current_ratio": info.get('currentRatio', 0),
                "quick_ratio": info.get('quickRatio', 0),
                "total_cash": info.get('totalCash', 0),
                "total_debt": info.get('totalDebt', 0)
            }
            
        except Exception as e:
            print(f"Error loading financial statements for {symbol}: {str(e)}")
            # Return empty structure as fallback
        
        # Cache the results
        self._financial_cache[cache_key] = financial_data
        return financial_data

    def calculate_technical_indicators(self, symbol: str, 
                                    price_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate technical indicators for a symbol based on price data.
        
        Args:
            symbol: Stock symbol (e.g., "AAPL")
            price_data: DataFrame with OHLCV price data
            
        Returns:
            Dictionary containing calculated technical indicators
        """
        # If price_data is a dictionary (from load_historical_prices), extract the DataFrame
        if isinstance(price_data, dict) and symbol in price_data:
            df = price_data[symbol].copy()
        else:
            # Assume price_data is already the DataFrame for this symbol
            df = price_data.copy()
        
        # Ensure we have the required columns
        required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        if not all(col in df.columns for col in required_columns):
            # Try to find equivalent columns with different case
            col_mapping = {}
            for req_col in required_columns:
                for df_col in df.columns:
                    if df_col.lower() == req_col.lower():
                        col_mapping[df_col] = req_col
                        break
            
            if col_mapping:
                df = df.rename(columns=col_mapping)
            else:
                # If we still don't have required columns, return empty dict
                print(f"Missing required columns for {symbol}. Available: {df.columns.tolist()}")
                return {}
        
        # Make sure we have enough data points
        if len(df) < 20:  # Need at least 20 points for most indicators
            print(f"Insufficient data for {symbol}: {len(df)} rows")
            return {}
        
        # Calculate technical indicators
        indicators = {}
        
        try:
            # Trend Indicators
            # MACD
            macd_indicator = ta.trend.MACD(close=df['Close'])
            indicators['macd'] = macd_indicator.macd().iloc[-1] if not macd_indicator.macd().empty else 0
            indicators['macd_signal'] = macd_indicator.macd_signal().iloc[-1] if not macd_indicator.macd_signal().empty else 0
            indicators['macd_diff'] = macd_indicator.macd_diff().iloc[-1] if not macd_indicator.macd_diff().empty else 0
            
            # Moving Averages
            indicators['sma_20'] = ta.trend.SMAIndicator(close=df['Close'], window=20).sma_indicator().iloc[-1] if len(df) >= 20 else df['Close'].iloc[-1]
            indicators['sma_50'] = ta.trend.SMAIndicator(close=df['Close'], window=50).sma_indicator().iloc[-1] if len(df) >= 50 else df['Close'].iloc[-1]
            indicators['ema_12'] = ta.trend.EMAIndicator(close=df['Close'], window=12).ema_indicator().iloc[-1] if len(df) >= 12 else df['Close'].iloc[-1]
            indicators['ema_26'] = ta.trend.EMAIndicator(close=df['Close'], window=26).ema_indicator().iloc[-1] if len(df) >= 26 else df['Close'].iloc[-1]
            
            # Momentum Indicators
            # RSI
            rsi_indicator = ta.momentum.RSIIndicator(close=df['Close'], window=14)
            indicators['rsi'] = rsi_indicator.rsi().iloc[-1] if not rsi_indicator.rsi().empty else 50
            
            # Stochastic Oscillator
            stoch_indicator = ta.momentum.StochasticOscillator(high=df['High'], low=df['Low'], close=df['Close'], window=14, smooth_window=3)
            indicators['stoch_k'] = stoch_indicator.stoch().iloc[-1] if not stoch_indicator.stoch().empty else 50
            indicators['stoch_d'] = stoch_indicator.stoch_signal().iloc[-1] if not stoch_indicator.stoch_signal().empty else 50
            
            # Volume Indicators
            # On Balance Volume
            obv_indicator = ta.volume.OnBalanceVolumeIndicator(close=df['Close'], volume=df['Volume'])
            indicators['obv'] = obv_indicator.on_balance_volume().iloc[-1] if not obv_indicator.on_balance_volume().empty else 0
            
            # Volatility Indicators
            # Bollinger Bands
            bb_indicator = ta.volatility.BollingerBands(close=df['Close'], window=20, window_dev=2)
            indicators['bb_upper'] = bb_indicator.bollinger_hband().iloc[-1] if not bb_indicator.bollinger_hband().empty else 0
            indicators['bb_middle'] = bb_indicator.bollinger_mavg().iloc[-1] if not bb_indicator.bollinger_mavg().empty else 0
            indicators['bb_lower'] = bb_indicator.bollinger_lband().iloc[-1] if not bb_indicator.bollinger_lband().empty else 0
            indicators['bb_width'] = (indicators['bb_upper'] - indicators['bb_lower']) / indicators['bb_middle'] if indicators['bb_middle'] != 0 else 0
            
            # Average True Range
            atr_indicator = ta.volatility.AverageTrueRange(high=df['High'], low=df['Low'], close=df['Close'], window=14)
            indicators['atr'] = atr_indicator.average_true_range().iloc[-1] if not atr_indicator.average_true_range().empty else 0
            
        except Exception as e:
            print(f"Error calculating technical indicators for {symbol}: {str(e)}")
            # Return default values as fallback
            indicators = {
                'macd': 0, 'macd_signal': 0, 'macd_diff': 0,
                'sma_20': 0, 'sma_50': 0, 'ema_12': 0, 'ema_26': 0,
                'rsi': 50, 'stoch_k': 50, 'stoch_d': 50,
                'obv': 0, 'bb_upper': 0, 'bb_middle': 0, 'bb_lower': 0, 'bb_width': 0, 'atr': 0
            }
        
        return indicators