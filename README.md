> 📊 **free trading signals — daily picks** · [daily picks](https://194-242-56-10.sslip.io/m/gh)

# TradingAgents

> **Multi-Agent LLM Framework for Algorithmic Trading** — Teams of autonomous agents that research, debate, and execute trades, backed by institutional-grade risk management.

---

## Badges

![Python](https://img.shields.io/badge/python-3.11%2B-0D1117?style=flat-square&logo=python&logoColor=FBE072)
![License](https://img.shields.io/badge/license-MIT-0D1117?style=flat-square&logo=opensourceinitiative&logoColor=3DA639)
![OpenAI Compatible](https://img.shields.io/badge/OpenAI_Compatible-Yes-0D1117?style=flat-square&logo=openai&logoColor=412991)
![Providers](https://img.shields.io/badge/Providers-10-0D1117?style=flat-square&logo=cloudflare&logoColor=F58025)
![Agents](https://img.shields.io/badge/Agents-8-0D1117?style=flat-square&logo=vercel&logoColor=000000)
![Tests](https://img.shields.io/badge/Tests-Passing-0D1117?style=flat-square&logo=pytest&logoColor=2E9F61)

---

## Architecture

```mermaid
graph TD
    subgraph DATA["Data Layer"]
        DL[DataLoader<br/>yfinance · News · Technicals]
    end

    subgraph ANALYST["Analyst Team"]
        FA[FundamentalAnalyst]
        SA[SentimentAnalyst]
        NA[NewsAnalyst]
        TA[TechnicalAnalyst]
    end

    subgraph RESEARCH["Researcher Team"]
        BR[BullishResearcher]
        BER[BearishResearcher]
    end

    subgraph TRADING["Trading Layer"]
        TR[TraderAgent]
        RM[RiskManager]
        FM[FundManager]
    end

    subgraph EVAL["Evaluation"]
        BT[Backtester]
        EM[EvaluationMetrics]
        BS[BaselineStrategies]
    end

    DL --> ANALYST
    ANALYST --> RESEARCH
    RESEARCH --> TR
    TR --> RM
    RM --> FM
    FM --> BT
    BT --> EM
    BT --> BS
    EM --> OUT[Results Dashboard]
    BS --> OUT

    classDef data fill:#0D1117,stroke:#30363D,stroke-width:1px,color:#E6EDF3
    classDef analyst fill:#161B22,stroke:#388BF8,stroke-width:1px,color:#E6EDF3
    classDef research fill:#161B22,stroke:#F78166,stroke-width:1px,color:#E6EDF3
    classDef trading fill:#161B22,stroke:#A371F7,stroke-width:1px,color:#E6EDF3
    classDef eval fill:#161B22,stroke:#3FB950,stroke-width:1px,color:#E6EDF3

    class DL data
    class FA,SA,NA,TA analyst
    class BR,BER research
    class TR,RM,FM trading
    class BT,EM,BS eval
```

---

## Quick Start

```bash
# 1. Clone & install dependencies
git clone https://github.com/your-org/TradingAgents.git
cd TradingAgents
pip install -r requirements.txt

# 2. Configure (auto-detects available provider)
cp config.example.yaml config.yaml
# Edit config.yaml → set provider: "auto"

# 3. Set ONE API key (or run Ollama locally)
export GROQ_API_KEY="gsk_..."  # or any provider below

# 4. Run backtest
python main.py
```

> **From clone to first backtest:** roughly 2 minutes.

---

## LLM Providers at a Glance

| Provider | Type | Free Tier | Env Variable | Default Model (Llama 3.1 8B) |
|:---|:---:|:---:|:---|:---|
| **auto** | Auto-detect | ✓ | — | Tries providers in priority order |
| **groq** | Cloud | ✓ Generous | `GROQ_API_KEY` | `llama-3.1-8b-instant` |
| **together** | Cloud | ✓ | `TOGETHER_API_KEY` | `meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo` |
| **deepinfra** | Cloud | ✓ | `DEEPINFRA_API_KEY` | `meta-llama/Meta-Llama-3.1-8B-Instruct` |
| **fireworks** | Cloud | ✓ | `FIREWORKS_API_KEY` | `accounts/fireworks/models/llama-v3p1-8b-instruct` |
| **cerebras** | Cloud | ✓ | `CEREBRAS_API_KEY` | `llama3.1-8b` |
| **huggingface** | Cloud | ✓ Rate-limited | `HF_API_KEY` | `meta-llama/Meta-Llama-3.1-8B-Instruct` |
| **ollama** | Local | ✓ Free | — | `llama3.1:8b` |
| **lmstudio** | Local | ✓ Free | — | Your loaded model |
| **openrouter** | Cloud | ✓ | `OPENROUTER_API_KEY` | `meta-llama/llama-3.1-8b-instruct:free` |
| **openai** | Cloud | Paid | `OPENAI_API_KEY` | `gpt-4o-mini` / `gpt-4o` |

> **Auto mode priority:** `groq` → `together` → `deepinfra` → `fireworks` → `cerebras` → `huggingface` → `openrouter` → `openai` → `ollama` → `lmstudio`

---

## Agent System

### Analyst Team
| Agent | Role | Data Sources |
|:---|:---|:---|
| `FundamentalAnalyst` | Earnings, financials, valuation | SEC filings, Yahoo Finance |
| `SentimentAnalyst` | Market sentiment, social signals | Reddit, Twitter, News |
| `NewsAnalyst` | Breaking news, catalysts | Bloomberg, EODHD, FinnHub |
| `TechnicalAnalyst` | 60+ indicators, patterns | Price/volume technical data |

### Researcher Team
| Agent | Stance | Function |
|:---|:---|:---|
| `BullishResearcher` | Long-biased | Constructs bull thesis, identifies upside catalysts |
| `BearishResearcher` | Short-biased | Constructs bear thesis, identifies downside risks |

> **Debate rounds:** 3 (configurable) — researchers iteratively critique each other's positions

### Trading Layer
| Agent | Responsibility |
|:---|:---|
| `TraderAgent` | Synthesizes research → position sizing, entry/exit |
| `RiskManager` | Portfolio-level risk: position limits, sector caps, stop-loss |
| `FundManager` | Capital allocation, rebalancing, execution logic |

---

## Configuration

### Core Sections

```yaml
llm:
  provider: "auto"                    # or: groq, together, ollama, etc.
  models:
    quick_thinking: "llama-3.1-8b-instant"
    deep_thinking: "llama-3.1-8b-instant"
    sentiment_analysis: "llama-3.1-8b-instant"
  api_timeout: 60
  max_retries: 3

data:
  symbols: ["AAPL", "NVDA", "MSFT", "META", "GOOGL"]
  start_date: "2024-01-01"
  end_date: "2024-03-29"
  news_sources: ["Bloomberg", "Yahoo", "EODHD", "FinnHub", "Reddit"]
  technical_indicators_count: 60

trading:
  initial_capital: 300000
  commission_rate: 0.001
  slippage_factor: 0.0005
  risk_free_rate: 0.02

risk_management:
  max_position_size: 0.10
  max_sector_exposure: 0.40
  stop_loss_threshold: 0.05

backtesting:
  baseline_strategies: ["BuyAndHold", "MACD", "KDJRSI", "ZMR", "SMA"]

evaluation:
  metrics: ["CumulativeReturn", "AnnualizedReturn", "SharpeRatio", "MaximumDrawdown"]

communication:
  debate_rounds: 3
  document_format: "json"
```

### Example: Local Ollama Setup

```bash
# 1. Install Ollama & pull model
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3.1:8b
ollama serve

# 2. config.yaml
llm:
  provider: "ollama"
  models:
    quick_thinking: "llama3.1:8b"
    deep_thinking: "llama3.1:8b"
    sentiment_analysis: "llama3.1:8b"
  api_timeout: 120
```

---

## Running Backtests

```bash
# Standard run
python main.py

# Custom symbols & dates (via config.yaml edit)
# Or modify main.py directly for programmatic control
```

### Output Metrics

| Metric | Description | Target |
|:---|:---|:---|
| **Cumulative Return** | Total portfolio return over period | > Baseline |
| **Annualized Return** | Geometric mean annual return | > Risk-free rate |
| **Sharpe Ratio** | Risk-adjusted return | > 1.0 |
| **Maximum Drawdown** | Peak-to-trough decline | < 15% |

### Sample Output

```
============================================================
BACKTESTING RESULTS
============================================================
Strategy            CR (%)     AR (%)   Sharpe   MDD (%)   End Value
--------------------------------------------------------------------------------
TradingAgents       28.45      42.12     1.87     8.23      $385,342.10
BuyAndHold          15.23      22.84     0.92     18.45     $345,690.00
MACD                12.67      18.91     0.78     22.10     $338,010.50
KDJRSI              18.34      27.12     1.12     14.67     $355,020.75
ZMR                 9.12       13.45     0.61     25.30     $327,360.00
SMA                 11.89      17.56     0.71     19.80     $335,670.25
--------------------------------------------------------------------------------
TradingAgents outperformed best baseline by: 10.11%
(CR: 28.45% vs 18.34%)
============================================================
```

---

## Project Structure

```
TradingAgents/
├── agent_base.py           # Base agent class (OpenAI client, ReAct prompting)
├── analyst_team.py         # 4 analyst agents (fundamental, sentiment, news, technical)
├── backtester.py           # Backtesting engine with portfolio simulation
├── baseline_strategies.py  # 5 baseline strategies for comparison
├── communication_protocol.py  # Inter-agent messaging (JSON)
├── config.py               # Configuration management (10 providers + auto)
├── config.yaml             # Active configuration
├── config.example.yaml     # Template with all provider examples
├── data_loader.py          # Market data, news, technical indicators
├── evaluation_metrics.py   # CR, AR, Sharpe, MDD calculations
├── fund_manager.py         # Capital allocation & portfolio management
├── main.py                 # Entry point, orchestration
├── README.md               # This file
├── requirements.txt        # Python dependencies
├── researcher_team.py      # Bullish/Bearish researchers with debate
├── risk_manager.py         # Position limits, sector caps, stop-loss
└── trader_agent.py         # Trade execution logic
```

---

## Extending the Framework

### Custom Agent

```python
from agent_base import AgentBase
from config import Config

class CustomAnalyst(AgentBase):
    def __init__(self, config: Config):
        super().__init__("CustomAnalyst", "custom_analyst", config)

    def analyze(self, symbol: str, data: dict) -> dict:
        prompt = f"Analyze {symbol} with custom logic..."
        response = self._call_llm(prompt, self.config.llm_config["models"]["quick_thinking"])
        return self._parse_json_response(response)
```

### Custom Baseline Strategy

```python
# In baseline_strategies.py
class MyStrategy:
    def __init__(self, config):
        self.config = config

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        # Return 1 (long), -1 (short), 0 (flat)
        return signals
```

---

## Troubleshooting

| Issue | Solution |
|:---|:---|
| `OPENROUTER_API_KEY not set` | `export OPENROUTER_API_KEY="sk-or-..."` |
| `Connection refused (Ollama)` | Ensure `ollama serve` is running |
| `Rate limit (Hugging Face)` | Reduce `api_timeout`, increase `max_retries` |
| `Model not found` | Verify model name in provider's dashboard |
| `ImportError: openai` | `pip install -r requirements.txt` |
| `Memory error (large backtest)` | Reduce `symbols` count or date range |

---

## Contributing

```bash
# 1. Fork & clone
git clone https://github.com/your-fork/TradingAgents.git

# 2. Create feature branch
git checkout -b feat/your-feature

# 3. Run tests
pytest tests/ -v

# 4. Submit PR with:
#    - Clear description
#    - Test coverage for new code
#    - Updated config.example.yaml if adding providers
```

### Code Style
- Type hints required for all public methods
- Docstrings in Google/NumPy style
- Black formatting (`black .`)
- Ruff linting (`ruff check .`)

---

## License

**MIT License** — see [LICENSE](LICENSE) for details.

---

## Citation

```bibtex
@software{tradingagents2026,
  title = {TradingAgents: Multi-Agent LLM Framework for Algorithmic Trading},
  author = {Saswat Balyan},
  year = {2026},
  url = {(https://github.com/SaswatBalyan/Trading-Agents)}
}
```

---

## Acknowledgments

- **OpenAI** — API compatibility standard
- **Groq / Together / DeepInfra / Fireworks / Cerebras** — Free tier inference
- **Ollama / LM Studio** — Local inference engines
- **yfinance / ta-lib** — Market data & technical indicators
- **LangChain / AutoGen** — Agent architecture inspiration

---

<div align="center">

**Built for ML researchers & quant enthusiasts**

[Report Bug](https://github.com/your-org/TradingAgents/issues) · [Request Feature](https://github.com/your-org/TradingAgents/issues/new) · [Discussions](https://github.com/your-org/TradingAgents/discussions)

</div>


---

**📡 free trading signals — daily picks** → https://194-242-56-10.sslip.io/m/gh
