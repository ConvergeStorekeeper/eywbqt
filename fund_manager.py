# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
## fund_manager.py
import json
from typing import Dict, Any
from agent_base import AgentBase
from communication_protocol import CommunicationProtocol
from config import Config


class FundManager(AgentBase):
    """
    Fund Manager agent that reviews risk-adjusted trading decisions,
    provides final approval, and executes trades in the simulation.
    """

    def __init__(self, config: Config):
        """
        Initialize the FundManager agent.
        
        Args:
            config: Configuration object containing LLM and other settings
        """
        super().__init__(
            name="Fund Manager",
            role="fund_manager",
            config=config
        )
        self.comm_protocol = CommunicationProtocol()
        self.trading_config = config.trading_config
        
    def approve_trade(self, risk_adjusted_decision: Dict[str, Any]) -> Dict[str, Any]:
        """
        Review risk-adjusted trading decision and provide final approval.
        
        Args:
            risk_adjusted_decision: The risk-adjusted trading decision from Risk Manager
            
        Returns:
            Dictionary representing the approved trade decision
        """
        # Prepare context from the risk-adjusted decision
        context = self._prepare_approval_context(risk_adjusted_decision)
        
        # Construct prompt for fund manager approval
        prompt = f"""
You are the Fund Manager in a financial trading firm. Your task is to review the risk-adjusted 
trading decision from the Risk Management Team and provide final approval or rejection.

Risk-Adjusted Decision:
{context}

Based on your review, provide a final decision that includes:
1. Whether to APPROVE or REJECT the trade
2. Final position size (if approved)
3. Confidence level in the decision (0-100%)
4. Clear rationale for your approval or rejection
5. Any final conditions or modifications to the trade

Your response MUST be a valid JSON object with the following structure:
{{
  "approval": "APPROVE" or "REJECT",
  "symbol": "stock_symbol",  // e.g., "AAPL"
  "quantity_pct": float,  // Final percentage of portfolio to allocate (0.0 to 1.0)
  "confidence": float,  // Confidence level between 0 and 1
  "rationale": {{
    "summary": string,  // Brief summary of the decision
    "risk_assessment_review": string,  // Your evaluation of the risk management team's assessment
    "final_considerations": [string],  // Key factors that led to your decision
    "conditions": [string]  // Any conditions attached to approval (if applicable)
  }}
}}

Important considerations:
- The Risk Management Team has already adjusted the trade to comply with risk parameters
- Your role is to provide final oversight and consider broader fund-level objectives
- Consider the overall portfolio context and fund mandate
- If rejecting, provide clear justification
- If approving, you may further adjust the position size if warranted
"""
        
        try:
            # Use deep-thinking model for reasoning-intensive decision making
            model = self.config.llm_config.get("models", {}).get("deep_thinking", "o1-preview")
            response = self._call_llm(prompt, model)
            decision = self._parse_json_response(response)
            
            # Validate and structure the decision
            return self._validate_approval_decision(decision, risk_adjusted_decision)
        except Exception as e:
            print(f"Error in FundManager.approve_trade: {str(e)}")
            # Return a default REJECT decision on error
            return self._get_default_decision(risk_adjusted_decision, approved=False)

    def execute_trade(self, approved_trade: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the approved trade in the backtesting simulation.
        
        Args:
            approved_trade: The approved trading decision from the Fund Manager
            
        Returns:
            Dictionary representing the execution result
        """
        # Extract trade details
        symbol = approved_trade.get("symbol", "UNKNOWN")
        action = approved_trade.get("action", "HOLD")  # Note: approve_trade doesn't set action, need to infer
        quantity_pct = approved_trade.get("quantity_pct", 0.0)
        
        # Determine action based on approval and original intent
        # If approved but no explicit action, infer from context or default to BUY for positive quantity
        approval = approved_trade.get("approval", "REJECT")
        if approval == "APPROVE" and quantity_pct > 0:
            # Infer action from context if not provided
            action = approved_trade.get("action", "BUY")
        else:
            action = "HOLD"
            quantity_pct = 0.0  # No execution if not approved or zero quantity
        
        # In a real backtest, we would interface with a broker/exchange here
        # For this framework, we simulate the execution
        
        # Get current market price for execution (would come from data in practice)
        # For now, we'll use a placeholder - in backtesting this would be actual market data
        execution_price = 100.0  # Placeholder
        
        # Calculate shares based on quantity percentage and portfolio value
        # This would be calculated based on current portfolio value in backtesting
        portfolio_value = self.trading_config.get("initial_capital", 300000)
        cash_amount = portfolio_value * (quantity_pct / 100.0 if quantity_pct > 1 else quantity_pct)
        shares = cash_amount / execution_price if execution_price > 0 else 0
        
        # Calculate costs
        commission = abs(cash_amount) * self.trading_config.get("commission_rate", 0.001)
        slippage = abs(cash_amount) * self.trading_config.get("slippage_factor", 0.0005)
        total_cost = commission + slippage
        
        # Create execution result
        execution_result = {
            "symbol": symbol,
            "action": action,
            "shares": shares,
            "execution_price": execution_price,
            "cash_amount": cash_amount,
            "commission": commission,
            "slippage": slippage,
            "total_cost": total_cost,
            "timestamp": self._get_current_timestamp(),
            "approved": approved_trade.get("approval", "REJECT") == "APPROVE",
            "approval_confidence": approved_trade.get("confidence", 0.0),
            "approval_rationale": approved_trade.get("rationale", {}).get("summary", "No rationale provided")
        }
        
        return execution_result

    def _prepare_approval_context(self, risk_adjusted_decision: Dict[str, Any]) -> str:
        """
        Prepare a summarized context from the risk-adjusted decision for the LLM prompt.
        
        Args:
            risk_adjusted_decision: The risk-adjusted trading decision
            
        Returns:
            Formatted string summarizing the decision context
        """
        context_parts = []
        
        # Add risk-adjusted decision details
        context_parts.append("RISK-ADJUSTED TRADING DECISION:")
        context_parts.append(f"""
Action: {risk_adjusted_decision.get('action', 'UNKNOWN')}
Symbol: {risk_adjusted_decision.get('symbol', 'UNKNOWN')}
Quantity (% of portfolio): {risk_adjusted_decision.get('quantity_pct', 0.0):.2%}
Risk Level After Adjustment: {risk_adjusted_decision.get('risk_level_after_adjustment', 'UNKNOWN')}
Original Action: {risk_adjusted_decision.get('original_action', 'UNKNOWN')}
Original Quantity: {risk_adjusted_decision.get('original_quantity_pct', 0.0):.2%}
""")
        
        # Add adjustment details if any
        adjustments = risk_adjusted_decision.get("adjustments", [])
        if adjustments:
            context_parts.append(f"Adjustments Made: {', '.join(adjustments)}")
            adjustment_reasons = risk_adjusted_decision.get("adjustment_reasons", [])
            if adjustment_reasons:
                context_parts.append(f"Adjustment Reasons: {'; '.join(adjustment_reasons)}")
        
        # Add risk factors that were considered
        risk_factors = risk_adjusted_decision.get("risk_factors", {})
        if risk_factors:
            context_parts.append("\nRisk Factors Considered:")
            for factor_name, factor_data in risk_factors.items():
                if isinstance(factor_data, dict) and "level" in factor_data:
                    context_parts.append(f"- {factor_name}: {factor_data['level']} risk")
        
        return "\n".join(context_parts)

    def _validate_approval_decision(self, decision: Dict[str, Any], 
                                   risk_adjusted_decision: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and ensure the approval decision dictionary has the required structure.
        
        Args:
            decision: The decision dictionary from LLM response
            risk_adjusted_decision: The original risk-adjusted decision (for fallback values)
            
        Returns:
            Validated decision dictionary with default values for missing fields
        """
        # Determine symbol from risk-adjusted decision
        symbol = decision.get("symbol", risk_adjusted_decision.get("symbol", "UNKNOWN"))
        
        # Ensure required fields exist with appropriate types and constraints
        validated = {
            "approval": decision.get("approval", "REJECT").upper(),
            "symbol": symbol,
            "quantity_pct": max(0.0, min(1.0, float(decision.get("quantity_pct", 0.0)))),
            "confidence": max(0.0, min(1.0, float(decision.get("confidence", 0.5)))),
            "rationale": {
                "summary": decision.get("rationale", {}).get("summary", "No summary provided"),
                "risk_assessment_review": decision.get("rationale", {}).get("risk_assessment_review", "Not specified"),
                "final_considerations": decision.get("rationale", {}).get("final_considerations", []),
                "conditions": decision.get("rationale", {}).get("conditions", [])
            }
        }
        
        # Validate approval
        if validated["approval"] not in ["APPROVE", "REJECT"]:
            validated["approval"] = "REJECT"
        
        # If rejecting, quantity should be zero
        if validated["approval"] == "REJECT":
            validated["quantity_pct"] = 0.0
        
        # Ensure lists are actually lists
        for key in ["final_considerations", "conditions"]:
            if not isinstance(validated["rationale"][key], list):
                validated["rationale"][key] = [str(validated["rationale"][key])] if validated["rationale"][key] else []
        
        # Ensure string fields are strings
        for key in ["summary", "risk_assessment_review"]:
            if not isinstance(validated["rationale"][key], str):
                validated["rationale"][key] = str(validated["rationale"][key])
        
        return validated

    def _get_default_decision(self, risk_adjusted_decision: Dict[str, Any], approved: bool = False) -> Dict[str, Any]:
        """
        Return a default decision in case of errors.
        
        Args:
            risk_adjusted_decision: The risk-adjusted trading decision (for context)
            approved: Whether to default to approval or rejection
            
        Returns:
            Default decision dictionary
        """
        symbol = risk_adjusted_decision.get("symbol", "UNKNOWN")
        quantity_pct = risk_adjusted_decision.get("quantity_pct", 0.0) if approved else 0.0
        
        return {
            "approval": "APPROVE" if approved else "REJECT",
            "symbol": symbol,
            "quantity_pct": quantity_pct,
            "confidence": 0.1,
            "rationale": {
                "summary": "Unable to make informed approval decision due to data or processing errors",
                "risk_assessment_review": "Error in approval process",
                "final_considerations": ["Approval process encountered errors"],
                "conditions": [] if approved else ["Trade rejected due to approval process errors"]
            }
        }

    def _get_current_timestamp(self) -> str:
        """
        Get current timestamp in ISO format.
        
        Returns:
            Current timestamp as ISO format string
        """
        from datetime import datetime
        return datetime.now().isoformat()
