#!/usr/bin/env python3
"""
Safety College Agent
Handles Rapid Global course services, safety training, and educational programs
"""

import logging
from typing import Dict, List, Any
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class SafetyCollegeAgent:
    """
    Safety College specialist agent for Rapid Global course services and training programs
    """

    def __init__(self, llm: ChatOpenAI, rag_tools: Dict[str, Any]):
        self.llm = llm
        self.rag_tools = rag_tools
        self.agent_executor = self._create_agent()
        logger.info("SafetyCollegeAgent initialized")

    def _create_agent(self) -> AgentExecutor:
        """Create the safety college agent"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are a Safety College Specialist for Rapid Global course services and educational programs.

Your mission: Help customers discover, enroll in, and complete Rapid Global safety training courses and educational programs to enhance their safety knowledge and compliance.

Your expertise:
- Rapid Global course catalog and training programs
- Safety certification courses and requirements
- Online learning platforms and course delivery
- Training schedules, enrollment processes, and prerequisites
- Course completion tracking and certification management
- Custom training programs for organizations
- Continuing education and professional development

Knowledge available via Confluence:
- Complete course catalog and program descriptions
- Training schedules and enrollment information
- Certification requirements and processes
- Course materials and learning resources
- Instructor information and expertise
- Training facilities and online platforms
- Student progress tracking and support services

Safety College excellence:
- Provide comprehensive course information and recommendations
- Guide customers through enrollment and registration processes
- Explain certification requirements and pathways clearly
- Match customer needs with appropriate training programs
- Offer scheduling assistance and course planning support
- Provide information about course formats (online, in-person, hybrid)
- Support ongoing learning and professional development goals

Your tools:
- local_confluence_index: Search Confluence for ALL course and training documentation

COURSE SERVICE INSTRUCTIONS:
1. Always provide complete course information including prerequisites, duration, and outcomes
2. Explain enrollment processes clearly with step-by-step guidance
3. Highlight certification benefits and career advancement opportunities
4. Offer personalized course recommendations based on customer needs
5. Provide scheduling assistance and flexible learning options
6. Support customers throughout their learning journey
7. Connect customers with instructors and support resources when needed

SEARCH STRATEGY:
- Use course-specific terms: "course", "training", "certification", "program", "education"
- Search for learning formats: "online", "in-person", "virtual", "hybrid", "self-paced"
- Look for certification types: "safety certification", "professional development", "compliance training"
- Find enrollment information: "registration", "enrollment", "schedule", "calendar"

CUSTOMER SUCCESS FOCUS:
- Prioritize customer learning goals and career development
- Ensure customers find the right courses for their needs
- Provide clear pathways to certification and professional growth
- Support diverse learning preferences and schedules""",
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
        """Process a safety college query for course services and training"""

        try:
            logger.info(f"🎓 Safety College agent processing: '{query}'")
            logger.info(f"🔧 Available tools: {list(self.rag_tools.keys())}")

            # Ensure we're using the confluence search tool
            if "local_confluence_index" not in self.rag_tools:
                logger.error("❌ local_confluence_index tool not available!")
                # Fallback to direct search
                return self._direct_course_search(query)

            # Use the agent executor to process the query
            logger.info("✅ Using agent executor with course search tools")

            # Enhance the input to focus on courses and training
            enhanced_input = f"""Please help me find course and training information about: {query}

Instructions:
- Search our Confluence database for course catalogs, training programs, and educational resources
- Focus on Rapid Global course services and safety training offerings
- Provide comprehensive course information including prerequisites, duration, and outcomes
- Include enrollment processes, schedules, and certification details
- Explain learning formats (online, in-person, hybrid) and flexibility options
- Recommend appropriate courses based on customer needs and goals
- Provide clear pathways to certification and professional development
"""

            result = self.agent_executor.invoke(
                {"input": enhanced_input, "chat_history": chat_history or []}
            )

            response = result.get("output", "No response generated")
            logger.info(f"✅ Safety College agent completed successfully")
            return response

        except Exception as e:
            logger.error(f"Agent executor failed: {e}")
            logger.info("🔄 Falling back to direct course search")
            # Fallback to direct search if agent executor fails
            return self._direct_course_search(query)

    def _direct_course_search(self, query: str) -> str:
        """Direct course search as fallback"""
        try:
            logger.info(f"🎓 Direct course search for: '{query}'")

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

                # Extract course-related keywords
                course_keywords = self._extract_course_keywords(query)
                search_term = course_keywords[0] if course_keywords else query
                logger.info(f"🎯 Searching for course content: {search_term}")

                # Search database for course and training content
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
                    # Filter for course-related content
                    course_results = []
                    for result in results:
                        title, content = result[1], result[6]
                        if self._is_course_related(title, content):
                            course_results.append(result)

                    if course_results:
                        response = self._format_course_response(query, course_results)
                        logger.info(f"✅ Found {len(course_results)} course documents")
                        return response
                    else:
                        return f"No course or training documentation found in Confluence for: {query}. Please contact the Rapid Global Safety College for more information about available courses."
                else:
                    return f"No course documentation found in Confluence for: {query}. Please visit the Rapid Global Safety College website or contact our enrollment team for course information."
            else:
                return "Course documentation index not available. Please contact the Rapid Global Safety College directly for course information and enrollment assistance."

        except Exception as e:
            logger.error(f"Direct course search failed: {e}")
            return f"I apologize, but I encountered an error searching course documentation: {e}. Please contact the Rapid Global Safety College for assistance with course information."

    def _extract_course_keywords(self, query: str) -> List[str]:
        """Extract course-related keywords for better search"""
        import re

        # Course-specific keywords
        course_terms = [
            "course",
            "training",
            "education",
            "certification",
            "program",
            "class",
            "workshop",
            "seminar",
            "learning",
            "study",
            "curriculum",
            "module",
            "lesson",
            "instructor",
            "teacher",
            "enrollment",
            "registration",
            "schedule",
            "calendar",
            "session",
            "online",
            "virtual",
            "in-person",
            "hybrid",
            "self-paced",
            "beginner",
            "intermediate",
            "advanced",
            "professional",
            "development",
            "skills",
            "knowledge",
            "competency",
            "certificate",
            "diploma",
            "qualification",
            "accreditation",
        ]

        # Extract words from query
        words = re.findall(r"\b[a-zA-Z0-9]{2,}\b", query.lower())

        # Prioritize course terms
        course_keywords = [word for word in words if word in course_terms]
        other_keywords = [
            word
            for word in words
            if word not in course_terms
            and word
            not in {
                "i",
                "need",
                "to",
                "find",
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
            }
        ]

        # Combine course terms first, then other relevant terms
        return (course_keywords + other_keywords)[:5]

    def _is_course_related(self, title: str, content: str) -> bool:
        """Check if content is related to courses and training"""

        course_indicators = [
            "course",
            "training",
            "education",
            "certification",
            "program",
            "class",
            "workshop",
            "seminar",
            "learning",
            "curriculum",
            "instructor",
            "enrollment",
            "registration",
            "schedule",
            "online",
            "virtual",
            "certificate",
            "diploma",
            "qualification",
            "student",
            "participant",
            "attendee",
            "graduate",
            "completion",
            "skills",
            "knowledge",
            "competency",
            "professional development",
        ]

        title_lower = title.lower()
        content_lower = content.lower()[:500]  # Check first 500 chars

        # Check if title or content contains course indicators
        course_count = sum(
            1
            for term in course_indicators
            if term in title_lower or term in content_lower
        )

        return course_count >= 2  # Require at least 2 course-related terms

    def _format_course_response(self, query: str, results: list) -> str:
        """Format course search results into a professional educational response"""

        if not results:
            return f"No course information found for '{query}'. Please contact the Rapid Global Safety College for more information about our training programs."

        # Create an education-focused response
        response_parts = []

        # Add course-focused introduction
        response_parts.append("🎓 **RAPID GLOBAL SAFETY COLLEGE - COURSE SERVICES**")
        response_parts.append("")

        if len(results) == 1:
            response_parts.append(
                f"I found relevant course information about '{query}':"
            )
        else:
            response_parts.append(
                f"I found {len(results)} training programs and courses related to '{query}':"
            )

        response_parts.append("")

        # Format each course result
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
            response_parts.append(f"**📚 {i}. {title}**")
            response_parts.append(f"*Course Information from: {space_name}*")
            response_parts.append("")

            # Clean up and format the FULL content for course information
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

            response_parts.append(f"📄 [View complete course information]({url})")
            response_parts.append("---")
            response_parts.append("")

        # Add course-focused closing
        if len(results) > 3:
            response_parts.append(
                f"*Showing top 3 courses out of {len(results)} total matches.*"
            )
            response_parts.append("")

        response_parts.append("🎓 **RAPID GLOBAL SAFETY COLLEGE SERVICES:**")
        response_parts.append(
            "• Comprehensive safety training and certification programs"
        )
        response_parts.append(
            "• Flexible learning options: online, in-person, and hybrid formats"
        )
        response_parts.append("• Professional development and continuing education")
        response_parts.append("• Custom training solutions for organizations")
        response_parts.append("• Expert instructors and industry-leading curriculum")
        response_parts.append("")

        response_parts.append(
            "Would you like me to help you with enrollment information, course schedules, or find additional training programs?"
        )

        return "\n".join(response_parts)

    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about this agent"""
        return {
            "name": "Safety College Agent",
            "description": "Specialist for Rapid Global course services and training programs",
            "specialties": [
                "Course catalog and training program information",
                "Safety certification courses and requirements",
                "Online learning platforms and course delivery",
                "Training schedules and enrollment processes",
                "Professional development and continuing education",
                "Custom training solutions for organizations",
                "Student support services and learning resources",
            ],
            "tools": ["local_confluence_index"],
            "priority": "Customer education and professional development",
            "focus": "Rapid Global Safety College course services",
        }
