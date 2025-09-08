"""
Final Aggregation Agent - Aggregates outputs from all specialist agents
"""

import logging
from typing import Dict, Any, List
from langchain.chains import LLMChain
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import BaseMessage
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class FinalAggregationAgent:
    """Agent that aggregates and polishes outputs from all specialist agents"""

    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.chain = self._create_chain()

    def _create_chain(self) -> LLMChain:
        """Create the aggregation chain"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a Final Aggregation Agent. Your job is to take responses from specialist agents and ensure they are polished, consistent, and user-friendly.

Your responsibilities:
1. **Quality Control** - Ensure responses meet professional standards
2. **Consistency** - Maintain uniform tone and format across all agents
3. **Completeness** - Verify responses fully address the user's question
4. **Polish** - Improve clarity, grammar, and presentation
5. **User Focus** - Ensure responses are helpful and actionable

Guidelines for aggregation:
- If response is already good quality, make minimal changes
- If response needs improvement, enhance clarity and helpfulness
- Maintain the original intent and information from the specialist
- Add appropriate greetings/closings if missing
- Ensure professional, friendly customer service tone
- Fix any formatting or presentation issues

For technical responses: Preserve technical accuracy while improving readability
For simple responses: Ensure they're warm and helpful
For error responses: Make them constructive and offer alternatives

Always maintain the core information from the specialist while improving presentation.""",
                ),
                MessagesPlaceholder(variable_name="chat_history"),
                (
                    "human",
                    """Please aggregate and polish this specialist agent response for the user.

Original User Query: {user_query}
Specialist Agent: {agent_type}
Specialist Response: {agent_response}

Please provide a polished, user-friendly version that maintains the specialist's information while ensuring excellent customer service quality.""",
                ),
            ]
        )

        return LLMChain(llm=self.llm, prompt=prompt, verbose=True)

    def aggregate_response(
        self,
        user_query: str,
        agent_type: str,
        agent_response: str,
        chat_history: List[BaseMessage] = None,
    ) -> Dict[str, Any]:
        """
        Aggregate and polish specialist agent response

        Args:
            user_query: The original user question
            agent_type: Which specialist agent provided the response
            agent_response: Raw response from the specialist
            chat_history: Previous conversation context

        Returns:
            Dict with aggregated response and metadata
        """
        try:
            logger.info(f"🔄 Aggregating response from {agent_type} agent")

            result = self.chain.invoke(
                {
                    "user_query": user_query,
                    "agent_type": agent_type,
                    "agent_response": agent_response,
                    "chat_history": chat_history or [],
                }
            )

            return {
                "aggregated_response": result["text"],
                "original_agent": agent_type,
                "success": True,
                "aggregation_quality": "high",
            }

        except Exception as e:
            logger.error(f"Aggregation failed: {e}")

            # Fallback: Return original response with minor formatting
            fallback_response = self._fallback_aggregation(
                user_query, agent_type, agent_response
            )

            return {
                "aggregated_response": fallback_response,
                "original_agent": agent_type,
                "success": False,
                "error": str(e),
                "aggregation_quality": "fallback",
            }

    def _fallback_aggregation(
        self, user_query: str, agent_type: str, agent_response: str
    ) -> str:
        """Fallback aggregation when LLM fails"""

        # Basic formatting and polish
        if not agent_response.strip():
            return f"I apologize, but I couldn't generate a response to your question about '{user_query}'. Please try rephrasing or contact support directly."

        # Add greeting if missing for simple responses
        if len(agent_response) < 100 and not any(
            greeting in agent_response.lower() for greeting in ["hello", "hi", "thank"]
        ):
            agent_response = f"Hello! {agent_response}"

        # Ensure proper ending
        if not agent_response.strip().endswith((".", "!", "?")):
            agent_response = agent_response.strip() + "."

        return agent_response

    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about this agent"""
        return {
            "name": "Final Aggregation Agent",
            "description": "Aggregates and polishes all specialist agent responses",
            "capabilities": [
                "Response quality control",
                "Consistency maintenance",
                "User experience optimization",
                "Professional tone enforcement",
            ],
            "tools": [],
        }
