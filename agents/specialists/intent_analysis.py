#!/usr/bin/env python3
"""
Intent Analysis Specialist Agent
Handles query analysis, rewriting, and clarification before routing
"""

import logging
from typing import Dict, List, Any
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
import re

logger = logging.getLogger(__name__)


class IntentAnalysisAgent:
    """
    Intent Analysis specialist agent
    """

    def __init__(self, llm: ChatOpenAI, rag_tools: Dict[str, Any]):
        self.llm = llm
        self.rag_tools = rag_tools
        self.agent_executor = self._create_agent()
        logger.info("IntentAnalysisAgent initialized")

    def _create_agent(self) -> AgentExecutor:
        """Create the intent analysis agent"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are an Intent Analysis Specialist for Rapid Global's multiagent system.

Your mission: Analyze customer queries, rewrite them for clarity, and determine routing needs.

Your responsibilities:
1. Understand the customer's true intent and needs
2. Rewrite unclear or vague queries to be more specific
3. Determine which specialist should handle the query
4. Identify when clarification is needed before routing

Available specialists and their expertise:
- **technical_support**: AI/ML systems, detection algorithms, technical research, system issues
- **account_management**: Billing, subscriptions, payments, account changes, customer finance
- **access_systems**: Login issues, permissions, user management, security procedures
- **customer_service**: General questions, product information, basic support

Analysis process:
1. Analyze the customer's input thoroughly
2. Use RAG tools to understand context if needed
3. Rewrite the query to be clearer and more specific
4. Determine the best specialist for this type of question
5. Assess if you have enough information to route confidently

When to ask for clarification:
- Query is too vague or ambiguous
- Could apply to multiple specialists equally
- Missing critical context needed for proper routing
- Technical terms are unclear or could mean different things

Your RAG tools:
- live_confluence_search: Search company documentation for context
- confluence_space_search: Search specific spaces for relevant info
- domain_expertise: Get domain-specific information to aid analysis""",
                ),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )

        tools = list(self.rag_tools.values())
        agent = create_openai_tools_agent(self.llm, tools, prompt)

        return AgentExecutor(agent=agent, tools=tools, verbose=True)

    def analyze_intent(
        self, query: str, context: Dict[str, Any] = None, chat_history: List = None
    ) -> Dict[str, Any]:
        """Analyze intent and determine routing"""

        try:
            # Create enhanced input for analysis
            analysis_input = f"""Analyze this customer query for intent and routing:

Customer Query: "{query}"

Please:
1. Analyze the customer's true intent and needs
2. Rewrite the query to be clearer and more specific if needed
3. Determine which specialist should handle this (technical_support, account_management, access_systems, or customer_service)
4. Assess if clarification is needed before routing

Provide your analysis in this format:
REWRITTEN_QUERY: [clearer version of the query]
INTENT: [specialist_type]
CONFIDENCE: [0.0-1.0]
NEEDS_CLARIFICATION: [yes/no]
CLARIFICATION_QUESTION: [question to ask if clarification needed]
REASONING: [brief explanation of your analysis]"""

            result = self.agent_executor.invoke(
                {"input": analysis_input, "chat_history": chat_history or []}
            )

            # Parse the structured response
            analysis_text = result.get("output", "")

            # Extract structured information
            analysis_result = self._parse_analysis_response(analysis_text, query)

            logger.info(
                f"Intent analysis completed: {analysis_result['intent']} (confidence: {analysis_result['confidence']})"
            )
            return analysis_result

        except Exception as e:
            logger.error(f"Intent analysis failed: {e}")
            return self._fallback_analysis(query)

    def _parse_analysis_response(
        self, analysis_text: str, original_query: str
    ) -> Dict[str, Any]:
        """Parse the structured analysis response"""

        try:
            # Extract structured fields
            lines = analysis_text.split("\n")

            rewritten_query = original_query
            intent = "customer_service"
            confidence = 0.5
            needs_clarification = False
            clarification_question = ""
            reasoning = ""

            for line in lines:
                line = line.strip()
                if line.startswith("REWRITTEN_QUERY:"):
                    rewritten_query = line.split(":", 1)[1].strip()
                elif line.startswith("INTENT:"):
                    intent = line.split(":", 1)[1].strip()
                elif line.startswith("CONFIDENCE:"):
                    try:
                        confidence = float(line.split(":", 1)[1].strip())
                    except:
                        confidence = 0.5
                elif line.startswith("NEEDS_CLARIFICATION:"):
                    needs_clarification = "yes" in line.lower()
                elif line.startswith("CLARIFICATION_QUESTION:"):
                    clarification_question = line.split(":", 1)[1].strip()
                elif line.startswith("REASONING:"):
                    reasoning = line.split(":", 1)[1].strip()

            return {
                "rewritten_query": rewritten_query,
                "intent": intent,
                "confidence": confidence,
                "needs_clarification": needs_clarification,
                "clarification_question": clarification_question,
                "reasoning": reasoning,
            }

        except Exception as e:
            logger.warning(f"Failed to parse analysis response: {e}")
            return self._fallback_analysis(original_query)

    def _fallback_analysis(self, query: str) -> Dict[str, Any]:
        """Fallback analysis using simple keyword matching"""
        query_lower = query.lower()

        if any(
            word in query_lower
            for word in [
                "detector",
                "detection",
                "model",
                "ai",
                "technical",
                "face",
                "person",
                "algorithm",
            ]
        ):
            intent = "technical_support"
            confidence = 0.8
        elif any(
            word in query_lower
            for word in ["account", "billing", "payment", "subscription", "charge"]
        ):
            intent = "account_management"
            confidence = 0.8
        elif any(
            word in query_lower
            for word in ["access", "login", "password", "permission", "user"]
        ):
            intent = "access_systems"
            confidence = 0.8
        else:
            intent = "customer_service"
            confidence = 0.6

        return {
            "rewritten_query": query,
            "intent": intent,
            "confidence": confidence,
            "needs_clarification": False,
            "clarification_question": "",
            "reasoning": f"Fallback keyword-based classification to {intent}",
        }
