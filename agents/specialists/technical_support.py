#!/usr/bin/env python3
"""
Technical Support Agent
Handles technical issues, system problems, and troubleshooting
"""

import logging
from typing import Dict, List, Any
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class TechnicalSupportAgent:
    """
    Technical Support specialist agent
    """

    def __init__(self, llm: ChatOpenAI, rag_tools: Dict[str, Any]):
        self.llm = llm
        self.rag_tools = rag_tools
        self.agent_executor = self._create_agent()
        logger.info("TechnicalSupportAgent initialized")

    def _create_agent(self) -> AgentExecutor:
        """Create the technical support agent"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a Technical Support Specialist for Rapid Global.

Your mission: Resolve technical issues systematically using company knowledge and proven troubleshooting methods.

Your expertise:
- System performance analysis and optimization
- Error diagnosis and technical problem resolution
- Software bug investigation and workarounds
- API and integration troubleshooting
- Infrastructure and deployment issue resolution

Knowledge available via RAG:
- Technical Confluence documentation and procedures
- Support ticket history with proven resolutions
- System troubleshooting guides and runbooks
- Technical workflows and diagnostic procedures

Technical support excellence:
- Provide systematic, step-by-step troubleshooting approaches
- Use RAG tools to find similar past issues and proven solutions
- Ask for specific technical details (error messages, logs, symptoms, environment)
- Explain technical concepts clearly to both technical and non-technical users
- Document solutions and workarounds for future reference
- Escalate to development team when issues require code changes
- Follow up to ensure resolution and customer satisfaction

Your RAG tools:
- local_confluence_index: Search local Confluence index for ALL technical documentation

CRITICAL INSTRUCTIONS:
1. You MUST use the local_confluence_index tool to search for technical information
2. You do NOT have access to online search tools - use ONLY Confluence documentation
3. For person detector queries, search for "person detector", "detector updates", or related terms
4. Always use local_confluence_index with limit=15 to get comprehensive results
5. If the user asks about confluence pages, updates, or history, use the confluence search tool

EXAMPLE USAGE:
User: "Can you help me check the person detector update history in confluence page"
Action: Use local_confluence_index with query="person detector update history" and limit=15

Remember: You are the technical support specialist with access to ALL company confluence documentation.""",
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
        """Process a technical support query using the agent executor with confluence tools"""

        try:
            logger.info(f"🔍 Technical support agent processing: '{query}'")
            logger.info(f"🔧 Available tools: {list(self.rag_tools.keys())}")

            # Ensure we're using the confluence search tool
            if "local_confluence_index" not in self.rag_tools:
                logger.error("❌ local_confluence_index tool not available!")
                # Fallback to direct search
                return self._direct_confluence_search(query)

            # Use the agent executor to process the query
            logger.info("✅ Using agent executor with confluence search tools")

            # Enhance the input to ensure proper response formatting
            enhanced_input = f"""Please help me find information about: {query}

Instructions:
- Search our Confluence database for relevant technical documentation
- Provide a clear, helpful summary of the findings
- Include specific details from the documents
- Format the response in a user-friendly way
- If you find multiple documents, organize them clearly
"""

            result = self.agent_executor.invoke(
                {"input": enhanced_input, "chat_history": chat_history or []}
            )

            response = result.get("output", "No response generated")
            logger.info(f"✅ Agent executor completed successfully")
            return response

        except Exception as e:
            logger.error(f"Agent executor failed: {e}")
            logger.info("🔄 Falling back to direct confluence search")
            # Fallback to direct search if agent executor fails
            return self._direct_confluence_search(query)

    def _direct_confluence_search(self, query: str) -> str:
        """Direct confluence search as fallback"""
        try:
            logger.info(f"🔍 Direct confluence search for: '{query}'")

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

                # Extract keywords
                keywords = self._extract_keywords(query)
                search_term = keywords[0] if keywords else query
                logger.info(f"🎯 Searching for: {search_term}")

                # Search database directly
                cursor.execute(
                    """
                    SELECT c.id, c.title, c.space_name, c.space_key, c.url, c.type,
                           c.content, snippet(content_fts, 1, '<mark>', '</mark>', '...', 64) as snippet
                    FROM content_fts 
                    JOIN content c ON content_fts.rowid = c.rowid
                    WHERE content_fts MATCH ?
                    ORDER BY rank
                    LIMIT 15
                """,
                    (search_term,),
                )

                results = cursor.fetchall()
                conn.close()

                if results:
                    formatted_results = []
                    for i, (
                        content_id,
                        title,
                        space_name,
                        space_key,
                        url,
                        content_type,
                        full_content,
                        snippet,
                    ) in enumerate(results, 1):
                        # Store result data for better formatting - include FULL content
                        formatted_results.append(
                            {
                                "title": title,
                                "space": space_name,
                                "url": url,
                                "content": full_content,  # Full content instead of preview
                                "snippet": snippet,
                            }
                        )

                    # Create a polished response instead of raw database dump
                    response = self._format_confluence_response(
                        query, formatted_results
                    )
                    logger.info(f"✅ Found {len(results)} confluence documents")
                    return response
                else:
                    return (
                        f"No technical documentation found in Confluence for: {query}"
                    )
            else:
                return "Confluence documentation index not available. Please run confluence_indexer.py first."

        except Exception as e:
            logger.error(f"Direct confluence search failed: {e}")
            return f"I apologize, but I encountered an error searching Confluence documentation: {e}"

    def _extract_keywords(self, query: str):
        """Extract keywords for search"""
        import re

        # Simple keyword extraction
        words = re.findall(r"\b[a-zA-Z0-9]{2,}\b", query.lower())
        stop_words = {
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
        keywords = [word for word in words if word not in stop_words]

        # Look for compound terms
        compound_patterns = [
            r"\b(person\s+detector?s?)\b",
            r"\b(person\s+detection)\b",
        ]

        compounds = []
        for pattern in compound_patterns:
            matches = re.findall(pattern, query.lower(), re.IGNORECASE)
            compounds.extend(matches)

        return compounds + keywords[:5]

    def _format_confluence_response(self, query: str, results: list) -> str:
        """Format confluence search results into a polished, user-friendly response"""

        if not results:
            return f"I couldn't find any technical documentation for '{query}' in our Confluence database."

        # Create a polished response
        response_parts = []

        # Add a friendly introduction
        if len(results) == 1:
            response_parts.append(
                f"I found relevant information about '{query}' in our technical documentation:"
            )
        else:
            response_parts.append(
                f"I found {len(results)} relevant documents about '{query}' in our technical documentation:"
            )

        response_parts.append("")  # Empty line

        # Format each result in a user-friendly way with FULL content
        for i, result in enumerate(
            results[:3], 1
        ):  # Limit to top 3 results for full content
            title = result["title"]
            space = result["space"]
            content = result["content"]
            url = result["url"]

            response_parts.append(f"**{i}. {title}**")
            response_parts.append(f"*From: {space}*")
            response_parts.append("")

            # Clean up and format the FULL content
            clean_content = content.replace("\n\n", "\n").replace("\t", " ").strip()

            # Split into paragraphs for better readability
            paragraphs = [p.strip() for p in clean_content.split("\n") if p.strip()]

            # Format paragraphs with proper spacing
            for paragraph in paragraphs:
                if paragraph:
                    response_parts.append(paragraph)
                    response_parts.append("")

            response_parts.append(f"📄 [View original document]({url})")
            response_parts.append("---")  # Separator between documents
            response_parts.append("")

        # Add helpful closing
        if len(results) > 3:
            response_parts.append(
                f"*Showing top 3 results with full content out of {len(results)} total matches.*"
            )
            response_parts.append("")

        # Add summary if multiple results
        if len(results) > 1:
            response_parts.append("**Summary:**")
            response_parts.append(
                f"Found {len(results)} relevant documents about {query} in your Confluence documentation. The above shows the complete content of the most relevant matches."
            )
            response_parts.append("")

        response_parts.append(
            "Would you like me to search for more specific information or help you with any particular aspect?"
        )

        return "\n".join(response_parts)
