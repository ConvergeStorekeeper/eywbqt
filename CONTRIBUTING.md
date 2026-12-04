# Contributing to TradingAgents

Thank you for your interest in contributing! This document outlines the process for contributing to the TradingAgents framework.

---

## Code of Conduct

This project adheres to a **Code of Conduct** — by participating, you agree to uphold it. Please report unacceptable behavior to the maintainers.

---

## How to Contribute

### 1. Reporting Issues

- **Bug reports**: Include Python version, OS, provider, config (sanitized), and full traceback
- **Feature requests**: Describe the use case and expected behavior
- **Questions**: Use GitHub Discussions for general questions

### 2. Development Setup

```bash
# Fork & clone
git clone https://github.com/your-fork/TradingAgents.git
cd TradingAgents

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

### 3. Making Changes

```bash
# Create feature branch
git checkout -b feat/your-feature-name

# Make changes with tests
# ...

# Run quality checks
black .
ruff check .
mypy .
pytest tests/ -v

# Commit with conventional messages
git commit -m "feat: add support for Anthropic provider"

# Push & open PR
git push origin feat/your-feature-name
```

---

## Pull Request Guidelines

### PR Title Format

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add Cerebras provider support
fix: resolve Ollama timeout on large contexts
docs: update quick start for auto mode
refactor: extract agent factory pattern
test: add integration tests for backtester
```

### PR Requirements

- [ ] **Tests pass** — `pytest tests/ -v`
- [ ] **Type hints** — All public functions/methods typed
- [ ] **Docstrings** — Google/NumPy style for new modules
- [ ] **Formatting** — `black .` and `ruff check .` pass
- [ ] **Documentation** — Update `config.example.yaml` and `README.md` if needed
- [ ] **No breaking changes** — Or include migration guide

### Review Process

1. Automated checks (CI) must pass
2. At least one maintainer review
3. Address review comments
4. Squash & merge by maintainer

---

## Adding New LLM Providers

### 1. Update `config.py`

```python
# In PROVIDER_CONFIGS dict
"anthropic": ("ANTHROPIC_API_KEY", "https://api.anthropic.com/v1", True),

# In AUTO_PROVIDER_PRIORITY list (add at appropriate position)
AUTO_PROVIDER_PRIORITY = [
    "groq", "together", "anthropic",  # ... etc
]
```

### 2. Update `config.example.yaml`

Add commented example block with:
- Provider name
- Env var
- Default model (Llama 3.1 8B equivalent)
- API key URL

### 3. Update `main.py`

Add to `PROVIDER_ENV_VARS` and `PROVIDER_URLS` dicts.

### 4. Test

```bash
# Set API key
export ANTHROPIC_API_KEY="sk-ant-..."

# Test config loading
python -c "from config import Config; c=Config('config.yaml'); print(c.llm_config)"
```

---

## Testing

### Test Structure

```
tests/
├── unit/           # Unit tests for individual modules
├── integration/    # End-to-end backtest tests
├── fixtures/       # Test data, mock responses
└── conftest.py     # Pytest configuration
```

### Running Tests

```bash
# All tests
pytest

# Unit only
pytest tests/unit/

# Integration only
pytest tests/integration/

# With coverage
pytest --cov=. --cov-report=html
```

### Writing Tests

```python
# tests/unit/test_config.py
import pytest
from config import Config

def test_auto_provider_selection():
    cfg = Config("tests/fixtures/config_auto.yaml")
    assert cfg.llm_config["provider"] in Config.AUTO_PROVIDER_PRIORITY
```

---

## Code Style

### Python

- **Formatter**: Black (line length 100)
- **Linter**: Ruff (with all rules enabled)
- **Type checker**: MyPy (strict mode)
- **Imports**: Absolute imports, grouped (stdlib, third-party, local)

### Configuration Files

- YAML: 2-space indent, no trailing spaces
- Comments: `# ` for inline, block comments for sections

### Git Commits

- **Subject**: Imperative mood, ≤ 72 chars
- **Body**: Explain *why*, not *what*
- **References**: Link issues (`Fixes #123`)

---

## Architecture Decisions

Significant changes require an **Architecture Decision Record (ADR)**:

```
docs/adr/
├── 001-use-openai-compatible-client.md
├── 002-agent-base-class-design.md
└── 003-provider-auto-selection.md
```

---

## Release Process

Maintainers only:

```bash
# 1. Update version in pyproject.toml
# 2. Update CHANGELOG.md
# 3. Create release tag
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0

# 4. GitHub Actions builds & publishes to PyPI
```

---

## Questions?

- **General**: GitHub Discussions
- **Security**: Email maintainers directly
- **Commercial**: See [LICENSE](LICENSE)

---

*Thank you for contributing to TradingAgents!*