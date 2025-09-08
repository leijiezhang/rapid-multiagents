#!/usr/bin/env python3
"""
Rapid Agents Multiagent System
Clean, modular implementation of the multiagent customer service system
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any, TypedDict
from datetime import datetime

# LangChain imports
from langchain_openai import ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings

# LangGraph imports
from langgraph.graph import StateGraph, END

# Local imports
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config.settings import settings

# Import our modular components
from agents.core.intent_classifier import IntentClassifier
from agents.core.rag_tools import RAGTools
from agents.core.data_loader import DataLoader
from agents.specialists.intent_analysis import IntentAnalysisAgent
from agents.specialists.orchestrator import OrchestratorAgent
from agents.specialists.customer_service import CustomerServiceAgent
from agents.specialists.technical_support import TechnicalSupportAgent
from agents.specialists.account_management import AccountManagementAgent
from agents.specialists.access_systems import AccessSystemsAgent
from agents.specialists.rapid_document_check import RapidDocumentCheckAgent
from agents.specialists.safety_college import SafetyCollegeAgent
from agents.specialists.response_synthesis import ResponseSynthesisAgent
from agents.specialists.reranking import ReRankingAgent
from agents.specialists.final_aggregation import FinalAggregationAgent

logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """State shared between workflow nodes"""

    query: str
    intent: Dict[str, Any]
    routing_decision: Dict[str, Any]
    selected_agent: str
    agent_response: str
    raw_information: str
    ranked_results: str
    synthesized_response: str
    confidence: float
    sources: List[Dict]
    context: Dict[str, Any]
    messages: List[Any]


class RapidAgentsSystem:
    """
    Main multiagent system for Rapid Global customer service

    Modular Architecture:
    - Intent Classification → Orchestrator → RAG-enhanced Specialist
    """

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}

        # Initialize paths
        self.data_dir = Path("data")

        # Core components
        self.llm = None
        self.vector_store = None
        self.embeddings = None
        self.workflow = None

        # System modules
        self.intent_classifier = None
        self.rag_tools = None
        self.data_loader = None

        # Agents
        self.intent_analysis = None
        self.orchestrator = None
        self.customer_service = None
        self.technical_support = None
        self.account_management = None
        self.access_systems = None
        self.rapid_document_check = None
        self.safety_college = None

        # Initialize the system
        self.initialize()

        logger.info("RapidAgentsSystem initialized")

    def initialize(self, openai_api_key: Optional[str] = None):
        """Initialize the complete multiagent system"""
        logger.info("🚀 Initializing Rapid Agents Multiagent System...")

        try:
            # 1. Initialize LLM
            api_key = openai_api_key or settings.openai_api_key
            if not api_key:
                raise ValueError(
                    "OpenAI API key required. Set OPENAI_API_KEY in .env file."
                )

            self._initialize_llm(api_key)

            # 2. Skip RAG system - use live Confluence search only
            logger.info("Using live Confluence search (skipping vector store)")
            self.vector_store = None
            self.embeddings = None
            self.data_loader = None

            # 3. Initialize modular components
            self._initialize_components()

            # 4. Create agents
            self._create_agents()

            # Verify agents were created
            logger.info("🔍 Verifying agent creation:")
            logger.info(f"   Technical support: {self.technical_support is not None}")
            logger.info(f"   Customer service: {self.customer_service is not None}")
            logger.info(f"   Account management: {self.account_management is not None}")
            logger.info(f"   Access systems: {self.access_systems is not None}")
            # 5. Build workflow
            self._build_workflow()

            logger.info("✅ Rapid Agents system fully initialized")

        except Exception as e:
            logger.error(f"❌ System initialization failed: {e}")
            raise

    def _initialize_llm(self, api_key: str):
        """Initialize OpenAI language model"""
        try:
            model_name = self.config.get("llm_model") or settings.openai_model
            os.environ["OPENAI_API_KEY"] = api_key

            self.llm = ChatOpenAI(
                model=model_name,
                temperature=0.1,
                max_tokens=1500,
            )

            logger.info(f"✅ Initialized LLM: {model_name}")

        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            raise

    def _build_rag_system(self):
        """Build RAG system with vector store"""
        logger.info("🔍 Building RAG system...")

        try:
            # Initialize embeddings
            self.embeddings = SentenceTransformerEmbeddings(
                model_name="all-MiniLM-L6-v2"
            )

            # Initialize data loader
            self.data_loader = DataLoader(self.data_dir)

            # Load documents
            documents = self.data_loader.load_all_documents()

            if not documents:
                logger.warning("No documents found for RAG system")
                return

            # Create or load vector store
            persist_dir = str(self.data_dir / "chroma_db")

            if Path(persist_dir).exists():
                logger.info("Loading existing vector store...")
                self.vector_store = Chroma(
                    persist_directory=persist_dir, embedding_function=self.embeddings
                )
            else:
                logger.info("Creating new vector store...")
                self.vector_store = Chroma.from_documents(
                    documents=documents,
                    embedding=self.embeddings,
                    persist_directory=persist_dir,
                )

            logger.info(f"✅ RAG system ready")

        except Exception as e:
            logger.error(f"❌ Failed to build RAG system: {e}")
            raise

    def _initialize_components(self):
        """Initialize modular system components"""
        logger.info("🔧 Initializing system components...")

        # Intent classifier (simple version)
        self.intent_classifier = IntentClassifier(self.llm)

        # RAG tools (live search only)
        self.rag_tools = RAGTools()

        logger.info("✅ System components initialized")

    def _create_agents(self):
        """Create all specialist agents"""
        logger.info("🤖 Creating specialist agents...")

        # Get tools for different agent types
        logger.info("🔄 Getting agent-specific tools...")

        # Get general tools for intent analysis only
        general_tools = self.rag_tools.get_tools("general")
        logger.info(f"✅ General tools: {list(general_tools.keys())}")

        # Create intent analysis with general tools
        self.intent_analysis = IntentAnalysisAgent(self.llm, general_tools)

        # Orchestrator gets NO tools - it only does routing, not search
        empty_tools = {}
        self.orchestrator = OrchestratorAgent(self.llm, empty_tools)
        logger.info("🎯 Orchestrator created with NO search tools - routing only")

        # Get different tools for different agents
        tech_tools = self.rag_tools.get_tools(
            "technical_support"
        )  # Full tools including local index
        general_tools = self.rag_tools.get_tools("general")  # Lighter tools

        logger.info(f"🔧 Technical support tools: {list(tech_tools.keys())}")
        logger.info(f"🔧 General agent tools: {list(general_tools.keys())}")

        # Create agents with appropriate tools
        try:
            self.customer_service = CustomerServiceAgent(self.llm, general_tools)
            logger.info("✅ Customer service agent created (with general tools)")
        except Exception as e:
            logger.error(f"❌ Customer service agent failed: {e}")
            self.customer_service = None

        try:
            # Force technical support to get correct tools
            logger.info(
                f"🔄 Creating technical support with tools: {list(tech_tools.keys())}"
            )
            if "local_confluence_index" not in tech_tools:
                logger.error(
                    "❌ CRITICAL: local_confluence_index missing from tech_tools!"
                )
                # Force add it
                tech_tools = self.rag_tools.get_tools("technical_support")
                logger.info(f"🔄 Forced tech tools: {list(tech_tools.keys())}")

            # Create technical support agent exactly like the working debug test
            from agents.core.rag_tools import RAGTools

            fresh_rag_tools = RAGTools()
            fresh_tech_tools = fresh_rag_tools.get_tools("technical_support")
            logger.info(f"🆕 Fresh tech tools: {list(fresh_tech_tools.keys())}")

            self.technical_support = TechnicalSupportAgent(self.llm, fresh_tech_tools)
            logger.info("✅ Technical support agent created (with full search tools)")

            # Verify the agent has the right tools
            agent_tools = self.technical_support.rag_tools
            logger.info(
                f"🔍 Technical agent actually has tools: {list(agent_tools.keys())}"
            )

        except Exception as e:
            logger.error(f"❌ Technical support agent failed: {e}")
            import traceback

            traceback.print_exc()
            self.technical_support = None

        try:
            self.account_management = AccountManagementAgent(self.llm, general_tools)
            logger.info("✅ Account management agent created (with general tools)")
        except Exception as e:
            logger.error(f"❌ Account management agent failed: {e}")
            self.account_management = None

        try:
            self.access_systems = AccessSystemsAgent(self.llm, general_tools)
            logger.info("✅ Access systems agent created (with general tools)")
        except Exception as e:
            logger.error(f"❌ Access systems agent failed: {e}")
            self.access_systems = None

        try:
            # Rapid Document Check agent gets same tools as Technical Support (Confluence-only)
            self.rapid_document_check = RapidDocumentCheckAgent(self.llm, tech_tools)
            logger.info("✅ Rapid Document Check agent created (with Confluence tools)")
        except Exception as e:
            logger.error(f"❌ Rapid Document Check agent failed: {e}")
            self.rapid_document_check = None

        try:
            # Safety College agent gets same tools as Technical Support (Confluence-only)
            self.safety_college = SafetyCollegeAgent(self.llm, tech_tools)
            logger.info("✅ Safety College agent created (with Confluence tools)")
        except Exception as e:
            logger.error(f"❌ Safety College agent failed: {e}")
            self.safety_college = None

        # Response synthesis agent (no RAG tools needed - pure synthesis)
        self.response_synthesis = ResponseSynthesisAgent(self.llm)

        # Re-ranking agent (no RAG tools needed - pure ranking)
        self.reranking = ReRankingAgent(self.llm)

        # Final aggregation agent (aggregates all agent outputs)
        self.final_aggregation = FinalAggregationAgent(self.llm)

        logger.info(
            "✅ All agents created including response synthesis and final aggregation"
        )

    def _simple_intent_analysis(self, query: str) -> str:
        """Simple intent analysis using keywords"""

        query_lower = query.lower()

        # Safety and well-being keywords (highest priority)
        if any(
            word in query_lower
            for word in [
                "safety",
                "well-being",
                "wellbeing",
                "compliance",
                "protocol",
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
                "incident",
                "accident",
                "prevention",
                "health",
                "document check",
                "rapid document",
            ]
        ):
            return "rapid_document_check"

        # Course and training keywords (Safety College)
        elif any(
            word in query_lower
            for word in [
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
                "college",
                "study",
                "student",
                "graduate",
                "professional development",
            ]
        ):
            return "safety_college"

        # Technical keywords
        elif any(
            word in query_lower
            for word in [
                "detector",
                "detection",
                "model",
                "algorithm",
                "technical",
                "system",
                "error",
                "bug",
                "api",
                "code",
                "documentation",
                "research",
                "ai",
                "ml",
                "person",
            ]
        ):
            return "technical_support"

        # Account keywords
        elif any(
            word in query_lower
            for word in [
                "billing",
                "payment",
                "account",
                "subscription",
                "invoice",
                "charge",
                "refund",
                "upgrade",
                "downgrade",
                "plan",
            ]
        ):
            return "account_management"

        # Access keywords
        elif any(
            word in query_lower
            for word in [
                "login",
                "password",
                "access",
                "permission",
                "user",
                "authentication",
                "security",
                "locked",
                "reset",
            ]
        ):
            return "access_systems"

        # Default to customer service
        else:
            return "customer_service"

    def step_1_analyze_intent(self, state: AgentState) -> AgentState:
        """Step 1: Intent Analysis Specialist analyzes and potentially clarifies query"""
        query = state["query"]

        try:
            # Use Intent Analysis Specialist for sophisticated analysis
            print(f"🔍 Intent Analysis Specialist analyzing: '{query}'")

            intent_analysis = self.intent_analysis.analyze_intent(
                query,
                context=state.get("context", {}),
                chat_history=state.get("messages", []),
            )

            # DEBUGGING BREAKPOINT - Show full intent analysis results
            print(f"\n🔬 INTENT ANALYSIS RESULTS:")
            print(f"=" * 50)
            for key, value in intent_analysis.items():
                print(f"{key.upper()}: {value}")
            print(f"=" * 50)

            # Pause for inspection if needed
            if os.getenv("DEBUG_INTENT") == "true":
                input("Press Enter to continue after inspecting intent analysis...")

            # Check if clarification is needed
            if intent_analysis.get("needs_clarification", False):
                clarification_q = intent_analysis.get("clarification_question", "")
                print(
                    f"\n❓ Intent Analysis Agent needs clarification: {clarification_q}"
                )

                # For now, proceed without clarification (can be enhanced later)
                # In a full implementation, this would pause the workflow for user input

            # Use the enhanced analysis
            state["intent"] = {
                "intent": intent_analysis.get("intent", "customer_service"),
                "urgency": "medium",  # Can be enhanced
                "confidence": intent_analysis.get("confidence", 0.5),
                "rewritten_query": intent_analysis.get("rewritten_query", query),
                "reasoning": intent_analysis.get("reasoning", ""),
                "needs_clarification": intent_analysis.get(
                    "needs_clarification", False
                ),
            }

            # Update query if it was rewritten
            if intent_analysis.get("rewritten_query") != query:
                state["query"] = intent_analysis.get("rewritten_query", query)
                print(f"📝 Query enhanced: {state['query']}")

            print(
                f"✅ Intent analysis complete - routing to: {state['intent']['intent']}"
            )

        except Exception as e:
            logger.error(f"Intent analysis specialist failed: {e}")
            # Fallback to simple classification
            state["intent"] = {
                "intent": "customer_service",
                "urgency": "medium",
                "confidence": 0.3,
                "rewritten_query": query,
                "reasoning": f"Fallback due to error: {e}",
                "needs_clarification": False,
            }

        return state

    def step_2_orchestrate(self, state: AgentState) -> AgentState:
        """Step 2: Orchestrator routes to specialist"""
        query = state["query"]
        intent = state["intent"]

        try:
            routing_decision = self.orchestrator.route_query(
                query, intent, state.get("messages", [])
            )

            state["routing_decision"] = routing_decision
            state["selected_agent"] = routing_decision.get(
                "selected_agent", "customer_service"
            )

        except Exception as e:
            logger.error(f"Orchestration failed: {e}")
            import traceback

            traceback.print_exc()

            # Use intent analysis result as fallback instead of defaulting to customer_service
            intent_type = intent.get("intent", "customer_service")
            logger.info(f"🔄 Using intent analysis fallback: {intent_type}")

            state["selected_agent"] = intent_type
            state["routing_decision"] = {
                "selected_agent": intent_type,
                "confidence": 0.7,
                "reasoning": f"Orchestrator failed, using intent analysis result: {intent_type}",
            }

        return state

    def step_3_execute_specialist(self, state: AgentState) -> AgentState:
        """Step 3: Execute specialist agent"""
        selected_agent = state["selected_agent"]
        query = state["query"]
        intent = state["intent"]
        routing_decision = state.get("routing_decision", {})

        # Prepare context for specialist
        context = {
            "intent": intent.get("intent", "unknown"),
            "urgency": intent.get("urgency", "medium"),
            "priority": routing_decision.get("priority", "medium"),
            "complexity_assessment": routing_decision.get(
                "complexity_assessment", "moderate"
            ),
            "context_notes": routing_decision.get("context_notes", ""),
        }

        try:
            # Route to appropriate specialist
            if selected_agent == "customer_service":
                response = self.customer_service.process_query(
                    query, context, state.get("messages", [])
                )
            elif selected_agent == "technical_support":
                response = self.technical_support.process_query(
                    query, context, state.get("messages", [])
                )
            elif selected_agent == "account_management":
                response = self.account_management.process_query(
                    query, context, state.get("messages", [])
                )
            elif selected_agent == "access_systems":
                response = self.access_systems.process_query(
                    query, context, state.get("messages", [])
                )
            else:
                response = f"Agent {selected_agent} not available"

            # Log and store raw information for synthesis
            logger.info(f"📄 {selected_agent.upper()} AGENT RESULTS:")
            logger.info(
                f"Results preview: {response[:200]}..."
                if len(response) > 200
                else response
            )

            state["raw_information"] = response
            state["agent_response"] = response  # Keep for backwards compatibility
            state["confidence"] = intent.get("confidence", 0.5)

        except Exception as e:
            logger.error(f"Specialist execution failed: {e}")
            state["agent_response"] = (
                f"I apologize, but I encountered an error processing your request: {e}"
            )
            state["confidence"] = 0.0

        return state

    def step_4_rerank_results(self, state: AgentState) -> AgentState:
        """Step 4: Re-rank retrieved results by relevance"""
        query = state["query"]
        intent = state["intent"]
        raw_information = state.get("raw_information", "")

        try:
            logger.info("🔄 Re-ranking search results")

            # Get intent description for context
            intent_description = intent.get("intent", "general inquiry")

            # Re-rank the results
            ranking_result = self.reranking.rerank_results(
                user_query=query,
                user_intent=intent_description,
                retrieved_results=raw_information,
                chat_history=state.get("messages", []),
            )

            if ranking_result["success"]:
                state["ranked_results"] = ranking_result["ranked_results"]
                logger.info(
                    f"✅ Results re-ranked: {ranking_result['top_results_selected']} top results selected"
                )
                logger.info(f"🏆 RE-RANKING AGENT RESULTS:")
                logger.info(
                    f"Top 5 results: {ranking_result['ranked_results'][:300]}..."
                )
            else:
                # Fallback to original results
                state["ranked_results"] = raw_information
                logger.warning(
                    f"⚠️ Re-ranking failed, using original results: {ranking_result.get('error', 'Unknown error')}"
                )

        except Exception as e:
            logger.error(f"Re-ranking failed: {e}")
            # Fallback to original results
            state["ranked_results"] = (
                raw_information or f"Error re-ranking results: {e}"
            )

        return state

    def step_5_synthesize_response(self, state: AgentState) -> AgentState:
        """Step 5: Synthesize ranked results into clean user response"""
        query = state["query"]
        intent = state["intent"]
        ranked_results = state.get("ranked_results", state.get("raw_information", ""))

        try:
            logger.info("🔄 Synthesizing response from raw information")

            # Get intent description for context
            intent_description = intent.get("intent", "general inquiry")

            # Synthesize the response from ranked results
            synthesis_result = self.response_synthesis.synthesize_response(
                user_question=query,
                user_intent=intent_description,
                raw_information=ranked_results,
                chat_history=state.get("messages", []),
            )

            if synthesis_result["success"]:
                state["synthesized_response"] = synthesis_result["synthesized_response"]
                logger.info("✅ Response synthesized successfully")
                logger.info(f"💬 SYNTHESIS AGENT RESULTS:")
                logger.info(
                    f"Final response: {synthesis_result['synthesized_response'][:200]}..."
                )
            else:
                # Fallback to ranked results if synthesis fails
                state["synthesized_response"] = ranked_results
                logger.warning(
                    f"⚠️ Synthesis failed, using ranked results: {synthesis_result.get('error', 'Unknown error')}"
                )

        except Exception as e:
            logger.error(f"Response synthesis failed: {e}")
            # Fallback to ranked results
            state["synthesized_response"] = (
                ranked_results or f"Error processing your request: {e}"
            )

        return state

    def step_4_final_aggregation(self, state: AgentState) -> AgentState:
        """Step 4: Final aggregation of all agent responses"""
        query = state["query"]
        selected_agent = state["selected_agent"]
        agent_response = state.get("agent_response", "")

        try:
            logger.info(f"🔄 Final aggregation of {selected_agent} response")

            # Aggregate the response
            aggregation_result = self.final_aggregation.aggregate_response(
                user_query=query,
                agent_type=selected_agent,
                agent_response=agent_response,
                chat_history=state.get("messages", []),
            )

            if aggregation_result["success"]:
                state["synthesized_response"] = aggregation_result[
                    "aggregated_response"
                ]
                logger.info("✅ Response aggregated successfully")
            else:
                # Fallback to original response
                state["synthesized_response"] = agent_response
                logger.warning(
                    f"⚠️ Aggregation failed, using original response: {aggregation_result.get('error', 'Unknown error')}"
                )

        except Exception as e:
            logger.error(f"Final aggregation failed: {e}")
            # Fallback to original response
            state["synthesized_response"] = (
                agent_response or f"Error aggregating response: {e}"
            )

        return state

    def _build_workflow(self):
        """Build the LangGraph workflow"""
        logger.info("🔄 Building workflow graph...")

        # Build workflow
        workflow = StateGraph(AgentState)

        # Add nodes (simplified workflow - final aggregation only)
        workflow.add_node("analyze_intent", self.step_1_analyze_intent)
        workflow.add_node("orchestrate", self.step_2_orchestrate)
        workflow.add_node("execute_specialist", self.step_3_execute_specialist)
        workflow.add_node("final_aggregation", self.step_4_final_aggregation)

        # Define flow (all agents converge at final aggregation)
        workflow.add_edge("analyze_intent", "orchestrate")
        workflow.add_edge("orchestrate", "execute_specialist")
        workflow.add_edge(
            "execute_specialist", "final_aggregation"
        )  # ALL agents go to final aggregation
        workflow.add_edge("final_aggregation", END)  # Single exit point

        # Set entry point
        workflow.set_entry_point("analyze_intent")

        # Compile with debug logging
        try:
            logger.info("🔄 Compiling workflow...")
            self.workflow = workflow.compile()
            logger.info("✅ Workflow compiled successfully")
            logger.info(
                "✅ Workflow built: Intent Analysis → Orchestrator → Specialist"
            )
        except Exception as e:
            logger.error(f"❌ Workflow compilation failed: {e}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            import traceback

            traceback.print_exc()
            self.workflow = None
            raise

    def process_query(
        self, query: str, context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Process customer query through the complete workflow"""

        try:
            # Initialize state
            initial_state = {
                "query": query,
                "intent": {},
                "routing_decision": {},
                "selected_agent": "",
                "agent_response": "",
                "raw_information": "",
                "ranked_results": "",
                "synthesized_response": "",
                "confidence": 0.0,
                "sources": [],
                "context": context or {},
                "messages": [],
            }

            # Use orchestrator agent directly (bypass workflow issues)
            if self.orchestrator is not None:
                logger.info("✅ Using orchestrator agent for routing")

                # Use orchestrator for intelligent routing
                intent_info = {
                    "intent": "unknown",
                    "urgency": "medium",
                    "confidence": 0.5,
                }

                # Try to get better intent if intent analysis is available
                if self.intent_analysis is not None:
                    try:
                        intent_result = self.intent_analysis.analyze_intent(
                            query, {}, []
                        )
                        intent_info = {
                            "intent": intent_result.get("intent", "customer_service"),
                            "urgency": intent_result.get("urgency", "medium"),
                            "confidence": intent_result.get("confidence", 0.5),
                        }
                        logger.info(f"🧠 Intent analysis: {intent_info['intent']}")
                    except Exception as e:
                        logger.warning(f"Intent analysis failed, using fallback: {e}")

                # Use orchestrator for routing
                routing_decision = self.orchestrator.route_query(query, intent_info, [])
                selected_agent = routing_decision.get(
                    "selected_agent", "customer_service"
                )
                logger.info(f"🎯 Orchestrator routed to: {selected_agent}")

                # Execute the selected specialist agent
                if selected_agent == "technical_support":
                    if self.technical_support is None:
                        logger.error("❌ Technical support agent is None!")
                        response = "Technical support agent not available"
                    else:
                        response = self.technical_support.process_query(query)
                elif selected_agent == "customer_service":
                    if self.customer_service is None:
                        response = "Customer service agent not available"
                    else:
                        response = self.customer_service.process_query(query)
                elif selected_agent == "account_management":
                    if self.account_management is None:
                        response = "Account management agent not available"
                    else:
                        response = self.account_management.process_query(query)
                elif selected_agent == "access_systems":
                    if self.access_systems is None:
                        response = "Access systems agent not available"
                    else:
                        response = self.access_systems.process_query(query)
                elif selected_agent == "rapid_document_check":
                    if self.rapid_document_check is None:
                        response = "Rapid Document Check agent not available. For urgent safety concerns, please contact the Rapid Global safety team immediately."
                    else:
                        response = self.rapid_document_check.process_query(query)
                elif selected_agent == "safety_college":
                    if self.safety_college is None:
                        response = "Safety College agent not available. Please contact the Rapid Global Safety College directly for course information."
                    else:
                        response = self.safety_college.process_query(query)
                else:
                    response = "I'm not sure how to help with that. Please contact our support team."

                # Apply basic polishing even when using orchestrator
                try:
                    if self.final_aggregation and response:
                        logger.info("🔄 Applying orchestrator polishing to response")
                        aggregation_result = self.final_aggregation.aggregate_response(
                            user_query=query,
                            agent_type=selected_agent,
                            agent_response=response,
                            chat_history=[],
                        )
                        if aggregation_result["success"]:
                            response = aggregation_result["aggregated_response"]
                            logger.info(
                                "✅ Orchestrator polishing applied successfully"
                            )
                        else:
                            logger.warning(
                                "⚠️ Orchestrator polishing failed, using original response"
                            )
                except Exception as e:
                    logger.error(f"Orchestrator polishing error: {e}")

                # Create final state for orchestrator path
                final_state = {
                    "query": query,
                    "intent": intent_info,
                    "routing_decision": routing_decision,
                    "selected_agent": selected_agent,
                    "agent_response": response,
                    "synthesized_response": response,
                    "confidence": intent_info.get("confidence", 0.8),
                }

            elif self.workflow is not None:
                # Execute the complete workflow
                logger.info("✅ Using complete workflow")
                final_state = self.workflow.invoke(initial_state)
            else:
                logger.warning(
                    "⚠️ No orchestrator or workflow available, using simple routing"
                )
                # Simple intent analysis and routing
                selected_agent = self._simple_intent_analysis(query)
                logger.info(f"🎯 Simple routing to: {selected_agent}")

                # Route to appropriate specialist with debug checks
                if selected_agent == "technical_support":
                    if self.technical_support is None:
                        logger.error("❌ Technical support agent is None!")
                        response = "Technical support agent not available"
                    else:
                        response = self.technical_support.process_query(query)
                elif selected_agent == "customer_service":
                    if self.customer_service is None:
                        logger.warning(
                            "⚠️ Customer service agent not available, using technical support as fallback"
                        )
                        # Log the error and provide fallback
                        logger.error(
                            "❌ Customer service agent not available - system initialization issue"
                        )
                        if self.technical_support is not None:
                            response = self.technical_support.process_query(query)
                        else:
                            logger.error(
                                "❌ All agents unavailable - critical system failure"
                            )
                            response = "I apologize, but our support system is currently experiencing technical difficulties. Please try again in a few moments."
                    else:
                        response = self.customer_service.process_query(query)
                elif selected_agent == "account_management":
                    if self.account_management is None:
                        logger.error(
                            "❌ Account management agent not available - system initialization issue"
                        )
                        response = "I apologize, but our account management system is currently unavailable. Please contact support directly for billing and account issues."
                    else:
                        response = self.account_management.process_query(query)
                elif selected_agent == "access_systems":
                    if self.access_systems is None:
                        logger.error(
                            "❌ Access systems agent not available - system initialization issue"
                        )
                        response = "I apologize, but our access management system is currently unavailable. Please contact your system administrator for login and permission issues."
                    else:
                        response = self.access_systems.process_query(query)
                elif selected_agent == "rapid_document_check":
                    if self.rapid_document_check is None:
                        logger.error(
                            "❌ Rapid Document Check agent not available - system initialization issue"
                        )
                        response = "I apologize, but our safety document system is currently unavailable. For urgent safety concerns, please contact the Rapid Global safety team immediately."
                    else:
                        response = self.rapid_document_check.process_query(query)
                elif selected_agent == "safety_college":
                    if self.safety_college is None:
                        logger.error(
                            "❌ Safety College agent not available - system initialization issue"
                        )
                        response = "I apologize, but our course system is currently unavailable. Please contact the Rapid Global Safety College directly for course information and enrollment assistance."
                    else:
                        response = self.safety_college.process_query(query)
                else:
                    response = "I'm not sure how to help with that. Please contact our support team."

                # Apply basic polishing even in fallback mode
                try:
                    if self.final_aggregation and response:
                        logger.info("🔄 Applying fallback polishing to response")
                        aggregation_result = self.final_aggregation.aggregate_response(
                            user_query=query,
                            agent_type=selected_agent,
                            agent_response=response,
                            chat_history=[],
                        )
                        if aggregation_result["success"]:
                            response = aggregation_result["aggregated_response"]
                            logger.info("✅ Fallback polishing applied successfully")
                        else:
                            logger.warning(
                                "⚠️ Fallback polishing failed, using original response"
                            )
                except Exception as e:
                    logger.error(f"Fallback polishing error: {e}")

                # Create simple final state
                final_state = {
                    "query": query,
                    "intent": {"intent": selected_agent},
                    "routing_decision": {"selected_agent": selected_agent},
                    "selected_agent": selected_agent,
                    "agent_response": response,
                    "synthesized_response": response,
                    "confidence": 0.8,
                }

            # Return comprehensive response
            return {
                "query": query,
                "intent_analysis": final_state.get("intent", {}),
                "routing_decision": final_state.get("routing_decision", {}),
                "selected_agent": final_state.get("selected_agent", "unknown"),
                "response": final_state.get(
                    "synthesized_response",
                    final_state.get("agent_response", "No response"),
                ),
                "raw_response": final_state.get("raw_information", ""),  # For debugging
                "confidence": final_state.get("confidence", 0.0),
                "workflow_completed": self.workflow is not None,
                "timestamp": datetime.now().isoformat(),
                "success": True,
            }

        except Exception as e:
            logger.error(f"Workflow execution failed: {e}")
            return {
                "query": query,
                "response": "I apologize, but our system encountered an error. Please try again.",
                "confidence": 0.0,
                "workflow_completed": False,
                "timestamp": datetime.now().isoformat(),
                "success": False,
                "error": str(e),
            }

    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        agents = []
        if self.orchestrator:
            agents.append("orchestrator")
        if self.customer_service:
            agents.append("customer_service")
        if self.technical_support:
            agents.append("technical_support")
        if self.account_management:
            agents.append("account_management")
        if self.access_systems:
            agents.append("access_systems")

        return {
            "system_name": "Rapid Agents Multiagent System",
            "architecture": "Intent Analysis → Orchestrator → RAG-enhanced Specialists",
            "agents": agents,
            "rag_enabled": self.vector_store is not None,
            "documents_indexed": (
                self.vector_store._collection.count() if self.vector_store else 0
            ),
            "workflow_ready": self.workflow is not None,
            "llm_model": self.config.get("llm_model") or settings.openai_model,
        }


