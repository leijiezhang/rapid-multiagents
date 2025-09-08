#!/usr/bin/env python3
"""
Intent Classification System
Analyzes customer queries to determine intent and urgency
"""

import json
import logging
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class IntentClassifier:
    """
    Classifies customer queries into intents and urgency levels
    """

    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.prompt = self._create_classification_prompt()
        logger.info("IntentClassifier initialized")

    def _create_classification_prompt(self) -> ChatPromptTemplate:
        """Create the intent classification prompt"""
        return ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are an expert intent classifier for Rapid Global customer service.

Analyze customer queries and classify them accurately:

**Intent Categories:**
- general_inquiry: Basic questions, information requests, how-to questions
- technical_issue: System errors, performance problems, bugs, technical failures
- account_management: Billing, subscriptions, payments, account changes
- access_issue: Login problems, permissions, user access, authentication
- feature_request: New features, product improvements, enhancement requests
- complaint: Service dissatisfaction, problems, negative feedback
- emergency: Critical issues, system down, security breaches

**Urgency Levels:**
- low: General questions, non-urgent information requests
- medium: Standard support issues, normal business impact
- high: Problems affecting work or service functionality
- critical: System outages, security issues, data loss

**Analysis Guidelines:**
- Look for keywords that indicate specific domains
- Consider emotional tone and urgency indicators
- Identify if multiple domains might be involved
- Assess business impact and customer frustration level

Respond with ONLY a valid JSON object:
{
  "intent": "category_name",
  "urgency": "urgency_level", 
  "confidence": 0.85,
  "keywords": ["relevant", "keywords", "found"],
  "reasoning": "Brief explanation of classification decision",
  "potential_agents": ["primary_agent", "backup_agent"]
}""",
                ),
                ("human", "Classify this customer query: {input}"),
            ]
        )

    def classify(self, query: str) -> Dict[str, Any]:
        """Classify a customer query using simple keyword-based approach"""
        try:
            # Use simple, reliable keyword-based classification
            # This avoids JSON parsing issues with LLM responses
            intent_data = self._fallback_classification(query)

            logger.info(
                f"Intent classified: {intent_data['intent']} (confidence: {intent_data['confidence']})"
            )
            return intent_data

        except Exception as e:
            logger.error(f"Intent classification failed: {e}")
            return {
                "intent": "general_inquiry",
                "urgency": "medium",
                "confidence": 0.3,
                "keywords": [],
                "reasoning": f"Error: {e}",
                "potential_agents": ["customer_service"],
            }

    def _fallback_classification(self, query: str) -> Dict[str, Any]:
        """Fallback classification using simple keyword matching"""
        query_lower = query.lower()

        # Simple keyword-based classification
        if any(
            word in query_lower
            for word in ["error", "bug", "crash", "slow", "performance", "technical"]
        ):
            intent = "technical_issue"
            urgency = (
                "high"
                if any(word in query_lower for word in ["urgent", "critical", "down"])
                else "medium"
            )
        elif any(
            word in query_lower
            for word in ["billing", "payment", "subscription", "charge", "refund"]
        ):
            intent = "account_management"
            urgency = "medium"
        elif any(
            word in query_lower
            for word in ["login", "access", "permission", "password", "user"]
        ):
            intent = "access_issue"
            urgency = (
                "high"
                if "can't" in query_lower or "unable" in query_lower
                else "medium"
            )
        elif any(
            word in query_lower
            for word in ["angry", "frustrated", "terrible", "awful", "complaint"]
        ):
            intent = "complaint"
            urgency = "high"
        else:
            intent = "general_inquiry"
            urgency = "low"

        return {
            "intent": intent,
            "urgency": urgency,
            "confidence": 0.5,
            "keywords": query_lower.split()[:5],
            "reasoning": "Fallback keyword-based classification",
            "potential_agents": [self._map_intent_to_agent(intent)],
        }

    def _map_intent_to_agent(self, intent: str) -> str:
        """Map intent to primary agent"""
        mapping = {
            "technical_issue": "technical_support",
            "account_management": "account_management",
            "access_issue": "access_systems",
            "complaint": "customer_service",
            "emergency": "technical_support",
            "feature_request": "customer_service",
            "general_inquiry": "customer_service",
        }
        return mapping.get(intent, "customer_service")
