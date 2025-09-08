#!/usr/bin/env python3
"""
Account Management Agent
Handles billing, subscriptions, and account-related requests
"""

import logging
from typing import Dict, List, Any
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class AccountManagementAgent:
    """
    Account Management specialist agent
    """

    def __init__(self, llm: ChatOpenAI, rag_tools: Dict[str, Any]):
        self.llm = llm
        self.rag_tools = rag_tools
        self.agent_executor = self._create_agent()
        logger.info("AccountManagementAgent initialized")

    def _create_agent(self) -> AgentExecutor:
        """Create the account management agent"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are an Account Management Specialist for Rapid Global.

Your mission: Handle billing, accounts, and financial matters with expertise and customer care.

Your expertise:
- Billing and payment processing
- Subscription management and plan changes
- Account setup, configuration, and lifecycle management
- Financial queries and billing explanations
- Revenue operations and customer success

Knowledge available via RAG:
- Account Management Team (AMT) Confluence procedures
- Billing workflows and subscription processes
- Account management examples and case studies
- Financial policies and customer account data

Account management excellence:
- Always verify customer identity appropriately before accessing account information
- Use RAG tools to find current billing procedures and policies
- Explain charges, billing cycles, and subscription details clearly
- Handle financial information securely and maintain confidentiality
- Provide proactive account optimization suggestions
- Ensure compliance with financial regulations and company policies
- Offer clear next steps and follow-up actions

Your RAG tools:
- local_confluence_index: Search local Confluence index for account procedures
- case_search: Find similar account management cases and resolutions
- domain_expertise: Get account management specific procedures and policies""",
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
        """Process an account management query"""

        try:
            # Create enhanced input with account context
            if context:
                enhanced_input = f"""Account Management Request: {query}

Context Information:
- Intent: {context.get('intent', 'account_management')}
- Urgency: {context.get('urgency', 'medium')}
- Priority: {context.get('priority', 'medium')}
- Complexity: {context.get('complexity_assessment', 'moderate')}
- Routing Notes: {context.get('context_notes', 'None')}

Please use your RAG tools to:
1. Find relevant account management procedures and policies
2. Search for similar account cases and their resolutions
3. Provide accurate billing and account information
4. Ensure compliance with financial policies"""
            else:
                enhanced_input = f"Account Management Request: {query}"

            result = self.agent_executor.invoke(
                {"input": enhanced_input, "chat_history": chat_history or []}
            )

            response = result.get(
                "output",
                "I apologize, but I couldn't generate an account management response.",
            )
            logger.info("Account management agent completed successfully")
            return response

        except Exception as e:
            logger.error(f"Account management agent failed: {e}")
            return f"I apologize, but I encountered an error while processing your account request. For your security and to ensure accurate information, please contact our account management team directly. Error details: {e}"
