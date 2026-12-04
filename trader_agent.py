# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
import json
from typing import Dict, List, Any
from agent_base import AgentBase
from config import Config


class TraderAgent(AgentBase):
    """
    Trader Agent that makes final trading decisions based on analyst reports
    and researcher debates, balancing potential returns against associated risks.
    """

    def __init__(self, config: Config):
        """
        Initialize the TraderAgent.
        
        Args:
            config: Configuration object containing LLM and other settings
        """
        super().__init__(
            name="Trader Agent",
            role="trader",
            config=config
        )

    def make_decision(self, analyst_reports: List[Dict[str, Any]], 
                     debate_record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make a trading decision based on analyst reports and researcher debate.
        
        Args:
            analyst_reports: List of analyst report documents from the Analyst Team
            debate_record: Structured document containing the debate between researchers
            
        Returns:
            Dictionary representing the trading decision (to be formatted by CommunicationProtocol)
        """
        # Prepare context from analyst reports and debate record
        context = self._prepare_decision_context(analyst_reports, debate_record)
        
        # Construct prompt for trading decision
        prompt = f"""
You are a Trader Agent in a financial trading firm. Your task is to make a trading decision 
based on the comprehensive analysis from the Analyst Team and the nuanced perspectives 
from the Researcher Team's debate.

Analysis Context:
{context}

Based on all available information, provide a trading decision that includes:
1. The action to take (BUY, SELL, or HOLD)
2. The quantity or position size (as a percentage of available capital)
3. Confidence level in the decision (0-100%)
4. Expected return horizon and magnitude
5. Risk level associated with the decision
6. Clear rationale explaining your decision

Your response MUST be a valid JSON object with the following structure:
{{
  "action": "BUY" or "SELL" or "HOLD",
  "symbol": "stock_symbol",  // e.g., "AAPL"
  "quantity_pct": float,  // Percentage of portfolio to allocate (0.0 to 1.0)
  "confidence": float,  // Confidence level between 0 and 1
  "expected_return": float,  // Expected return as decimal (e.g., 0.05 for 5%)
  "risk_level": "LOW" or "MEDIUM" or "HIGH",
  "rationale": {{
    "summary": string,  // Brief summary of the decision
    "key_factors": [string],  // Key considerations that led to this decision
    "analyst_consensus": string,  // How the analyst team views aligned
    "debate_outcome": string,  // How the researcher debate influenced the decision
    "risk_considerations": [string]  // Specific risks that were considered
  }}
}}

Important considerations:
- Base your decision on the most recent available data
- Consider both short-term signals and long-term fundamentals
- Balance potential returns against risk exposure
- Ensure position sizing aligns with prudent risk management practices
"""
        
        try:
            # Use deep-thinking model for reasoning-intensive decision making
            model = self.config.llm_config.get("models", {}).get("deep_thinking", "o1-preview")
            response = self._call_llm(prompt, model)
            decision = self._parse_json_response(response)
            
            # Validate and structure the decision
            return self._validate_decision(decision, analyst_reports)
        except Exception as e:
            print(f"Error in TraderAgent.make_decision: {str(e)}")
            # Return a default HOLD decision on error
            return self._get_default_decision(analyst_reports)

    def _prepare_decision_context(self, analyst_reports: List[Dict[str, Any]], 
                                debate_record: Dict[str, Any]) -> str:
        """
        Prepare a summarized context from analyst reports and debate record for the LLM prompt.
        
        Args:
            analyst_reports: List of analyst report documents
            debate_record: Structured debate record
            
        Returns:
            Formatted string summarizing the analysis context
        """
        context_parts = []
        
        # Add analyst reports summary
        context_parts.append("ANALYST TEAM REPORTS:")
        for report in analyst_reports:
            agent_type = report.get("agent_type", "unknown").upper()
            key_metrics = report.get("key_metrics", {})
            insights = report.get("insights", [])
            
            context_parts.append(f"""
{agent_type} ANALYST:
- Key Metrics: {json.dumps(key_metrics)}
- Insights: {'; '.join(insights) if insights else 'None identified'}
""")
        
        # Add debate record summary
        context_parts.append("\nRESEARCHER TEAM DEBATE:")
        bullish_view = debate_record.get("bullish_perspective", {})
        bearish_view = debate_record.get("bearish_perspective", {})
        facilitator_summary = debate_record.get("facilitator_summary", {})
        
        context_parts.append(f"""
BULLISH PERSPECTIVE:
- Key Points: {'; '.join(bullish_view.get('key_points', []))}
- Confidence: {bullish_view.get('confidence', 0.5):.2f}
- Summary: {bullish_view.get('summary', 'Not provided')}

BEARISH PERSPECTIVE:
- Key Points: {'; '.join(bearish_view.get('key_points', []))}
- Confidence: {bearish_view.get('confidence', 0.5):.2f}
- Summary: {bearish_view.get('summary', 'Not provided')}

FACILITATOR SUMMARY:
- Consensus: {facilitator_summary.get('consensus', 'No consensus reached')}
- Confidence Level: {facilitator_summary.get('confidence_level', 'medium')}
""")
        
        return "\n".join(context_parts)

    def _validate_decision(self, decision: Dict[str, Any], 
                          analyst_reports: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate and ensure the decision dictionary has the required structure.
        
        Args:
            decision: The decision dictionary from LLM response
            analyst_reports: List of analyst reports (to infer symbol if missing)
            
        Returns:
            Validated decision dictionary with default values for missing fields
        """
        # Determine symbol from analyst reports if not provided
        symbol = decision.get("symbol", "UNKNOWN")
        if symbol == "UNKNOWN" and analyst_reports:
            # Try to extract symbol from the first analyst report
            for report in analyst_reports:
                analysis = report.get("analysis", {})
                if "symbol" in analysis:
                    symbol = analysis["symbol"]
                    break
                # Try alternative locations
                if "ticker" in analysis:
                    symbol = analysis["ticker"]
                    break
        
        # Ensure required fields exist with appropriate types and constraints
        validated = {
            "action": decision.get("action", "HOLD").upper(),
            "symbol": symbol,
            "quantity_pct": max(0.0, min(1.0, float(decision.get("quantity_pct", 0.0)))),
            "confidence": max(0.0, min(1.0, float(decision.get("confidence", 0.5)))),
            "expected_return": float(decision.get("expected_return", 0.0)),
            "risk_level": decision.get("risk_level", "MEDIUM").upper(),
            "rationale": {
                "summary": decision.get("rationale", {}).get("summary", "No summary provided"),
                "key_factors": decision.get("rationale", {}).get("key_factors", []),
                "analyst_consensus": decision.get("rationale", {}).get("analyst_consensus", "Not specified"),
                "debate_outcome": decision.get("rationale", {}).get("debate_outcome", "Not specified"),
                "risk_considerations": decision.get("rationale", {}).get("risk_considerations", [])
            }
        }
        
        # Validate action
        if validated["action"] not in ["BUY", "SELL", "HOLD"]:
            validated["action"] = "HOLD"
        
        # Validate risk level
        if validated["risk_level"] not in ["LOW", "MEDIUM", "HIGH"]:
            validated["risk_level"] = "MEDIUM"
        
        # Ensure lists are actually lists
        for key in ["key_factors", "risk_considerations"]:
            if not isinstance(validated["rationale"][key], list):
                validated["rationale"][key] = [str(validated["rationale"][key])] if validated["rationale"][key] else []
        
        # Ensure string fields are strings
        for key in ["summary", "analyst_consensus", "debate_outcome"]:
            if not isinstance(validated["rationale"][key], str):
                validated["rationale"][key] = str(validated["rationale"][key])
        
        return validated

    def _get_default_decision(self, analyst_reports: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Return a default HOLD decision in case of errors.
        
        Args:
            analyst_reports: List of analyst reports (to infer symbol if possible)
            
        Returns:
            Default decision dictionary
        """
        # Try to determine symbol from analyst reports
        symbol = "UNKNOWN"
        if analyst_reports:
            for report in analyst_reports:
                analysis = report.get("analysis", {})
                if "symbol" in analysis:
                    symbol = analysis["symbol"]
                    break
                if "ticker" in analysis:
                    symbol = analysis["ticker"]
                    break
        
        return {
            "action": "HOLD",
            "symbol": symbol,
            "quantity_pct": 0.0,
            "confidence": 0.1,
            "expected_return": 0.0,
            "risk_level": "MEDIUM",
            "rationale": {
                "summary": "Unable to make informed decision due to data or processing errors",
                "key_factors": ["Insufficient data for decision making"],
                "analyst_consensus": "Unable to determine",
                "debate_outcome": "Unable to determine",
                "risk_considerations": ["Decision-making process encountered errors"]
            }
        }
