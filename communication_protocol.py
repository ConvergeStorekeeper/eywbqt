# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
## communication_protocol.py
import json
from typing import Dict, List, Any, Optional
from datetime import datetime


class CommunicationProtocol:
    """
    Manages structured document exchange between agents in the TradingAgents framework.
    Creates and parses JSON documents for analyst reports, debate records, trading decisions,
    and risk assessments to ensure clear, focused communication avoiding the "telephone effect".
    """

    def __init__(self):
        """Initialize the communication protocol."""
        # No specific initialization needed for now
        pass

    def create_analyst_report(self, agent_type: str, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a standardized analyst report document.
        
        Args:
            agent_type: Type of analyst ("fundamental", "sentiment", "news", or "technical")
            analysis: The raw analysis results from the agent
            
        Returns:
            Standardized JSON document representing the analyst report
        """
        report = {
            "document_type": "analyst_report",
            "agent_type": agent_type,
            "timestamp": datetime.now().isoformat(),
            "analysis": analysis,
            "key_metrics": self._extract_key_metrics(agent_type, analysis),
            "insights": analysis.get("insights", []),
            "recommendations": analysis.get("recommendations", [])
        }
        return report

    def create_debate_record(self, bullish_view: Dict[str, Any], 
                           bearish_view: Dict[str, Any], 
                           facilitator_summary: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a record of the debate between bullish and bearish researchers.
        
        Args:
            bullish_view: The bullish researcher's perspective
            bearish_view: The bearish researcher's perspective
            facilitator_summary: Summary of the debate outcome by facilitator
            
        Returns:
            Standardized JSON document representing the debate record
        """
        record = {
            "document_type": "debate_record",
            "timestamp": datetime.now().isoformat(),
            "bullish_perspective": bullish_view,
            "bearish_perspective": bearish_view,
            "facilitator_summary": facilitator_summary,
            "consensus": facilitator_summary.get("consensus", "No consensus reached"),
            "confidence_level": facilitator_summary.get("confidence_level", "medium")
        }
        return record

    def create_trading_decision(self, decision: Dict[str, Any], 
                              rationale: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a document for the trader's decision.
        
        Args:
            decision: The actual trading decision (BUY, SELL, HOLD, etc.)
            rationale: The reasoning behind the decision
            
        Returns:
            Standardized JSON document representing the trading decision
        """
        trading_decision = {
            "document_type": "trading_decision",
            "timestamp": datetime.now().isoformat(),
            "decision": decision,
            "rationale": rationale,
            "confidence_score": rationale.get("confidence_score", 0.5),
            "expected_return": rationale.get("expected_return", 0.0),
            "risk_level": rationale.get("risk_level", "medium")
        }
        return trading_decision

    def create_risk_assessment(self, assessment: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a document for risk assessment.
        
        Args:
            assessment: The risk assessment results
            
        Returns:
            Standardized JSON document representing the risk assessment
        """
        risk_assessment = {
            "document_type": "risk_assessment",
            "timestamp": datetime.now().isoformat(),
            "assessment": assessment,
            "risk_level": assessment.get("risk_level", "medium"),
            "recommended_adjustments": assessment.get("recommended_adjustments", []),
            "approved": assessment.get("approved", False)
        }
        return risk_assessment

    def get_analyst_reports(self, state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract all analyst reports from the agent state.
        
        Args:
            state: The global agent state containing all communications
            
        Returns:
            List of analyst report documents
        """
        reports = []
        communications = state.get("communications", [])
        
        for comm in communications:
            if comm.get("document_type") == "analyst_report":
                reports.append(comm)
                
        return reports

    def get_debate_records(self, state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract all debate records from the agent state.
        
        Args:
            state: The global agent state containing all communications
            
        Returns:
            List of debate record documents
        """
        records = []
        communications = state.get("communications", [])
        
        for comm in communications:
            if comm.get("document_type") == "debate_record":
                records.append(comm)
                
        return records

    def get_trading_decisions(self, state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract all trading decisions from the agent state.
        
        Args:
            state: The global agent state containing all communications
            
        Returns:
            List of trading decision documents
        """
        decisions = []
        communications = state.get("communications", [])
        
        for comm in communications:
            if comm.get("document_type") == "trading_decision":
                decisions.append(comm)
                
        return decisions

    def _extract_key_metrics(self, agent_type: str, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract key metrics from analysis based on agent type.
        
        Args:
            agent_type: Type of analyst
            analysis: The raw analysis results
            
        Returns:
            Dictionary of key metrics
        """
        # Default implementation - can be overridden or extended
        key_metrics = analysis.get("key_metrics", {})
        
        # Add agent-type specific default metrics if none provided
        if not key_metrics:
            if agent_type == "fundamental":
                key_metrics = {
                    "pe_ratio": analysis.get("pe_ratio", 0.0),
                    "roe": analysis.get("roe", 0.0),
                    "debt_to_equity": analysis.get("debt_to_equity", 0.0)
                }
            elif agent_type == "sentiment":
                key_metrics = {
                    "sentiment_score": analysis.get("sentiment_score", 0.0),
                    "confidence": analysis.get("confidence", 0.0)
                }
            elif agent_type == "news":
                key_metrics = {
                    "news_impact_score": analysis.get("news_impact_score", 0.0),
                    "relevance": analysis.get("relevance", 0.0)
                }
            elif agent_type == "technical":
                key_metrics = {
                    "rsi": analysis.get("rsi", 0.0),
                    "macd": analysis.get("macd", 0.0),
                    "signal": analysis.get("signal", 0.0)
                }
                
        return key_metrics
