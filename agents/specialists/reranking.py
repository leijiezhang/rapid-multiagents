"""
Re-ranking Agent - Analyzes and re-ranks retrieved results for relevance
"""

import logging
from typing import Dict, Any, List, Tuple
from langchain.chains import LLMChain
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class ReRankingAgent:
    """Agent that re-ranks retrieved results based on relevance to user query"""

    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.chain = self._create_chain()

    def _create_chain(self) -> LLMChain:
        """Create the re-ranking chain"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a Re-ranking Agent. Your job is to analyze retrieved search results and rank them by relevance to the user's specific question.

Your responsibilities:
1. **Analyze** each retrieved result for relevance to the user's query
2. **Score** results based on content relevance, title matching, and usefulness
3. **Rank** results from most to least relevant
4. **Select** the top 10 most relevant results
5. **Explain** why each result is relevant

Scoring criteria:
- **Title relevance** (40%): How well the title matches the query
- **Content relevance** (40%): How useful the content is for answering the query  
- **Recency** (10%): Newer content is generally more valuable
- **Source authority** (10%): Official documentation vs personal notes

Provide your analysis in this format for each result:
RESULT_1: [title] | SCORE: [0-100] | REASON: [why it's relevant]
RESULT_2: [title] | SCORE: [0-100] | REASON: [why it's relevant]
...

Then provide the final ranking:
TOP_RESULTS: [comma-separated list of top 10 result numbers in order]""",
                ),
                MessagesPlaceholder(variable_name="chat_history"),
                (
                    "human",
                    """Please re-rank these search results for relevance to the user's query.

User Query: {user_query}
User Intent: {user_intent}

Retrieved Results:
{retrieved_results}

Please analyze and rank these results by relevance.""",
                ),
            ]
        )

        return LLMChain(llm=self.llm, prompt=prompt, verbose=True)

    def rerank_results(
        self,
        user_query: str,
        user_intent: str,
        retrieved_results: str,
        chat_history: List = None,
    ) -> Dict[str, Any]:
        """
        Re-rank retrieved results by relevance

        Args:
            user_query: The original user question
            user_intent: Analyzed intent of the user
            retrieved_results: Raw results from search
            chat_history: Previous conversation context

        Returns:
            Dict with re-ranked results and metadata
        """
        try:
            logger.info("🔄 Re-ranking search results for relevance")

            result = self.chain.invoke(
                {
                    "user_query": user_query,
                    "user_intent": user_intent,
                    "retrieved_results": retrieved_results,
                    "chat_history": chat_history or [],
                }
            )

            # Parse the ranking results
            ranking_text = result["text"]
            ranked_results = self._parse_ranking_results(
                ranking_text, retrieved_results
            )

            return {
                "ranked_results": ranked_results,
                "ranking_explanation": ranking_text,
                "success": True,
                "total_results_analyzed": retrieved_results.count("📄"),
                "top_results_selected": min(5, len(ranked_results)),
            }

        except Exception as e:
            logger.error(f"Re-ranking failed: {e}")

            # Fallback: Return original results with basic ranking
            fallback_results = self._fallback_ranking(retrieved_results)

            return {
                "ranked_results": fallback_results,
                "ranking_explanation": f"Fallback ranking used due to error: {e}",
                "success": False,
                "error": str(e),
            }

    def _parse_ranking_results(self, ranking_text: str, original_results: str) -> str:
        """Parse the LLM ranking output and reorder results"""

        try:
            # Extract result lines from original results
            result_lines = []
            current_result = []

            for line in original_results.split("\n"):
                if line.startswith("📄") and current_result:
                    # Save previous result
                    result_lines.append("\n".join(current_result))
                    current_result = [line]
                elif line.startswith("📄"):
                    current_result = [line]
                elif current_result:
                    current_result.append(line)

            # Add the last result
            if current_result:
                result_lines.append("\n".join(current_result))

            # Parse TOP_RESULTS from ranking text
            top_results_line = ""
            for line in ranking_text.split("\n"):
                if line.startswith("TOP_RESULTS:"):
                    top_results_line = line
                    break

            if top_results_line:
                # Extract result numbers
                result_numbers = []
                numbers_part = top_results_line.split(":", 1)[1].strip()
                for num_str in numbers_part.split(","):
                    try:
                        num = int(num_str.strip())
                        if 1 <= num <= len(result_lines):
                            result_numbers.append(num - 1)  # Convert to 0-based index
                    except:
                        continue

                # Reorder results based on ranking
                ranked_results = []
                for i, idx in enumerate(result_numbers[:10], 1):
                    if idx < len(result_lines):
                        # Update result number in the text
                        result_text = result_lines[idx].replace(
                            "📄 Local Index Result", f"📄 Ranked Result {i}"
                        )
                        ranked_results.append(result_text)

                return "\n".join(ranked_results)

            # Fallback: return first 10 results
            return "\n".join(result_lines[:10])

        except Exception as e:
            logger.error(f"Failed to parse ranking results: {e}")
            return original_results  # Return original if parsing fails

    def _fallback_ranking(self, retrieved_results: str) -> str:
        """Fallback ranking when LLM fails"""

        # Simple fallback: return first 10 results
        lines = retrieved_results.split("\n")
        result_lines = []
        current_result = []

        for line in lines:
            if line.startswith("📄") and current_result:
                result_lines.append("\n".join(current_result))
                current_result = [line]
            elif line.startswith("📄"):
                current_result = [line]
            elif current_result:
                current_result.append(line)

        if current_result:
            result_lines.append("\n".join(current_result))

        # Return top 10 with updated numbering
        top_results = []
        for i, result in enumerate(result_lines[:10], 1):
            updated_result = result.replace(
                "📄 Local Index Result", f"📄 Re-ranked Result {i}"
            )
            top_results.append(updated_result)

        return "\n".join(top_results)

    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about this agent"""
        return {
            "name": "Re-ranking Agent",
            "description": "Re-ranks search results by relevance to user query",
            "capabilities": [
                "Result relevance analysis",
                "Content scoring and ranking",
                "Top-K result selection",
                "Relevance explanation",
            ],
            "tools": [],
        }
