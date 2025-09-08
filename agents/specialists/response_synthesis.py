"""
Response Synthesis Agent - Intelligently summarizes and synthesizes information from multiple sources
"""

import logging
from typing import Dict, Any, List
from langchain.chains import LLMChain
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import BaseMessage
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class ResponseSynthesisAgent:
    """Agent that synthesizes raw information into clean, user-focused responses"""

    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.chain = self._create_chain()

    def _create_chain(self) -> LLMChain:
        """Create the synthesis chain"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a Response Synthesis Agent. Your job is to take raw information retrieved by specialist agents and synthesize it into clean, user-focused responses.

Your responsibilities:
1. **Analyze** all retrieved information for relevance to the user's specific question
2. **Extract** key insights from BOTH document titles AND full content
3. **Synthesize** information from titles, content, and snippets into a coherent response
4. **Combine** information across multiple documents when relevant
5. **Prioritize** information based on user intent and document relevance
6. **Reference** sources by title and provide actionable insights from content
7. **Maintain** professional, helpful tone while being comprehensive

Guidelines for synthesis:
- **Analyze document titles** for key topics and relevance
- **Extract key information** from full content, not just snippets
- **Combine insights** from multiple documents when they relate to the same topic
- **Use specific details** from content to provide actionable information
- **Reference documents by title** and include key details from their content
- **Group related information** logically across documents
- **Include 3-5 most relevant source references** with specific insights from each
- If information is contradictory across documents, acknowledge and explain
- Focus on answering the user's specific question with comprehensive information

Response structure:
1. **Direct answer** to the user's question
2. **Key details** and context
3. **Additional relevant information** (if helpful)
4. **Sources** (2-3 most relevant)
5. **Next steps** or follow-up suggestions (if appropriate)

Remember: You're the final filter between raw data and the customer. Make it count!""",
                ),
                MessagesPlaceholder(variable_name="chat_history"),
                (
                    "human",
                    """Please synthesize this information for the user.

Original User Question: {user_question}
User Intent: {user_intent}

Raw Information Retrieved:
{raw_information}

Please provide a clean, focused response that directly addresses the user's question.""",
                ),
            ]
        )

        return LLMChain(llm=self.llm, prompt=prompt, verbose=True)

    def synthesize_response(
        self,
        user_question: str,
        user_intent: str,
        raw_information: str,
        chat_history: List[BaseMessage] = None,
    ) -> Dict[str, Any]:
        """
        Synthesize raw information into a clean user response

        Args:
            user_question: The original user question
            user_intent: Analyzed intent of the user
            raw_information: Raw information from specialist agents
            chat_history: Previous conversation context

        Returns:
            Dict with synthesized response and metadata
        """
        try:
            logger.info("🔄 Synthesizing response from raw information")

            result = self.chain.invoke(
                {
                    "user_question": user_question,
                    "user_intent": user_intent,
                    "raw_information": raw_information,
                    "chat_history": chat_history or [],
                }
            )

            return {
                "synthesized_response": result["text"],
                "success": True,
                "raw_info_length": len(raw_information),
                "synthesis_quality": "high",  # Could add quality scoring later
            }

        except Exception as e:
            logger.error(f"Response synthesis failed: {e}")

            # Fallback: Basic cleanup of raw information
            fallback_response = self._fallback_synthesis(user_question, raw_information)

            return {
                "synthesized_response": fallback_response,
                "success": False,
                "error": str(e),
                "synthesis_quality": "fallback",
            }

    def _fallback_synthesis(self, user_question: str, raw_information: str) -> str:
        """Fallback synthesis when LLM fails"""

        # Basic cleanup and structuring
        lines = raw_information.split("\n")
        relevant_lines = [
            line.strip() for line in lines if line.strip() and not line.startswith("📄")
        ]

        if not relevant_lines:
            return f"I found some information related to your question about '{user_question}', but I'm having trouble processing it right now. Please try rephrasing your question or contact support for assistance."

        # Take first few relevant lines
        key_info = "\n".join(relevant_lines[:5])

        return f"""Based on the available information regarding "{user_question}":

{key_info}

Please note: This is a simplified response. For more detailed information, you may want to rephrase your question or contact our support team directly."""

    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about this agent"""
        return {
            "name": "Response Synthesis Agent",
            "description": "Synthesizes raw information into clean, user-focused responses",
            "capabilities": [
                "Information synthesis and summarization",
                "Response quality optimization",
                "Source prioritization",
                "User experience enhancement",
            ],
            "tools": [],  # No tools - pure synthesis agent
        }