def main():
    """Test the refactored system"""
    logging.basicConfig(level=logging.INFO)

    try:
        # Initialize system
        print("🚀 Initializing Rapid Agents Multiagent System...")
        system = RapidAgentsSystem()
        system.initialize()

        # Test queries
        test_queries = [
            "I can't log into my account and it's urgent",
            "The system keeps crashing when I try to upload files",
            "I was charged twice this month and need a refund",
            "What are your business hours and how do I contact support?",
        ]

        print("\n🔍 Testing Refactored Multiagent System:")
        print("=" * 70)

        for i, query in enumerate(test_queries, 1):
            print(f"\n{'='*15} TEST {i} {'='*15}")
            print(f"📝 Query: {query}")

            result = system.process_query(query)

            intent = result.get("intent_analysis", {})
            routing = result.get("routing_decision", {})

            print(
                f"🧠 Intent: {intent.get('intent', 'unknown')} (urgency: {intent.get('urgency', 'unknown')})"
            )
            print(f"🎯 Routing: {routing.get('reasoning', 'No reasoning')}")
            print(f"🤖 Agent: {result['selected_agent']}")
            print(f"💬 Response: {result['response'][:300]}...")
            print(f"📊 Confidence: {result['confidence']:.2f}")
            print(f"✅ Success: {result['workflow_completed']}")

        # System status
        status = system.get_system_status()
        print(f"\n📊 System Status:")
        print(f"Architecture: {status['architecture']}")
        print(f"Agents: {', '.join(status['agents'])}")
        print(f"Documents: {status['documents_indexed']}")
        print(f"RAG: {'Enabled' if status['rag_enabled'] else 'Disabled'}")

    except Exception as e:
        print(f"❌ System test failed: {e}")
        print("\n💡 Setup Required:")
        print("1. Set OPENAI_API_KEY in .env file")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Ensure data files exist in data/raw/ directories")


if __name__ == "__main__":
    main()
