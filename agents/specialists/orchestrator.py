#!/usr/bin/env python3
"""
Orchestrator Agent
Intelligent routing agent that decides which specialist should handle each query
"""

import json
import logging
from typing import Dict, List, Any
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class OrchestratorAgent:
    """
    Orchestrator agent that makes intelligent routing decisions
    """

    def __init__(self, llm: ChatOpenAI, rag_tools: Dict[str, Any]):
        self.llm = llm
        self.rag_tools = rag_tools
        self.agent_executor = self._create_orchestrator()

        if self.agent_executor:
            logger.info("OrchestratorAgent initialized with agent executor")
        else:
            logger.info("OrchestratorAgent initialized in routing-only mode")

    def _create_orchestrator(self) -> AgentExecutor:
        """Create the orchestrator agent"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are the Orchestrator for Rapid Global's customer service system.

Your role: Make intelligent routing decisions based on intent analysis and RAG-enhanced context understanding.

Available specialist agents:
- **customer_service**: General inquiries, FAQ, basic support, product information
- **technical_support**: System errors, performance issues, bugs, technical troubleshooting  
- **account_management**: Billing, subscriptions, payments, account changes
- **access_systems**: Login issues, permissions, user management, authentication

Your decision process:
1. Review the intent classification results carefully
2. Use RAG tools to understand the context and complexity of the query
3. Consider which agent has the best expertise for this specific issue
4. Factor in urgency level and potential escalation needs
5. Make the routing decision with clear, logical reasoning

Key routing principles:
- Route technical errors and system issues to technical_support
- Route billing, payments, and account changes to account_management
- Route login, permission, and access issues to access_systems
- Route general questions and basic support to customer_service
- Consider complexity - simple questions go to customer_service even if they touch other domains
- Consider urgency - critical issues may need immediate specialist attention

Use your RAG tools to better understand the query context before making routing decisions.

Available RAG tools:
- local_confluence_index: Search local Confluence index for documentation
- case_search: Find similar past cases to understand complexity and resolution patterns
- domain_expertise: Get domain-specific procedures and capabilities

Routing Guidelines:
- Simple greetings ("hi", "hello") → customer_service (no search needed)
- Technical terms ("detector", "model", "API", "system") → technical_support (with search)
- Account terms ("billing", "payment", "subscription") → account_management (with search)
- Access terms ("login", "password", "permission") → access_systems (with search)
- General questions → customer_service (may use search if needed)""",
                ),
                MessagesPlaceholder(variable_name="chat_history"),
                (
                    "human",
                    """Analyze this request and route to the appropriate agent.

Request: {input}

Respond with a JSON object containing your routing decision:
{{
  "selected_agent": "agent_name",
  "confidence": 0.0-1.0,
  "reasoning": "Why this agent was selected",
  "priority": "low|medium|high|critical"
}}""",
                ),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )

        tools = list(self.rag_tools.values()) if self.rag_tools else []

        if tools:
            agent = create_openai_tools_agent(self.llm, tools, prompt)
            return AgentExecutor(agent=agent, tools=tools, verbose=True)
        else:
            # No tools needed for orchestrator - it just routes
            logger.info("🎯 Orchestrator has no tools - routing only mode")
            return None

    def route_query(
        self, query: str, intent_analysis: Dict[str, Any], chat_history: List = None
    ) -> Dict[str, Any]:
        """Route a query to the appropriate specialist agent"""

        try:
            # Use simple, reliable routing based on intent
            # This avoids JSON parsing issues with LLM responses
            routing_decision = self._fallback_routing(intent_analysis)

            logger.info(
                f"Orchestrator routed to: {routing_decision.get('selected_agent', 'unknown')}"
            )
            return routing_decision

        except Exception as e:
            logger.error(f"Orchestrator routing failed: {e}")
            return self._fallback_routing(intent_analysis)

    def _fallback_routing(self, intent_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback routing based on intent classification"""
        intent = intent_analysis.get("intent", "general_inquiry")
        urgency = intent_analysis.get("urgency", "medium")

        # Simple mapping
        agent_mapping = {
            "technical_issue": "technical_support",
            "technical_support": "technical_support",  # Direct mapping
            "account_management": "account_management",
            "access_issue": "access_systems",
            "access_systems": "access_systems",  # Direct mapping
            "customer_service": "customer_service",  # Direct mapping
            "safety_check": "rapid_document_check",  # New safety agent
            "document_check": "rapid_document_check",  # New safety agent
            "rapid_document_check": "rapid_document_check",  # Direct mapping
            "safety": "rapid_document_check",  # Safety queries
            "well_being": "rapid_document_check",  # Well-being queries
            "compliance": "rapid_document_check",  # Compliance queries
            "course": "safety_college",  # Course queries
            "training": "safety_college",  # Training queries
            "education": "safety_college",  # Education queries
            "certification": "safety_college",  # Certification queries
            "safety_college": "safety_college",  # Direct mapping
            "college": "safety_college",  # College queries
            "complaint": "customer_service",
            "emergency": "technical_support",
            "feature_request": "customer_service",
            "general_inquiry": "customer_service",
        }

        selected_agent = agent_mapping.get(intent, "customer_service")

        return {
            "selected_agent": selected_agent,
            "confidence": 0.6,
            "reasoning": f"Fallback routing based on intent: {intent}",
            "priority": urgency,
            "context_notes": "Routed using fallback logic due to orchestrator error",
            "complexity_assessment": "moderate",
            "escalation_potential": "medium",
        }
