# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
## config.py
import os
import yaml
from typing import Dict, Any, Optional


class Config:
    """
    Configuration management class for the TradingAgents framework.
    Loads and stores system parameters from config.yaml and environment variables.
    """

    # Provider configurations: (env_var_name, base_url, requires_api_key)
    PROVIDER_CONFIGS = {
        "openai": ("OPENAI_API_KEY", "https://api.openai.com/v1", True),
        "openrouter": ("OPENROUTER_API_KEY", "https://openrouter.ai/api/v1", True),
        "groq": ("GROQ_API_KEY", "https://api.groq.com/openai/v1", True),
        "together": ("TOGETHER_API_KEY", "https://api.together.xyz/v1", True),
        "deepinfra": ("DEEPINFRA_API_KEY", "https://api.deepinfra.com/v1/openai", True),
        "fireworks": ("FIREWORKS_API_KEY", "https://api.fireworks.ai/inference/v1", True),
        "cerebras": ("CEREBRAS_API_KEY", "https://api.cerebras.ai/v1", True),
        "huggingface": ("HF_API_KEY", "https://api-inference.huggingface.co/v1", True),
        "ollama": (None, "http://localhost:11434/v1", False),
        "lmstudio": (None, "http://localhost:1234/v1", False),
    }

    # Auto mode priority order (cloud first, then local)
    AUTO_PROVIDER_PRIORITY = [
        "groq",
        "together",
        "deepinfra",
        "fireworks",
        "cerebras",
        "huggingface",
        "openrouter",
        "openai",
        "ollama",
        "lmstudio",
    ]

    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize configuration by loading from YAML file and environment variables.

        Args:
            config_path: Path to the configuration YAML file
        """
        # Load base configuration from YAML
        with open(config_path, 'r') as f:
            config_data = yaml.safe_load(f)

        # LLM Configuration
        self.llm_config: Dict[str, Any] = config_data.get("llm", {})
        self._load_llm_api_keys()

        # Data Configuration
        self.data_config: Dict[str, Any] = config_data.get("data", {})

        # Trading Configuration (includes backtesting, evaluation, communication sections)
        self.trading_config: Dict[str, Any] = config_data.get("trading", {})
        # Add backtesting, evaluation, and communication sections to trading_config
        self.trading_config["backtesting"] = config_data.get("backtesting", {})
        self.trading_config["evaluation"] = config_data.get("evaluation", {})
        self.trading_config["communication"] = config_data.get("communication", {})

        # Risk Management Configuration
        self.risk_config: Dict[str, Any] = config_data.get("risk_management", {})

    def _load_llm_api_keys(self) -> None:
        """
        Load API keys from environment variables based on LLM provider.
        Supports auto mode which tries providers in priority order.
        """
        provider = self.llm_config.get("provider", "").lower()
        
        if provider == "auto":
            self._auto_select_provider()
            return

        if provider not in self.PROVIDER_CONFIGS:
            supported = ", ".join(sorted(self.PROVIDER_CONFIGS.keys()))
            raise ValueError(
                f"Unsupported LLM provider: '{provider}'. Supported providers: {supported}, auto"
            )

        env_var, base_url, requires_key = self.PROVIDER_CONFIGS[provider]

        if requires_key:
            if not env_var:
                raise ValueError(f"Internal error: provider '{provider}' requires API key but no env var defined")
            api_key = os.environ.get(env_var)
            if not api_key:
                raise ValueError(
                    f"{env_var} environment variable is required for {provider} provider. "
                    f"Get one from the provider's website."
                )
            self.llm_config["api_key"] = api_key
        else:
            # Local providers don't need API key
            self.llm_config["api_key"] = "not-needed"

        # Use configured base_url or default
        self.llm_config["base_url"] = self.llm_config.get("base_url", base_url)

    def _auto_select_provider(self) -> None:
        """
        Automatically select the first available provider in priority order.
        Tries cloud providers first (checking for API keys), then local providers.
        """
        for provider in self.AUTO_PROVIDER_PRIORITY:
            env_var, base_url, requires_key = self.PROVIDER_CONFIGS[provider]
            
            if requires_key:
                api_key = os.environ.get(env_var)
                if api_key:
                    self.llm_config["provider"] = provider
                    self.llm_config["api_key"] = api_key
                    self.llm_config["base_url"] = self.llm_config.get("base_url", base_url)
                    print(f"Auto-selected provider: {provider}")
                    return
            else:
                # For local providers, we can't easily check if they're running without making a request
                # So we'll select the first local provider as fallback
                # User should ensure the local server is running
                self.llm_config["provider"] = provider
                self.llm_config["api_key"] = "not-needed"
                self.llm_config["base_url"] = self.llm_config.get("base_url", base_url)
                print(f"Auto-selected local provider: {provider} (ensure server is running)")
                return

        # If no provider found
        cloud_providers = [p for p in self.AUTO_PROVIDER_PRIORITY if self.PROVIDER_CONFIGS[p][2]]
        local_providers = [p for p in self.AUTO_PROVIDER_PRIORITY if not self.PROVIDER_CONFIGS[p][2]]
        raise ValueError(
            f"No available LLM provider found. Set one of these environment variables: "
            f"{', '.join(self.PROVIDER_CONFIGS[p][0] for p in cloud_providers if self.PROVIDER_CONFIGS[p][0])}, "
            f"or ensure a local server is running ({', '.join(local_providers)})"
        )

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key (for backward compatibility).
        Note: This method is kept for compatibility but direct attribute access is preferred.

        Args:
            key: Configuration key (e.g., "llm", "data")
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        return getattr(self, f"{key}_config", default)
