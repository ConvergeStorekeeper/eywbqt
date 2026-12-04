# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
## risk_manager.py
import json
from typing import Dict, List, Any, Optional
from agent_base import AgentBase
from communication_protocol import CommunicationProtocol
from config import Config


class RiskManager(AgentBase):
    """
    Risk Management Team agent that evaluates trading decisions against risk parameters
    and suggests adjustments to maintain portfolio within risk constraints.
    """

    def __init__(self, config: Config):
        """
        Initialize the RiskManager agent.
        
        Args:
            config: Configuration object containing LLM and other settings
        """
        super().__init__(
            name="Risk Management Team",
            role="risk_manager",
            config=config
        )
        self.comm_protocol = CommunicationProtocol()
        self.risk_config = config.risk_config
        
    def assess_risk(self, trading_decision: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess the risk of a trading decision based on current market conditions
        and predefined risk parameters.
        
        Args:
            trading_decision: The trading decision document from the Trader Agent
            
        Returns:
            Dictionary representing the risk assessment
        """
        # Extract key information from trading decision
        action = trading_decision.get("action", "HOLD")
        symbol = trading_decision.get("symbol", "UNKNOWN")
        quantity_pct = trading_decision.get("quantity_pct", 0.0)
        confidence = trading_decision.get("confidence", 0.5)
        
        # In a real implementation, we would get current market data here
        # For now, we'll use placeholder values that would be updated with real data
        market_data = self._get_current_market_data(symbol)
        
        # Assess various risk factors
        position_risk = self._assess_position_risk(quantity_pct)
        volatility_risk = self._assess_volatility_risk(market_data)
        liquidity_risk = self._assess_liquidity_risk(market_data)
        sector_risk = self._assess_sector_risk(symbol, quantity_pct)
        
        # Calculate overall risk level
        risk_factors = {
            "position_risk": position_risk,
            "volatility_risk": volatility_risk,
            "liquidity_risk": liquidity_risk,
            "sector_risk": sector_risk
        }
        
        overall_risk_level = self._calculate_overall_risk(risk_factors)
        
        # Determine if the trade is approved based on risk thresholds
        approved = self._is_trade_approved(overall_risk_level, quantity_pct)
        
        # Generate recommended adjustments
        recommended_adjustments = self._generate_risk_adjustments(
            risk_factors, quantity_pct, action
        )
        
        # Create the risk assessment
        assessment = {
            "symbol": symbol,
            "action": action,
            "quantity_pct": quantity_pct,
            "risk_level": overall_risk_level,
            "risk_factors": risk_factors,
            "approved": approved,
            "recommended_adjustments": recommended_adjustments,
            "confidence_impact": self._calculate_confidence_impact(risk_factors, confidence)
        }
        
        return assessment

    def adjust_strategy(self, risk_assessment: Dict[str, Any]) -> Dict[str, Any]:
        """
        Adjust the trading strategy based on risk assessment to comply with risk constraints.
        
        Args:
            risk_assessment: The risk assessment document
            
        Returns:
            Dictionary representing the adjusted trading strategy
        """
        # If already approved and low risk, minimal adjustment needed
        if risk_assessment.get("approved", False) and risk_assessment.get("risk_level") == "LOW":
            return {
                "action": risk_assessment.get("action", "HOLD"),
                "symbol": risk_assessment.get("symbol", "UNKNOWN"),
                "quantity_pct": risk_assessment.get("quantity_pct", 0.0),
                "adjustment_type": "none",
                "reason": "Trade within risk parameters"
            }
        
        # Otherwise, generate adjustments based on risk factors
        symbol = risk_assessment.get("symbol", "UNKNOWN")
        original_action = risk_assessment.get("action", "HOLD")
        original_quantity = risk_assessment.get("quantity_pct", 0.0)
        risk_factors = risk_assessment.get("risk_factors", {})
        
        # Start with original decision
        adjusted_action = original_action
        adjusted_quantity = original_quantity
        adjustments = []
        reasons = []
        
        # Apply position size limits
        if original_quantity > self.risk_config.get("max_position_size", 0.1):
            adjusted_quantity = self.risk_config.get("max_position_size", 0.1)
            adjustments.append("position_size")
            reasons.append(f"Position size reduced to {self.risk_config.get('max_position_size', 0.1)*100}% of portfolio")
        
        # Apply volatility-based adjustments
        volatility_risk = risk_factors.get("volatility_risk", {})
        if volatility_risk.get("level") == "HIGH":
            # Reduce position in high volatility scenarios
            adjusted_quantity *= 0.5
            adjustments.append("volatility")
            reasons.append("Position size reduced due to high volatility")
        
        # Apply liquidity-based adjustments
        liquidity_risk = risk_factors.get("liquidity_risk", {})
        if liquidity_risk.get("level") == "HIGH":
            # Reduce position in low liquidity scenarios
            adjusted_quantity *= 0.7
            adjustments.append("liquidity")
            reasons.append("Position size reduced due to liquidity concerns")
        
        # Apply sector exposure limits (simplified)
        sector_risk = risk_factors.get("sector_risk", {})
        if sector_risk.get("level") == "HIGH":
            adjusted_quantity *= 0.6
            adjustments.append("sector_exposure")
            reasons.append("Position size reduced due to sector concentration limits")
        
        # Ensure quantity is within bounds
        adjusted_quantity = max(0.0, min(adjusted_quantity, self.risk_config.get("max_position_size", 0.1)))
        
        # If adjustments made, consider changing action if position becomes too small
        if adjustments and adjusted_quantity < 0.01:  # Less than 1% position
            adjusted_action = "HOLD"
            adjustments.append("action_change")
            reasons.append("Position too small after risk adjustments, changing to HOLD")
        
        # Create the adjusted strategy
        adjusted_strategy = {
            "symbol": symbol,
            "action": adjusted_action,
            "quantity_pct": adjusted_quantity,
            "original_action": original_action,
            "original_quantity_pct": original_quantity,
            "adjustments": adjustments,
            "adjustment_reasons": reasons,
            "risk_level_after_adjustment": self._calculate_post_adjustment_risk(
                risk_factors, adjusted_quantity
            ),
            "approved": True  # After adjustments, should be within risk parameters
        }
        
        return adjusted_strategy

    def _get_current_market_data(self, symbol: str) -> Dict[str, Any]:
        """
        Get current market data for risk assessment.
        In a full implementation, this would fetch real-time or latest data.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary containing market data relevant for risk assessment
        """
        # Placeholder implementation - in reality, this would connect to data sources
        # For the purpose of this framework, we return simulated data
        return {
            "symbol": symbol,
            "volatility": 0.25,  # 25% annualized volatility (placeholder)
            "volume_ratio": 1.2,  # Volume relative to average (placeholder)
            "bid_ask_spread": 0.001,  # 0.1% spread (placeholder)
            "market_cap": 1000000000000,  # $1T market cap (placeholder)
            "sector": "Technology"  # Placeholder sector
        }

    def _assess_position_risk(self, quantity_pct: float) -> Dict[str, Any]:
        """
        Assess risk related to position size.
        
        Args:
            quantity_pct: Proposed position size as fraction of portfolio
            
        Returns:
            Dictionary with position risk assessment
        """
        max_position = self.risk_config.get("max_position_size", 0.1)
        
        if quantity_pct <= max_position * 0.5:
            level = "LOW"
        elif quantity_pct <= max_position:
            level = "MEDIUM"
        else:
            level = "HIGH"
            
        return {
            "level": level,
            "value": quantity_pct,
            "threshold": max_position,
            "excess": max(0, quantity_pct - max_position)
        }

    def _assess_volatility_risk(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess risk related to market volatility.
        
        Args:
            market_data: Current market data
            
        Returns:
            Dictionary with volatility risk assessment
        """
        volatility = market_data.get("volatility", 0.2)  # Default 20%
        
        # Define volatility thresholds (these could be made configurable)
        if volatility < 0.15:
            level = "LOW"
        elif volatility < 0.35:
            level = "MEDIUM"
        else:
            level = "HIGH"
            
        return {
            "level": level,
            "value": volatility,
            "threshold_low": 0.15,
            "threshold_high": 0.35
        }

    def _assess_liquidity_risk(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess risk related to market liquidity.
        
        Args:
            market_data: Current market data
            
        Returns:
            Dictionary with liquidity risk assessment
        """
        # In practice, we'd look at volume, bid-ask spread, etc.
        volume_ratio = market_data.get("volume_ratio", 1.0)
        bid_ask_spread = market_data.get("bid_ask_spread", 0.001)
        
        # Simple liquidity score based on volume and spread
        liquidity_score = volume_ratio / (1 + bid_ask_spread * 1000)
        
        if liquidity_score > 1.5:
            level = "LOW"
        elif liquidity_score > 0.8:
            level = "MEDIUM"
        else:
            level = "HIGH"
            
        return {
            "level": level,
            "value": liquidity_score,
            "volume_ratio": volume_ratio,
            "bid_ask_spread": bid_ask_spread
        }

    def _assess_sector_risk(self, symbol: str, quantity_pct: float) -> Dict[str, Any]:
        """
        Assess risk related to sector concentration.
        
        Args:
            symbol: Stock symbol
            quantity_pct: Proposed position size
            
        Returns:
            Dictionary with sector risk assessment
        """
        # In a full implementation, we would track sector exposures across the portfolio
        # For now, we'll use a simplified approach
        
        sector = self._get_current_market_data(symbol).get("sector", "Unknown")
        max_sector_exposure = self.risk_config.get("max_sector_exposure", 0.4)
        
        # Placeholder: assume current sector exposure is 30% for demonstration
        current_sector_exposure = 0.3
        new_sector_exposure = current_sector_exposure + quantity_pct
        
        if new_sector_exposure <= max_sector_exposure * 0.7:
            level = "LOW"
        elif new_sector_exposure <= max_sector_exposure:
            level = "MEDIUM"
        else:
            level = "HIGH"
            
        return {
            "level": level,
            "current_exposure": current_sector_exposure,
            "new_exposure": new_sector_exposure,
            "threshold": max_sector_exposure,
            "excess": max(0, new_sector_exposure - max_sector_exposure)
        }

    def _calculate_overall_risk(self, risk_factors: Dict[str, Any]) -> str:
        """
        Calculate overall risk level from individual risk factors.
        
        Args:
            risk_factors: Dictionary of risk factor assessments
            
        Returns:
            Overall risk level ("LOW", "MEDIUM", or "HIGH")
        """
        # Count risk levels
        levels = [factor.get("level", "LOW") for factor in risk_factors.values()]
        high_count = levels.count("HIGH")
        medium_count = levels.count("MEDIUM")
        
        # Overall risk is HIGH if any factor is HIGH
        # Overall risk is MEDIUM if no HIGH but at least one MEDIUM
        # Overall risk is LOW only if all factors are LOW
        if high_count > 0:
            return "HIGH"
        elif medium_count > 0:
            return "MEDIUM"
        else:
            return "LOW"

    def _is_trade_approved(self, risk_level: str, quantity_pct: float) -> bool:
        """
        Determine if a trade should be approved based on risk level and other factors.
        
        Args:
            risk_level: Overall risk level ("LOW", "MEDIUM", or "HIGH")
            quantity_pct: Proposed position size
            
        Returns:
            Boolean indicating if trade is approved
        """
        max_position = self.risk_config.get("max_position_size", 0.1)
        
        # Never approve if position exceeds maximum allowed size
        if quantity_pct > max_position:
            return False
            
        # High risk trades require additional scrutiny
        if risk_level == "HIGH":
            # Only approve high risk trades if position is small
            return quantity_pct <= max_position * 0.5
            
        # Medium and low risk trades are generally approved if within position limits
        return True

    def _generate_risk_adjustments(self, 
                                 risk_factors: Dict[str, Any], 
                                 quantity_pct: float, 
                                 action: str) -> List[Dict[str, Any]]:
        """
        Generate specific risk adjustment recommendations.
        
        Args:
            risk_factors: Dictionary of risk factor assessments
            quantity_pct: Proposed position size
            action: Proposed action (BUY, SELL, HOLD)
            
        Returns:
            List of recommended adjustments
        """
        adjustments = []
        max_position = self.risk_config.get("max_position_size", 0.1)
        stop_loss_threshold = self.risk_config.get("stop_loss_threshold", 0.05)
        
        # Position size adjustment
        if quantity_pct > max_position:
            adjustments.append({
                "type": "position_size",
                "recommended_value": max_position,
                "reason": f"Position size exceeds maximum allowed ({max_position*100}%)"
            })
        
        # Stop-loss recommendation for buy positions
        if action == "BUY" and quantity_pct > 0:
            # Only recommend stop-loss for significant positions
            if quantity_pct >= max_position * 0.5:
                adjustments.append({
                    "type": "stop_loss",
                    "recommended_value": stop_loss_threshold,
                    "reason": f"Recommend {stop_loss_threshold*100}% stop-loss to limit downside"
                })
        
        # Volatility-based adjustments
        volatility_risk = risk_factors.get("volatility_risk", {})
        if volatility_risk.get("level") == "HIGH":
            adjustments.append({
                "type": "volatility_reduction",
                "recommended_value": max_position * 0.5,
                "reason": "Reduce position size due to high volatility"
            })
        
        # Liquidity-based adjustments
        liquidity_risk = risk_factors.get("liquidity_risk", {})
        if liquidity_risk.get("level") == "HIGH":
            adjustments.append({
                "type": "liquidity_reduction",
                "recommended_value": max_position * 0.7,
                "reason": "Reduce position size due to liquidity concerns"
            })
        
        # Sector exposure adjustments
        sector_risk = risk_factors.get("sector_risk", {})
        if sector_risk.get("level") == "HIGH":
            adjustments.append({
                "type": "sector_exposure_reduction",
                "recommended_value": max_position * 0.6,
                "reason": "Reduce position size due to sector concentration limits"
            })
        
        return adjustments

    def _calculate_confidence_impact(self, risk_factors: Dict[str, Any], original_confidence: float) -> float:
        """
        Calculate the impact of risk factors on confidence level.
        
        Args:
            risk_factors: Dictionary of risk factor assessments
            original_confidence: Original confidence from trading decision
            
        Returns:
            Adjusted confidence level
        """
        # Count high/medium risk factors
        levels = [factor.get("level", "LOW") for factor in risk_factors.values()]
        high_count = levels.count("HIGH")
        medium_count = levels.count("MEDIUM")
        
        # Reduce confidence based on risk factors
        confidence = original_confidence
        confidence -= high_count * 0.15
        confidence -= medium_count * 0.05
        
        return max(0.0, min(1.0, confidence))

    def _calculate_post_adjustment_risk(self, risk_factors: Dict[str, Any], adjusted_quantity: float) -> str:
        """
        Calculate risk level after adjustments.
        
        Args:
            risk_factors: Original risk factors
            adjusted_quantity: Adjusted position size
            
        Returns:
            Risk level after adjustments
        """
        # Recalculate position risk with adjusted quantity
        position_risk = self._assess_position_risk(adjusted_quantity)
        
        # Create updated risk factors
        updated_factors = risk_factors.copy()
        updated_factors["position_risk"] = position_risk
        
        return self._calculate_overall_risk(updated_factors)