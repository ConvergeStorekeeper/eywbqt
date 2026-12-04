## agent_base.py
import json
import time
from typing import Dict, Any, Optional
import openai
from openai import OpenAI
from config import Config


class AgentBase:
    """
    Base class for all agents in the TradingAgents framework.
    Provides common functionality for LLM interaction, JSON parsing, and ReAct prompting.
    """

    def __init__(self, name: str, role: str, config: Config):
        """
        Initialize the agent base with name, role, and configuration.
        
        Args:
            name: The name of the agent
            role: The role of the agent (e.g., "fundamental_analyst", "trader")
            config: Configuration object containing LLM and other settings
        """
        self.name = name
        self.role = role
        self.config = config
        
        # Initialize OpenAI client
        self._init_openai_client()
        
    def _init_openai_client(self) -> None:
        """Initialize the OpenAI client with API key and settings from config."""
        llm_config = self.config.llm_config
        api_key = llm_config.get("api_key")
        if not api_key:
            raise ValueError("API key not found in configuration")
            
        base_url = llm_config.get("base_url", "https://api.openai.com/v1")
        
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=llm_config.get("api_timeout", 30),
            max_retries=llm_config.get("max_retries", 3)
        )
        
    def _call_llm(self, prompt: str, model: str) -> str:
        """
        Call the LLM with the given prompt and model.
        
        Args:
            prompt: The prompt to send to the LLM
            model: The model identifier to use (e.g., "gpt-4o-mini", "o1-preview")
            
        Returns:
            The LLM's response as a string
            
        Raises:
            Exception: If the LLM call fails after retries
        """
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,  # Default temperature, can be made configurable
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            # Log the error and re-raise
            print(f"Error calling LLM for agent {self.name}: {str(e)}")
            raise
            
    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        Parse a JSON response from the LLM, handling potential formatting issues.
        
        Args:
            response: The raw response string from the LLM
            
        Returns:
            Parsed JSON as a dictionary
            
        Raises:
            ValueError: If the response cannot be parsed as JSON
        """
        # Try to parse the response directly as JSON
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # If that fails, try to extract JSON from the response
            # Look for content between curly braces
            start_idx = response.find('{')
            end_idx = response.rfind('}')
            if start_idx != -1 and end_idx != -1 and start_idx < end_idx:
                json_str = response[start_idx:end_idx+1]
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    pass
            # If still not valid JSON, raise an error
            raise ValueError(
                f"Failed to parse JSON from LLM response. Response: {response[:200]}..."
            )
            
    def react_prompt(self, thought: str, action: str, observation: str) -> str:
        """
        Format a ReAct (Reasoning and Acting) prompt step.
        
        Args:
            thought: The reasoning/thought component
            action: The action to be taken
            observation: The observation from the environment or previous action
            
        Returns:
            Formatted ReAct prompt string
        """
        return f"Thought: {thought}\nAction: {action}\nObservation: {observation}"
