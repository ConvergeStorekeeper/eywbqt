## researcher_team.py
import json
from typing import Dict, List, Any
from agent_base import AgentBase
from config import Config


class BullishResearcher(AgentBase):
    """
    Bullish Researcher agent that forms optimistic investment opinions
    and engages in structured debates with the Bearish Researcher.
    """

    def __init__(self, config: Config):
        """
        Initialize the BullishResearcher agent.

        Args:
            config: Configuration object containing LLM and other settings
        """
        super().__init__(
            name="Bullish Researcher",
            role="bullish_researcher",
            config=config
        )

    def form_opinion(self, analyst_reports: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Form a bullish investment opinion based on analyst reports.

        Args:
            analyst_reports: List of analyst report documents from the Analyst Team

        Returns:
            Dictionary representing the bullish perspective
        """
        # Prepare context from analyst reports
        context = self._prepare_analyst_context(analyst_reports)

        # Construct prompt for bullish analysis
        prompt = f"""
You are a Bullish Researcher in a financial trading firm. Your task is to analyze the provided analyst reports and form an optimistic investment perspective.

Analyst Reports Summary:
{context}

Based on these reports, provide a bullish assessment covering:
1. Key positive indicators and growth opportunities
2. Strengths in fundamentals, sentiment, news, and technical factors
3. Potential catalysts for stock price appreciation
4. Confidence level in the bullish outlook (0-100%)
5. Any risks or concerns that are outweighed by the positive factors

Your response MUST be a valid JSON object with the following structure:
{{
  "perspective": "bullish",
  "key_points": [string],  // List of bullish arguments
  "growth_potential": string,  // Description of growth opportunities
  "strengths": {{
    "fundamental": [string],
    "sentiment": [string],
    "news": [string],
    "technical": [string]
  }},
  "catalysts": [string],  // Potential positive triggers
  "confidence": float,  // Confidence level between 0 and 1
  "summary": string  // Concise summary of the bullish case
}}
"""

        try:
            # Use deep-thinking model for reasoning-intensive task
            model = self.config.llm_config.get("models", {}).get("deep_thinking", "o1-preview")
            response = self._call_llm(prompt, model)
            opinion = self._parse_json_response(response)

            # Validate and set default structure if needed
            return self._validate_opinion(opinion, "bullish")
        except Exception as e:
            print(f"Error in BullishResearcher.form_opinion: {str(e)}")
            # Return default bullish opinion on error
            return self._get_default_opinion("bullish")

    def debate(self, bearish_view: Dict[str, Any], round_num: int) -> Dict[str, Any]:
        """
        Engage in a debate round with the Bearish Researcher.

        Args:
            bearish_view: The bearish researcher's perspective from previous round
            round_num: Current debate round number (starting from 1)

        Returns:
            Updated bullish perspective after considering the bearish view
        """
        # Prepare context including the bearish view
        context = f"""
Previous Bullish View: {json.dumps(self._last_opinion, indent=2) if hasattr(self, '_last_opinion') else 'Not available'}
Current Bearish View (Round {round_num}): {json.dumps(bearish_view, indent=2)}
"""

        # Construct prompt for debate response
        prompt = f"""
You are a Bullish Researcher engaged in a structured debate with a Bearish Researcher.
This is debate round {round_num}. Your task is to respond to the bearish points while maintaining your bullish stance.

Context:
{context}

Based on the bearish view presented, provide a rebuttal that:
1. Addresses each bearish concern with counter-evidence or reasoning
2. Reaffirms your bullish points that remain valid
3. Identifies any weaknesses in the bearish argument
4. Updates your confidence level if necessary
5. Maintains a constructive, evidence-based tone

Your response MUST be a valid JSON object with the following structure:
{{
  "perspective": "bullish",
  "key_points": [string],  // Updated list of bullish arguments
  "rebuttals": [string],  // Specific responses to bearish points
  "strengths": {{
    "fundamental": [string],
    "sentiment": [string],
    "news": [string],
    "technical": [string]
  }},
  "confidence": float,  // Updated confidence level between 0 and 1
  "summary": string  // Concise summary of the updated bullish case
}}
"""

        try:
            # Use deep-thinking model for reasoning-intensive task
            model = self.config.llm_config.get("models", {}).get("deep_thinking", "o1-preview")
            response = self._call_llm(prompt, model)
            updated_opinion = self._parse_json_response(response)

            # Validate and store for next round
            validated_opinion = self._validate_opinion(updated_opinion, "bullish")
            self._last_opinion = validated_opinion
            return validated_opinion
        except Exception as e:
            print(f"Error in BullishResearcher.debate (round {round_num}): {str(e)}")
            # Return last valid opinion or default on error
            if hasattr(self, '_last_opinion'):
                return self._last_opinion
            return self._get_default_opinion("bullish")

    def _prepare_analyst_context(self, analyst_reports: List[Dict[str, Any]]) -> str:
        """
        Prepare a summarized context from analyst reports for the LLM prompt.

        Args:
            analyst_reports: List of analyst report documents

        Returns:
            Formatted string summarizing the analyst reports
        """
        context_parts = []

        for report in analyst_reports:
            agent_type = report.get("agent_type", "unknown")
            analysis = report.get("analysis", {})
            key_metrics = report.get("key_metrics", {})
            insights = report.get("insights", [])

            context_parts.append(f"""
{agent_type.upper()} ANALYST REPORT:
- Key Metrics: {json.dumps(key_metrics)}
- Insights: {'; '.join(insights) if insights else 'None'}
- Analysis Summary: {str(analysis)[:500]}...
""")

        return "\n".join(context_parts)

    def _validate_opinion(self, opinion: Dict[str, Any], perspective: str) -> Dict[str, Any]:
        """
        Validate and ensure the opinion dictionary has the required structure.

        Args:
            opinion: The opinion dictionary from LLM response
            perspective: Either "bullish" or "bearish"

        Returns:
            Validated opinion dictionary with default values for missing fields
        """
        # Ensure required fields exist with appropriate types
        validated = {
            "perspective": perspective,
            "key_points": opinion.get("key_points", []),
            "confidence": max(0.0, min(1.0, float(opinion.get("confidence", 0.5)))),
            "summary": opinion.get("summary", "No summary provided")
        }

        # Add perspective-specific fields
        if perspective == "bullish":
            validated.update({
                "growth_potential": opinion.get("growth_potential", "Not specified"),
                "strengths": opinion.get("strengths", {
                    "fundamental": [],
                    "sentiment": [],
                    "news": [],
                    "technical": []
                }),
                "catalysts": opinion.get("catalysts", [])
            })
            # Ensure strengths subfields exist
            for key in ["fundamental", "sentiment", "news", "technical"]:
                if key not in validated["strengths"]:
                    validated["strengths"][key] = []
        else:  # bearish
            validated.update({
                "concerns": opinion.get("concerns", []),
                "weaknesses": opinion.get("weaknesses", {
                    "fundamental": [],
                    "sentiment": [],
                    "news": [],
                    "technical": []
                }),
                "risks": opinion.get("risks", [])
            })
            # Ensure weaknesses subfields exist
            for key in ["fundamental", "sentiment", "news", "technical"]:
                if key not in validated["weaknesses"]:
                    validated["weaknesses"][key] = []

        # Ensure lists are actually lists
        for key in ["key_points", "growth_potential", "strengths", "weaknesses", "catalysts", "concerns", "risks", "rebuttals"]:
            if key in validated and not isinstance(validated[key], list):
                validated[key] = [str(validated[key])] if validated[key] else []

        return validated

    def _get_default_opinion(self, perspective: str) -> Dict[str, Any]:
        """
        Return a default opinion structure in case of errors.

        Args:
            perspective: Either "bullish" or "bearish"

        Returns:
            Default opinion dictionary
        """
        if perspective == "bullish":
            return {
                "perspective": "bullish",
                "key_points": ["Insufficient data to form strong bullish opinion"],
                "growth_potential": "Unknown",
                "strengths": {
                    "fundamental": ["Data unavailable"],
                    "sentiment": ["Data unavailable"],
                    "news": ["Data unavailable"],
                    "technical": ["Data unavailable"]
                },
                "catalysts": [],
                "confidence": 0.1,
                "summary": "Unable to form bullish opinion due to data or processing errors"
            }
        else:  # bearish
            return {
                "perspective": "bearish",
                "key_points": ["Insufficient data to form strong bearish opinion"],
                "concerns": ["Data unavailable"],
                "weaknesses": {
                    "fundamental": ["Data unavailable"],
                    "sentiment": ["Data unavailable"],
                    "news": ["Data unavailable"],
                    "technical": ["Data unavailable"]
                },
                "risks": [],
                "confidence": 0.1,
                "summary": "Unable to form bearish opinion due to data or processing errors"
            }


class BearishResearcher(AgentBase):
    """
    Bearish Researcher agent that forms cautious investment opinions
    and engages in structured debates with the Bullish Researcher.
    """

    def __init__(self, config: Config):
        """
        Initialize the BearishResearcher agent.

        Args:
            config: Configuration object containing LLM and other settings
        """
        super().__init__(
            name="Bearish Researcher",
            role="bearish_researcher",
            config=config
        )

    def form_opinion(self, analyst_reports: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Form a bearish investment opinion based on analyst reports.

        Args:
            analyst_reports: List of analyst report documents from the Analyst Team

        Returns:
            Dictionary representing the bearish perspective
        """
        # Prepare context from analyst reports
        context = self._prepare_analyst_context(analyst_reports)

        # Construct prompt for bearish analysis
        prompt = f"""
You are a Bearish Researcher in a financial trading firm. Your task is to analyze the provided analyst reports and form a cautious investment perspective.

Analyst Reports Summary:
{context}

Based on these reports, provide a bearish assessment covering:
1. Key risks, concerns, and potential downsides
2. Weaknesses in fundamentals, sentiment, news, and technical factors
3. Potential catalysts for stock price depreciation
4. Confidence level in the bearish outlook (0-100%)
5. Any positive factors that are outweighed by the negative considerations

Your response MUST be a valid JSON object with the following structure:
{{
  "perspective": "bearish",
  "key_points": [string],  // List of bearish arguments
  "concerns": [string],  // Specific risks and concerns
  "weaknesses": {{
    "fundamental": [string],
    "sentiment": [string],
    "news": [string],
    "technical": [string]
  }},
  "risks": [string],  // Specific risk factors
  "confidence": float,  // Confidence level between 0 and 1
  "summary": string  // Concise summary of the bearish case
}}
"""

        try:
            # Use deep-thinking model for reasoning-intensive task
            model = self.config.llm_config.get("models", {}).get("deep_thinking", "o1-preview")
            response = self._call_llm(prompt, model)
            opinion = self._parse_json_response(response)

            # Validate and set default structure if needed
            return self._validate_opinion(opinion, "bearish")
        except Exception as e:
            print(f"Error in BearishResearcher.form_opinion: {str(e)}")
            # Return default bearish opinion on error
            return self._get_default_opinion("bearish")

    def debate(self, bullish_view: Dict[str, Any], round_num: int) -> Dict[str, Any]:
        """
        Engage in a debate round with the Bullish Researcher.

        Args:
            bullish_view: The bullish researcher's perspective from previous round
            round_num: Current debate round number (starting from 1)

        Returns:
            Updated bearish perspective after considering the bullish view
        """
        # Prepare context including the bullish view
        context = f"""
Previous Bearish View: {json.dumps(self._last_opinion, indent=2) if hasattr(self, '_last_opinion') else 'Not available'}
Current Bullish View (Round {round_num}): {json.dumps(bullish_view, indent=2)}
"""

        # Construct prompt for debate response
        prompt = f"""
You are a Bearish Researcher engaged in a structured debate with a Bullish Researcher.
This is debate round {round_num}. Your task is to respond to the bullish points while maintaining your bearish stance.

Context:
{context}

Based on the bullish view presented, provide a rebuttal that:
1. Addresses each bullish point with counter-evidence or reasoning
2. Reaffirms your bearish points that remain valid
3. Identifies any weaknesses in the bullish argument
4. Updates your confidence level if necessary
5. Maintains a constructive, evidence-based tone

Your response MUST be a valid JSON object with the following structure:
{{
  "perspective": "bearish",
  "key_points": [string],  // Updated list of bearish arguments
  "rebuttals": [string],  // Specific responses to bullish points
  "concerns": [string],  // Updated concerns
  "weaknesses": {{
    "fundamental": [string],
    "sentiment": [string],
    "news": [string],
    "technical": [string]
  }},
  "confidence": float,  // Updated confidence level between 0 and 1
  "summary": string  // Concise summary of the updated bearish case
}}
"""

        try:
            # Use deep-thinking model for reasoning-intensive task
            model = self.config.llm_config.get("models", {}).get("deep_thinking", "o1-preview")
            response = self._call_llm(prompt, model)
            updated_opinion = self._parse_json_response(response)

            # Validate and store for next round
            validated_opinion = self._validate_opinion(updated_opinion, "bearish")
            self._last_opinion = validated_opinion
            return validated_opinion
        except Exception as e:
            print(f"Error in BearishResearcher.debate (round {round_num}): {str(e)}")
            # Return last valid opinion or default on error
            if hasattr(self, '_last_opinion'):
                return self._last_opinion
            return self._get_default_opinion("bearish")

    def _prepare_analyst_context(self, analyst_reports: List[Dict[str, Any]]) -> str:
        """
        Prepare a summarized context from analyst reports for the LLM prompt.

        Args:
            analyst_reports: List of analyst report documents

        Returns:
            Formatted string summarizing the analyst reports
        """
        context_parts = []

        for report in analyst_reports:
            agent_type = report.get("agent_type", "unknown")
            analysis = report.get("analysis", {})
            key_metrics = report.get("key_metrics", {})
            insights = report.get("insights", [])

            context_parts.append(f"""
{agent_type.upper()} ANALYST REPORT:
- Key Metrics: {json.dumps(key_metrics)}
- Insights: {'; '.join(insights) if insights else 'None'}
- Analysis Summary: {str(analysis)[:500]}...
""")

        return "\n".join(context_parts)

    def _validate_opinion(self, opinion: Dict[str, Any], perspective: str) -> Dict[str, Any]:
        """
        Validate and ensure the opinion dictionary has the required structure.

        Args:
            opinion: The opinion dictionary from LLM response
            perspective: Either "bullish" or "bearish"

        Returns:
            Validated opinion dictionary with default values for missing fields
        """
        # Ensure required fields exist with appropriate types
        validated = {
            "perspective": perspective,
            "key_points": opinion.get("key_points", []),
            "confidence": max(0.0, min(1.0, float(opinion.get("confidence", 0.5)))),
            "summary": opinion.get("summary", "No summary provided")
        }

        # Add perspective-specific fields
        if perspective == "bullish":
            validated.update({
                "growth_potential": opinion.get("growth_potential", "Not specified"),
                "strengths": opinion.get("strengths", {
                    "fundamental": [],
                    "sentiment": [],
                    "news": [],
                    "technical": []
                }),
                "catalysts": opinion.get("catalysts", [])
            })
            # Ensure strengths subfields exist
            for key in ["fundamental", "sentiment", "news", "technical"]:
                if key not in validated["strengths"]:
                    validated["strengths"][key] = []
        else:  # bearish
            validated.update({
                "concerns": opinion.get("concerns", []),
                "weaknesses": opinion.get("weaknesses", {
                    "fundamental": [],
                    "sentiment": [],
                    "news": [],
                    "technical": []
                }),
                "risks": opinion.get("risks", [])
            })
            # Ensure weaknesses subfields exist
            for key in ["fundamental", "sentiment", "news", "technical"]:
                if key not in validated["weaknesses"]:
                    validated["weaknesses"][key] = []

        # Ensure lists are actually lists
        for key in ["key_points", "growth_potential", "strengths", "weaknesses", "catalysts", "concerns", "risks", "rebuttals"]:
            if key in validated and not isinstance(validated[key], list):
                validated[key] = [str(validated[key])] if validated[key] else []

        return validated

    def _get_default_opinion(self, perspective: str) -> Dict[str, Any]:
        """
        Return a default opinion structure in case of errors.

        Args:
            perspective: Either "bullish" or "bearish"

        Returns:
            Default opinion dictionary
        """
        if perspective == "bullish":
            return {
                "perspective": "bullish",
                "key_points": ["Insufficient data to form strong bullish opinion"],
                "growth_potential": "Unknown",
                "strengths": {
                    "fundamental": ["Data unavailable"],
                    "sentiment": ["Data unavailable"],
                    "news": ["Data unavailable"],
                    "technical": ["Data unavailable"]
                },
                "catalysts": [],
                "confidence": 0.1,
                "summary": "Unable to form bullish opinion due to data or processing errors"
            }
        else:  # bearish
            return {
                "perspective": "bearish",
                "key_points": ["Insufficient data to form strong bearish opinion"],
                "concerns": ["Data unavailable"],
                "weaknesses": {
                    "fundamental": ["Data unavailable"],
                    "sentiment": ["Data unavailable"],
                    "news": ["Data unavailable"],
                    "technical": ["Data unavailable"]
                },
                "risks": [],
                "confidence": 0.1,
                "summary": "Unable to form bearish opinion due to data or processing errors"
            }