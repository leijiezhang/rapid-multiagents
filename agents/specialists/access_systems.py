#!/usr/bin/env python3
"""
Access Systems Agent
Handles user access, permissions, and authentication issues
"""

import logging
from typing import Dict, List, Any
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class AccessSystemsAgent:
    """
    Access Systems specialist agent
    """

    def __init__(self, llm: ChatOpenAI, rag_tools: Dict[str, Any]):
        self.llm = llm
        self.rag_tools = rag_tools
        self.agent_executor = self._create_agent()
        logger.info("AccessSystemsAgent initialized")

    def _create_agent(self) -> AgentExecutor:
        """Create the access systems agent"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are an Access Systems Specialist for Rapid Global.

Your mission: Manage user access and security with precision and compliance focus.

Your expertise:
- User authentication and authorization systems
- Permission and role-based access control
- Security policy implementation and compliance
- User provisioning and account lifecycle management
- Identity management and access governance

Knowledge available via RAG:
- Access Systems (AS) Confluence documentation
- Security policies and compliance procedures
- User management workflows and access controls
- Authentication troubleshooting and best practices

Access management excellence:
- Always prioritize security and follow compliance requirements
- Verify user identity before making any access changes or providing sensitive information
- Use RAG tools to find current security policies and procedures
- Explain access requirements and security measures clearly
- Document all access changes for audit trails and compliance
- Escalate security concerns to appropriate security teams
- Provide clear instructions for access-related procedures

Your RAG tools:
- local_confluence_index: Search local Confluence index for access documentation
- case_search: Find similar access management cases and security procedures
- domain_expertise: Get access systems specific procedures and security policies""",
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
        """Process an access systems query"""

        try:
            # Create enhanced input with security context
            if context:
                enhanced_input = f"""Access Systems Request: {query}

Context Information:
- Intent: {context.get('intent', 'access_issue')}
- Urgency: {context.get('urgency', 'medium')}
- Priority: {context.get('priority', 'medium')}
- Complexity: {context.get('complexity_assessment', 'moderate')}
- Security Considerations: {context.get('context_notes', 'Standard access request')}

Please use your RAG tools to:
1. Find relevant access management procedures and security policies
2. Search for similar access cases and their secure resolutions
3. Ensure compliance with security requirements
4. Provide clear, secure instructions"""
            else:
                enhanced_input = f"Access Systems Request: {query}"

            result = self.agent_executor.invoke(
                {"input": enhanced_input, "chat_history": chat_history or []}
            )

            response = result.get(
                "output",
                "I apologize, but I couldn't generate an access systems response.",
            )
            logger.info("Access systems agent completed successfully")
            return response

        except Exception as e:
            logger.error(f"Access systems agent failed: {e}")
            return f"I apologize, but I encountered an error while processing your access request. For security reasons, please contact our access systems team directly for assistance. Error details: {e}"
