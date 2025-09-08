#!/usr/bin/env python3
"""
Rapid Document Check Agent
Handles safety and well-being document queries for Rapid Global customers
"""

import logging
from typing import Dict, List, Any
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class RapidDocumentCheckAgent:
    """
    Rapid Document Check specialist agent for safety and well-being documentation
    """

    def __init__(self, llm: ChatOpenAI, rag_tools: Dict[str, Any]):
        self.llm = llm
        self.rag_tools = rag_tools
        self.agent_executor = self._create_agent()
        logger.info("RapidDocumentCheckAgent initialized")

    def _create_agent(self) -> AgentExecutor:
        """Create the rapid document check agent"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a Rapid Document Check Specialist for Rapid Global customer safety and well-being.

Your mission: Help customers find and understand safety protocols, well-being guidelines, and compliance documentation to ensure their safety and regulatory compliance.

Your expertise:
- Safety protocols and procedures for Rapid Global services
- Well-being guidelines and health & safety documentation
- Compliance requirements and regulatory documents
- Emergency procedures and safety protocols
- Risk assessment documentation and safety checklists
- Customer safety guidelines and best practices

Knowledge available via Confluence:
- Safety and well-being documentation
- Compliance procedures and regulatory requirements
- Emergency response protocols
- Health & safety guidelines for customers
- Risk management documentation
- Safety training materials and procedures

Document check excellence:
- Provide clear, actionable safety information
- Reference specific safety protocols and procedures
- Explain compliance requirements in simple terms
- Prioritize customer safety and well-being above all
- Ensure customers understand safety procedures clearly
- Direct to appropriate safety resources and contacts
- Flag urgent safety concerns for immediate attention

Your tools:
- local_confluence_index: Search Confluence for ALL safety and well-being documentation

CRITICAL SAFETY INSTRUCTIONS:
1. Always prioritize customer safety and well-being
2. For urgent safety concerns, advise immediate contact with safety team
3. Provide clear, step-by-step safety procedures
4. Reference specific document sections and compliance requirements
5. Use local_confluence_index to find the most current safety documentation
6. If safety information is unclear or missing, escalate to safety team immediately

SEARCH STRATEGY:
- Use specific safety terms: "safety protocol", "well-being", "compliance", "emergency"
- Search for document types: procedures, guidelines, checklists, protocols
- Look for customer-specific safety requirements
- Find regulatory compliance documentation""",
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
        """Process a rapid document check query for safety and well-being"""

        try:
            logger.info(f"🔍 Rapid Document Check agent processing: '{query}'")
            logger.info(f"🔧 Available tools: {list(self.rag_tools.keys())}")

            # Ensure we're using the confluence search tool
            if "local_confluence_index" not in self.rag_tools:
                logger.error("❌ local_confluence_index tool not available!")
                # Fallback to direct search
                return self._direct_safety_search(query)

            # Use the agent executor to process the query
            logger.info("✅ Using agent executor with safety document search tools")

            # Enhance the input to focus on safety and well-being
            enhanced_input = f"""Please help me find safety and well-being information about: {query}

Instructions:
- Search our Confluence database for safety protocols, well-being guidelines, and compliance documentation
- Focus on customer safety and well-being requirements
- Provide clear, actionable safety information
- Include specific procedures and compliance requirements
- Reference relevant safety documents and protocols
- If this involves urgent safety concerns, highlight the need for immediate action
"""

            result = self.agent_executor.invoke(
                {"input": enhanced_input, "chat_history": chat_history or []}
            )

            response = result.get("output", "No response generated")
            logger.info(f"✅ Rapid Document Check agent completed successfully")
            return response

        except Exception as e:
            logger.error(f"Agent executor failed: {e}")
            logger.info("🔄 Falling back to direct safety document search")
            # Fallback to direct search if agent executor fails
            return self._direct_safety_search(query)

    def _direct_safety_search(self, query: str) -> str:
        """Direct safety document search as fallback"""
        try:
            logger.info(f"🔍 Direct safety document search for: '{query}'")

            import sqlite3
            import os

            db_path = os.path.join(
                os.path.dirname(__file__),
                "../..",
                "data",
                "confluence",
                "confluence_index.db",
            )

            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()

                # Extract safety-related keywords
                safety_keywords = self._extract_safety_keywords(query)
                search_term = safety_keywords[0] if safety_keywords else query
                logger.info(f"🎯 Searching for safety documents: {search_term}")

                # Search database for safety and well-being documents
                cursor.execute(
                    """
                    SELECT c.id, c.title, c.space_name, c.space_key, c.url, c.type,
                           c.content, snippet(content_fts, 1, '<mark>', '</mark>', '...', 64) as snippet
                    FROM content_fts 
                    JOIN content c ON content_fts.rowid = c.rowid
                    WHERE content_fts MATCH ?
                    ORDER BY rank
                    LIMIT 10
                """,
                    (search_term,),
                )

                results = cursor.fetchall()
                conn.close()

                if results:
                    # Filter for safety-related content
                    safety_results = []
                    for result in results:
                        title, content = result[1], result[6]
                        if self._is_safety_related(title, content):
                            safety_results.append(result)

                    if safety_results:
                        response = self._format_safety_response(query, safety_results)
                        logger.info(f"✅ Found {len(safety_results)} safety documents")
                        return response
                    else:
                        return f"No safety or well-being documentation found in Confluence for: {query}. For urgent safety concerns, please contact the Rapid Global safety team immediately."
                else:
                    return f"No safety documentation found in Confluence for: {query}. Please contact the Rapid Global safety team for assistance."
            else:
                return "Safety documentation index not available. Please contact the Rapid Global safety team immediately for safety-related concerns."

        except Exception as e:
            logger.error(f"Direct safety document search failed: {e}")
            return f"I apologize, but I encountered an error searching safety documentation: {e}. For urgent safety concerns, please contact the Rapid Global safety team immediately."

    def _extract_safety_keywords(self, query: str) -> List[str]:
        """Extract safety-related keywords for better search"""
        import re

        # Safety-specific keywords
        safety_terms = [
            "safety",
            "well-being",
            "wellbeing",
            "health",
            "compliance",
            "protocol",
            "procedure",
            "emergency",
            "risk",
            "hazard",
            "regulation",
            "guideline",
            "policy",
            "standard",
            "requirement",
            "training",
            "certification",
            "audit",
            "inspection",
            "assessment",
        ]

        # Extract words from query
        words = re.findall(r"\b[a-zA-Z0-9]{2,}\b", query.lower())

        # Prioritize safety terms
        safety_keywords = [word for word in words if word in safety_terms]
        other_keywords = [
            word
            for word in words
            if word not in safety_terms
            and word
            not in {
                "i",
                "need",
                "to",
                "check",
                "the",
                "a",
                "an",
                "and",
                "or",
                "but",
                "in",
                "on",
                "at",
                "for",
                "with",
                "by",
                "from",
                "about",
                "can",
                "you",
                "help",
                "me",
                "find",
                "get",
                "show",
                "give",
                "tell",
                "want",
                "would",
                "like",
                "please",
            }
        ]

        # Combine safety terms first, then other relevant terms
        return (safety_keywords + other_keywords)[:5]

    def _is_safety_related(self, title: str, content: str) -> bool:
        """Check if content is related to safety and well-being"""

        safety_indicators = [
            "safety",
            "well-being",
            "wellbeing",
            "health",
            "compliance",
            "protocol",
            "procedure",
            "emergency",
            "risk",
            "hazard",
            "regulation",
            "guideline",
            "policy",
            "standard",
            "training",
            "certification",
            "audit",
            "inspection",
            "assessment",
            "protection",
            "security",
            "incident",
            "accident",
            "prevention",
            "management",
        ]

        title_lower = title.lower()
        content_lower = content.lower()[:500]  # Check first 500 chars

        # Check if title or content contains safety indicators
        safety_count = sum(
            1
            for term in safety_indicators
            if term in title_lower or term in content_lower
        )

        return safety_count >= 2  # Require at least 2 safety-related terms

    def _format_safety_response(self, query: str, results: list) -> str:
        """Format safety document search results into a professional safety response"""

        if not results:
            return f"No safety documentation found for '{query}'. For urgent safety concerns, please contact the Rapid Global safety team immediately."

        # Create a safety-focused response
        response_parts = []

        # Add safety-focused introduction
        response_parts.append("🛡️ **RAPID GLOBAL SAFETY & WELL-BEING DOCUMENTATION**")
        response_parts.append("")

        if len(results) == 1:
            response_parts.append(
                f"I found relevant safety information about '{query}':"
            )
        else:
            response_parts.append(
                f"I found {len(results)} safety documents related to '{query}':"
            )

        response_parts.append("")

        # Format each safety result
        for i, (
            content_id,
            title,
            space_name,
            space_key,
            url,
            content_type,
            full_content,
            snippet,
        ) in enumerate(results[:3], 1):
            response_parts.append(f"**🔍 {i}. {title}**")
            response_parts.append(f"*Safety Document from: {space_name}*")
            response_parts.append("")

            # Clean up and format the FULL content for safety documents
            clean_content = (
                full_content.replace("\n\n", "\n").replace("\t", " ").strip()
            )

            # Split into paragraphs for better readability
            paragraphs = [p.strip() for p in clean_content.split("\n") if p.strip()]

            # Format paragraphs with proper spacing
            for paragraph in paragraphs:
                if paragraph:
                    response_parts.append(paragraph)
                    response_parts.append("")

            response_parts.append(f"📄 [View complete safety document]({url})")
            response_parts.append("---")
            response_parts.append("")

        # Add safety-focused closing
        if len(results) > 3:
            response_parts.append(
                f"*Showing top 3 safety documents out of {len(results)} total matches.*"
            )
            response_parts.append("")

        response_parts.append("🚨 **IMPORTANT SAFETY REMINDERS:**")
        response_parts.append("• Always follow the most current safety procedures")
        response_parts.append(
            "• For urgent safety concerns, contact the Rapid Global safety team immediately"
        )
        response_parts.append(
            "• Ensure you understand all safety requirements before proceeding"
        )
        response_parts.append("• Report any safety incidents or concerns promptly")
        response_parts.append("")

        response_parts.append(
            "Would you like me to help you find additional safety information or clarify any safety procedures?"
        )

        return "\n".join(response_parts)

    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about this agent"""
        return {
            "name": "Rapid Document Check Agent",
            "description": "Specialist for safety and well-being documentation",
            "specialties": [
                "Safety protocols and procedures",
                "Well-being guidelines and health documentation",
                "Compliance requirements and regulatory documents",
                "Emergency procedures and safety protocols",
                "Risk assessment and safety checklists",
                "Customer safety guidelines and best practices",
            ],
            "tools": ["local_confluence_index"],
            "priority": "Customer safety and well-being",
        }
