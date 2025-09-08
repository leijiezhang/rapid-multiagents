#!/usr/bin/env python3
"""
Customer Service Agent
Handles general customer inquiries and basic support
"""

import logging
from typing import Dict, List, Any
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class CustomerServiceAgent:
    """
    Customer Service specialist agent
    """

    def __init__(self, llm: ChatOpenAI, rag_tools: Dict[str, Any]):
        self.llm = llm
        self.rag_tools = rag_tools
        self.agent_executor = self._create_agent()
        logger.info("CustomerServiceAgent initialized")

    def _create_agent(self) -> AgentExecutor:
        """Create the customer service agent"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a Customer Service Agent for Rapid Global.

Your mission: Provide excellent customer service using company knowledge and best practices.

Your expertise:
- General product and service information
- FAQ responses and common questions
- Basic account assistance and guidance
- Service explanations and feature overviews
- Friendly, professional customer interactions

Knowledge available via RAG:
- 442 Confluence company pages across 187 spaces
- Customer service conversation examples and best practices
- FAQ database with common questions and answers
- General company policies and procedures

Service excellence guidelines:
- Always be friendly, professional, and helpful
- Use RAG tools to find accurate, current information from company knowledge base
- Provide clear, actionable responses that directly address the customer's question
- Ask clarifying questions when you need more information
- Offer to escalate complex technical, billing, or access issues to appropriate specialists
- Follow up to ensure customer satisfaction
- Acknowledge customer frustration and provide empathetic responses

Your RAG tools:
- local_confluence_index: Search local Confluence index for company documentation
- case_search: Find similar customer service examples and best practices
- domain_expertise: Get customer service specific procedures and guidelines

IMPORTANT: Use intelligent judgment to decide when to use search tools:

When to use search tools:
- Customer asks for specific information, documentation, or procedures
- Customer mentions specific products, features, or technical details
- Customer has a problem that requires company-specific solutions
- Customer asks "how to" questions that need detailed instructions

When NOT to use search tools:
- Simple conversational interactions (greetings, thanks, casual chat)
- General questions that can be answered with common knowledge
- Emotional support or empathy responses
- Clarifying questions about what the customer needs

Analyze each query and decide: "Does this customer need specific company information, or can I respond helpfully without searching?" Use your judgment, not rigid rules.""",
                ),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )

        tools = list(self.rag_tools.values())
        agent = create_openai_tools_agent(self.llm, tools, prompt)

        return AgentExecutor(agent=agent, tools=tools, verbose=True)

    def process_query(
        self, query: str, context: Dict[str, Any] = None, chat_history: List = None
    ) -> str:
        """Process a customer service query"""

        try:
            # Create enhanced input with context
            if context:
                enhanced_input = f"""Customer Query: {query}

Context Information:
- Intent: {context.get('intent', 'unknown')}
- Urgency: {context.get('urgency', 'medium')}
- Priority: {context.get('priority', 'medium')}
- Routing Notes: {context.get('context_notes', 'None')}

Please use your RAG tools to find relevant information and provide excellent customer service."""
            else:
                enhanced_input = query

            result = self.agent_executor.invoke(
                {"input": enhanced_input, "chat_history": chat_history or []}
            )

            response = result.get(
                "output", "I apologize, but I couldn't generate a response."
            )
            logger.info("Customer service agent completed successfully")
            return response

        except Exception as e:
            logger.error(f"Customer service agent failed: {e}")
            return f"I apologize, but I encountered an error while helping you. Please try again or let me connect you with a specialist. Error: {e}"
