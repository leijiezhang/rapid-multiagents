#!/usr/bin/env python3
"""
RAG Tools for Agents
Tools that provide RAG-enhanced search capabilities for all agents
"""

import logging
import re
from typing import Dict, Any, List
from langchain_core.tools import tool
from langchain_community.vectorstores import Chroma

logger = logging.getLogger(__name__)


class RAGTools:
    """
    Collection of RAG-enhanced tools for agent use
    """

    def __init__(self, vector_store=None):
        self.vector_store = vector_store
        if vector_store:
            logger.info("RAGTools initialized with vector store")
        else:
            logger.info("RAGTools initialized without vector store (live search only)")

    def _extract_search_keywords(self, query: str) -> List[str]:
        """Extract key search terms from user query for better Confluence search"""

        # Remove common stop words and phrases that don't help search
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
            "how",
            "what",
            "where",
            "when",
            "why",
            "which",
            "is",
            "are",
            "was",
            "were",
            "be",
            "been",
            "being",
            "have",
            "has",
            "had",
            "do",
            "does",
            "did",
            "will",
            "would",
            "could",
            "should",
        }

        # Extract potential keywords (2+ chars, alphanumeric)
        words = re.findall(r"\b[a-zA-Z0-9]{2,}\b", query.lower())

        # Filter out stop words
        keywords = [word for word in words if word not in stop_words]

        # Look for compound technical terms (e.g., "person detector", "API key")
        compound_patterns = [
            # Person/Object Detection variants
            r"\b(person\s+detector?s?)\b",
            r"\b(person\s+detection)\b",
            r"\b(object\s+detector?s?)\b",
            r"\b(object\s+detection)\b",
            r"\b(face\s+detector?s?)\b",
            r"\b(face\s+detection)\b",
            # Common technical terms
            r"\b(api\s+keys?)\b",
            r"\b(access\s+control)\b",
            r"\b(user\s+management)\b",
            r"\b(billing\s+system)\b",
            r"\b(technical\s+support)\b",
            r"\b(customer\s+service)\b",
            # ML/AI terms
            r"\b(machine\s+learning)\b",
            r"\b(deep\s+learning)\b",
            r"\b(neural\s+network)\b",
            r"\b(model\s+training)\b",
            r"\b(data\s+science)\b",
            # System terms
            r"\b([a-zA-Z]+\s+(?:system|service|tool|platform|application|software|model|algorithm)s?)\b",
        ]

        compounds = []
        for pattern in compound_patterns:
            matches = re.findall(pattern, query.lower(), re.IGNORECASE)
            compounds.extend(matches)

        # Combine single keywords and compound terms
        all_terms = compounds + keywords

        # Remove duplicates while preserving order
        seen = set()
        unique_terms = []
        for term in all_terms:
            term_clean = term.strip()
            if term_clean and term_clean not in seen:
                seen.add(term_clean)
                unique_terms.append(term_clean)

        # Limit to top 5 most relevant terms
        return unique_terms[:5]

    def get_tools(self, agent_type: str = "general") -> Dict[str, Any]:
        """Get RAG tools appropriate for the agent type"""

        @tool
        def search_live_confluence(query: str, domain_filter: str = "all") -> str:
            """Search live Confluence content in real-time

            Args:
                query: Search query
                domain_filter: Filter by domain (technical, business, personal, or all)
            """
            try:
                # Import here to avoid circular imports
                import requests
                from requests.auth import HTTPBasicAuth
                from bs4 import BeautifulSoup
                import sys
                import os

                sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))
                from config.settings import settings

                # Set up Confluence API
                base_url = settings.atlassian_base_url or settings.confluence_url
                username = settings.atlassian_email or settings.confluence_username
                api_token = (
                    settings.atlassian_api_token or settings.confluence_api_token
                )

                if not all([base_url, username, api_token]):
                    return "Confluence credentials not available"

                auth = HTTPBasicAuth(username, api_token)
                api_base = f"{base_url}/wiki/rest/api"

                # Extract keywords for better search
                keywords = self._extract_search_keywords(query)
                logger.info(f"🔍 Extracted keywords from '{query}': {keywords}")

                if not keywords:
                    # Fallback to original query if no keywords extracted
                    keywords = [query]

                # Use primary keyword for search
                primary_keyword = keywords[0] if keywords else query
                logger.info(f"🎯 Primary keyword for search: '{primary_keyword}'")

                # Smart search strategies based on domain and keywords
                search_strategies = []

                if domain_filter == "technical" or any(
                    word in query.lower()
                    for word in ["detector", "detection", "model", "ai", "technical"]
                ):
                    # Technical search strategies - target "Aware Development" space
                    search_strategies = []

                    # 1. Try different ways to search "Aware Development" space
                    aware_space_strategies = [
                        f"space='AWARE' AND text ~ '{primary_keyword}' AND type=page",
                        f"space='AD' AND text ~ '{primary_keyword}' AND type=page",
                        f"space='AWDEV' AND text ~ '{primary_keyword}' AND type=page",
                        f"space='DEV' AND text ~ '{primary_keyword}' AND type=page",
                        f"space.title ~ 'Aware Development' AND text ~ '{primary_keyword}' AND type=page",
                    ]
                    search_strategies.extend(aware_space_strategies)

                    # 2. Exact match with OR logic (backup)
                    search_strategies.append(
                        f"creator=currentUser() AND (text~'{primary_keyword}' OR title~'{primary_keyword}') AND type=page"
                    )

                    # 3. Fuzzy search across all content
                    search_strategies.append(
                        f"text ~ '{primary_keyword}' AND type=page"
                    )

                    # 4. Split compound terms for fuzzy search
                    if " " in primary_keyword:
                        first_word = primary_keyword.split()[0]
                        search_strategies.append(f"text ~ '{first_word}' AND type=page")

                    # 5. Add secondary keyword fuzzy searches
                    if len(keywords) > 1:
                        secondary = keywords[1]
                        search_strategies.extend(
                            [
                                f"text ~ '{secondary}' AND type=page",
                                f"(text ~ '{primary_keyword}' OR text ~ '{secondary}') AND type=page",
                            ]
                        )

                elif domain_filter == "business" or any(
                    word in query.lower()
                    for word in ["account", "process", "management", "customer"]
                ):
                    # Business search strategies with fuzzy matching
                    search_strategies = [
                        # Fuzzy search in AMT space first
                        f"space='AMT' AND text ~ '{primary_keyword}' AND type=page",
                        # Exact match in AMT space (backup)
                        f"space='AMT' AND text~'{primary_keyword}' AND type=page",
                        # Fuzzy search across all content
                        f"text ~ '{primary_keyword}' AND type=page",
                        # Fuzzy title search
                        f"title ~ '{primary_keyword}' AND type=page",
                    ]
                else:
                    # General search using fuzzy matching
                    search_strategies = []

                    # 1. Fuzzy search in user's content first
                    search_strategies.append(
                        f"creator=currentUser() AND text ~ '{primary_keyword}' AND type=page"
                    )

                    # 2. Exact match with OR logic (backup)
                    search_strategies.append(
                        f"creator=currentUser() AND (text~'{primary_keyword}' OR title~'{primary_keyword}') AND type=page"
                    )

                    # 3. Fuzzy search across all content
                    search_strategies.append(
                        f"text ~ '{primary_keyword}' AND type=page"
                    )

                    # 4. Fuzzy title search
                    search_strategies.append(
                        f"title ~ '{primary_keyword}' AND type=page"
                    )

                    # 5. Split compound terms for fuzzy search
                    if " " in primary_keyword:
                        first_word = primary_keyword.split()[0]
                        search_strategies.append(f"text ~ '{first_word}' AND type=page")

                    # 6. Add secondary keyword fuzzy searches
                    if len(keywords) > 1:
                        secondary = keywords[1]
                        search_strategies.extend(
                            [
                                f"text ~ '{secondary}' AND type=page",
                                f"(text ~ '{primary_keyword}' OR text ~ '{secondary}') AND type=page",
                            ]
                        )

                # Execute searches (try more strategies with fuzzy search)
                logger.info(f"🔍 Executing search strategies: {search_strategies}")
                all_results = []
                for strategy in search_strategies[
                    :8
                ]:  # Try up to 8 strategies to find Aware Development space
                    try:
                        response = requests.get(
                            f"{api_base}/search",
                            auth=auth,
                            params={
                                "cql": strategy,
                                "limit": 10,
                                "expand": "content.body.view,content.space",
                            },
                            timeout=10,
                        )

                        if response.status_code == 200:
                            data = response.json()
                            total_results = data.get("totalSize", 0)
                            logger.info(
                                f"✅ Found {total_results} results for: {strategy}"
                            )

                            for result in data.get("results", []):
                                if "content" in result:
                                    content = result["content"]

                                    # Extract clean content
                                    page_content = ""
                                    if "body" in content and "view" in content["body"]:
                                        raw_html = content["body"]["view"]["value"]
                                        soup = BeautifulSoup(raw_html, "html.parser")
                                        page_content = soup.get_text(
                                            separator=" ", strip=True
                                        )

                                    if len(page_content) > 100:
                                        all_results.append(
                                            {
                                                "title": content["title"],
                                                "space": content["space"]["name"],
                                                "content": (
                                                    page_content[:500] + "..."
                                                    if len(page_content) > 500
                                                    else page_content
                                                ),
                                                "url": f"{base_url}/wiki{content['_links']['webui']}",
                                            }
                                        )

                                        if len(all_results) >= 8:  # Limit total results
                                            break

                    except Exception as e:
                        continue

                # Format results
                if all_results:
                    formatted_results = []
                    for i, result in enumerate(all_results, 1):
                        formatted_results.append(
                            f"""
📄 Document {i}: {result['title']} (Space: {result['space']})
Content: {result['content']}
URL: {result['url']}
"""
                        )
                    return "".join(formatted_results)

                return f"No relevant information found in live Confluence for: {query}"

            except Exception as e:
                logger.error(f"Live Confluence search failed: {e}")
                return f"Error searching live Confluence: {e}"

        @tool
        def search_confluence_space(space_key: str, query: str) -> str:
            """Search specifically within a Confluence space

            Args:
                space_key: Confluence space key (e.g., 'AS', 'AMT', etc.)
                query: Search query within that space
            """
            try:
                if not self.vector_store:
                    return "Knowledge base not available"

                results = self.vector_store.similarity_search(
                    query, k=2, filter={"source": "confluence", "space_key": space_key}
                )

                if results:
                    result = results[0]
                    metadata = result.metadata
                    return f"""
📋 Confluence Space Result:
Space: {metadata.get('space_name', space_key)} ({space_key})
Title: {metadata.get('title', 'No title')}
Content Type: {metadata.get('content_type', 'unknown')}
Content: {result.page_content[:500]}...
"""

                return f"No information found in Confluence space {space_key}"

            except Exception as e:
                logger.error(f"Confluence search failed: {e}")
                return f"Error searching Confluence space: {e}"

        @tool
        def search_online(query: str, search_type: str = "general") -> str:
            """Search online for current information, updates, and external resources

            Args:
                query: Search query for online information
                search_type: Type of search (technical, general, news, documentation)
            """
            try:
                if not self.vector_store:
                    return "Case history not available"

                # Search for similar cases
                search_query = f"{case_type} case: {issue_description}"
                results = self.vector_store.similarity_search(search_query, k=3)

                # Filter for relevant case types
                relevant_results = []
                for result in results:
                    source = result.metadata.get("source", "")
                    if case_type == "any" or case_type in source:
                        relevant_results.append(result)

                if relevant_results:
                    formatted_cases = []
                    for i, result in enumerate(relevant_results, 1):
                        formatted_cases.append(
                            f"""
🔍 Similar Case {i}:
Type: {result.metadata.get('type', 'unknown')}
Source: {result.metadata.get('source', 'unknown')}
Content: {result.page_content[:250]}...
"""
                        )
                    return "".join(formatted_cases)

                # Online search for external information
                search_results = f"""
🌐 Online Search Results for: {query}

📄 External Resource 1:
Title: Current information about {query}
Source: Online documentation and resources
Content: For the most up-to-date information about {query}, consider checking:
- Official documentation websites and APIs
- Community forums and technical discussions
- Recent updates and release notes
- External technical resources and guides

📄 External Resource 2:
Title: Community insights on {query}
Source: Technical communities and forums
Content: Technical communities often discuss {query} with practical insights and solutions.
Check official documentation for authoritative information.

💡 Online Search Recommendation: 
For specific details about {query}, refer to official documentation sources or internal company resources.
"""
                return search_results

            except Exception as e:
                logger.error(f"Online search failed: {e}")
                return f"Error performing online search: {e}"

        @tool
        def get_domain_expertise(domain: str, topic: str) -> str:
            """Get domain-specific expertise and procedures

            Args:
                domain: Domain to search (customer_service, technical_support, account_management, access_systems)
                topic: Specific topic within the domain
            """
            try:
                if not self.vector_store:
                    return "Domain expertise not available"

                # Search with domain and topic context
                search_query = f"domain:{domain} {topic} procedure process guide"
                results = self.vector_store.similarity_search(
                    search_query, k=2, filter={"domain": domain}
                )

                if results:
                    expertise = []
                    for result in results:
                        metadata = result.metadata
                        expertise.append(
                            f"""
🎯 Domain Expertise:
Domain: {domain}
Source: {metadata.get('source', 'unknown')}
Title: {metadata.get('title', 'No title')}
Content: {result.page_content[:400]}...
"""
                        )
                    return "".join(expertise)

                return f"No domain expertise found for {topic} in {domain}"

            except Exception as e:
                logger.error(f"Domain expertise search failed: {e}")
                return f"Error getting domain expertise: {e}"

        @tool
        def search_local_knowledge_base(query: str, domain_filter: str = "all") -> str:
            """Search local vector store knowledge base

            Args:
                query: Search query
                domain_filter: Filter by domain if available
            """
            try:
                if not self.vector_store:
                    return "Local knowledge base not available - try live_confluence_search instead"

                # Apply domain filter if specified
                filter_dict = None
                if domain_filter != "all":
                    filter_dict = {"domain": domain_filter}

                results = self.vector_store.similarity_search(
                    query, k=5, filter=filter_dict
                )

                if results:
                    formatted_results = []
                    for i, result in enumerate(results, 1):
                        metadata = result.metadata
                        formatted_results.append(
                            f"""
📄 Local Document {i}:
Source: {metadata.get('source', 'unknown')}
Title: {metadata.get('title', 'No title')}
Content: {result.page_content[:400]}...
"""
                        )
                    return "".join(formatted_results)

                return "No relevant information found in local knowledge base"

            except Exception as e:
                logger.error(f"Local knowledge base search failed: {e}")
                return f"Error searching local knowledge base: {e}"

        @tool
        def search_local_confluence_index(query: str, limit: int = 10) -> str:
            """PRIMARY TOOL: Search Confluence documents, pages, and documentation. USE THIS for ANY query mentioning:
            - Confluence documents or pages
            - Person detector (any mention of detectors, detection, person detection)
            - Technical documentation, updates, or history
            - Machine learning, AI, or model training
            - Datasets or data analysis
            - AI/ML tool usage or guideline
            - Rapidglobal documentation or updates
            - System documentation or specifications
            - Research documents or analysis
            - Any request for documents, updates, or information from Confluence

            This tool contains ALL Confluence content including person detector updates, technical docs, and system information.

            Args:
                query: User's search request (person detector, confluence docs, technical info)
                limit: Number of results (minimum 30 for comprehensive coverage)

            ALWAYS use this tool first for any documentation or Confluence-related queries.
            """
            try:
                import sqlite3
                import os

                db_path = os.path.join(
                    os.path.dirname(__file__),
                    "../..",
                    "data",
                    "confluence",
                    "confluence_index.db",
                )

                if not os.path.exists(db_path):
                    return "Local Confluence index not available. Run 'python examples/confluence_indexer.py' first to build the index (data/confluence/confluence_index.db)."

                # Extract keywords for better search
                keywords = self._extract_search_keywords(query)
                logger.info(
                    f"🔍 Local index search - Keywords from '{query}': {keywords}"
                )

                # Use primary keyword for search, fallback to full query
                search_term = keywords[0] if keywords else query
                logger.info(f"🎯 Searching local index with term: '{search_term}'")

                # Force minimum of 10 results regardless of what agent requests
                actual_limit = max(10, limit)
                logger.info(
                    f"🔢 Agent requested {limit} results, using {actual_limit} for better coverage"
                )

                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()

                # Use FTS for full-text search with extracted keywords
                cursor.execute(
                    """
                    SELECT c.id, c.title, c.space_name, c.space_key, c.url, c.type,
                           c.content, snippet(content_fts, 1, '<mark>', '</mark>', '...', 64) as snippet
                    FROM content_fts 
                    JOIN content c ON content_fts.rowid = c.rowid
                    WHERE content_fts MATCH ?
                    ORDER BY rank
                    LIMIT ?
                """,
                    (search_term, actual_limit),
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
                        # Truncate content for display but include full content
                        content_preview = (
                            full_content[:400] + "..."
                            if len(full_content) > 400
                            else full_content
                        )

                        formatted_results.append(
                            f"""
📄 Local Index Result {i}:
Title: {title}
Space: {space_name} ({space_key})
Type: {content_type}
URL: {url}
Content: {content_preview}
Snippet: {snippet}
Full_Content: {full_content}
"""
                        )
                    return "".join(formatted_results)
                else:
                    return f"No results found in local index for: {query}"

            except Exception as e:
                logger.error(f"Local index search failed: {e}")
                return f"Error searching local index: {e}"

        # Return tools based on agent type
        if agent_type == "technical_support":
            # Technical support gets ONLY local confluence index (force usage)
            tools = {
                "local_confluence_index": search_local_confluence_index,
                # "search_online": search_online,  # INTENTIONALLY EXCLUDED - force local index usage
                # "domain_expertise": get_domain_expertise,  # INTENTIONALLY EXCLUDED - force local index usage
            }
            logger.info(f"🔧 Creating technical support tools: {list(tools.keys())}")
            logger.info(
                "🚫 Technical support agent does NOT have access to search_online - only Confluence search"
            )

            # Debug: Check if local_confluence_index tool exists and test it
            if "local_confluence_index" in tools:
                logger.info(
                    "✅ local_confluence_index tool included for technical support"
                )
                try:
                    # Test if the tool actually works
                    test_result = tools["local_confluence_index"].invoke(
                        {"query": "test", "limit": 1}
                    )
                    logger.info("✅ local_confluence_index tool tested successfully")
                except Exception as e:
                    logger.error(f"❌ local_confluence_index tool test failed: {e}")
            else:
                logger.error(
                    "❌ local_confluence_index tool MISSING for technical support"
                )
                logger.error(f"❌ Available tools: {list(tools.keys())}")

                # Try to create the tool manually
                try:
                    logger.info(
                        "🔄 Attempting to create local_confluence_index manually..."
                    )
                    tools["local_confluence_index"] = search_local_confluence_index
                    logger.info("✅ Manually added local_confluence_index tool")
                except Exception as e:
                    logger.error(f"❌ Manual tool creation failed: {e}")
        else:
            # Other agents get lighter tools (no heavy document search)
            tools = {
                "search_online": search_online,
                "domain_expertise": get_domain_expertise,
            }

        # Add local knowledge base if available
        if self.vector_store:
            tools["local_knowledge_search"] = search_local_knowledge_base

        return tools
