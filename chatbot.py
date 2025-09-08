#!/usr/bin/env python3
"""
Rapid Agents Chatbot
Clean chatbot interface powered by multiagent system backend
"""

import os
import logging
from datetime import datetime
from typing import Optional, Dict, Any

# Import the multiagent system
import sys

sys.path.insert(0, os.path.dirname(__file__))
from agents.multiagent_system import RapidAgentsSystem
from config.settings import settings
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

# Suppress verbose logging for clean interface
logging.getLogger("langchain").setLevel(logging.ERROR)
logging.getLogger("chromadb").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("httpx").setLevel(logging.ERROR)

# Suppress ChromaDB telemetry
os.environ["ANONYMIZED_TELEMETRY"] = "False"


class ChatbotInterface:
    """
    Clean chatbot interface that uses the multiagent system backend
    """

    def __init__(self):
        self.multiagent_system = None
        self.conversation_history = []
        self.session_start = datetime.now()
        self.evaluator_llm: Optional[ChatOpenAI] = None

    def initialize(self):
        """Initialize the chatbot with multiagent backend"""
        print("🤖 Rapid Agents - AI Customer Service")
        print("=" * 50)
        print("Initializing multiagent system...")

        try:
            # Keep logging enabled to see what's happening
            logging.getLogger().setLevel(logging.INFO)

            # Initialize the multiagent system
            self.multiagent_system = RapidAgentsSystem()

            # Initialize evaluator LLM (reuse system LLM if available)
            try:
                if getattr(self.multiagent_system, "llm", None) is not None:
                    self.evaluator_llm = self.multiagent_system.llm
                else:
                    self.evaluator_llm = ChatOpenAI(
                        model=settings.openai_model, temperature=0
                    )
            except Exception:
                self.evaluator_llm = None

            print("🔍 Checking agent status after initialization:")
            print(
                f"   Technical support: {self.multiagent_system.technical_support is not None}"
            )
            print(
                f"   Customer service: {self.multiagent_system.customer_service is not None}"
            )
            print(
                f"   Account management: {self.multiagent_system.account_management is not None}"
            )
            print(
                f"   Access systems: {self.multiagent_system.access_systems is not None}"
            )

            print("✅ Multiagent system ready!")
            print(
                "\nHello! I'm your AI customer service assistant powered by a sophisticated multiagent system."
            )
            print("I have specialist agents for different types of questions:")
            print("• 🔬 Technical Support - AI/ML, detection systems, technical issues")
            print("• 💰 Account Management - Billing, subscriptions, account changes")
            print("• 🔐 Access Systems - Login, permissions, user management")
            print("• 🏢 Customer Service - General questions and support")
            print()
            print(
                "💡 I can search your Confluence documentation and provide detailed answers."
            )
            print("💬 Ask me anything!")
            print()
            print("Type 'quit' to exit")
            print("=" * 50)

        except Exception as e:
            print(f"❌ Chatbot interface failed to start: {e}")
            print(
                "Please check your .env file and ensure all dependencies are installed."
            )
            self.multiagent_system = None

            print("\n💡 Troubleshooting:")
            print("1. Ensure OPENAI_API_KEY is set in .env file")
            print("2. Ensure Confluence credentials are set")
            print("3. Install dependencies: pip install -r requirements.txt")

    def process_user_input(self, user_input: str) -> Optional[str]:
        """Process user input through the multiagent system"""

        if not self.multiagent_system:
            return "❌ System not available. Please restart the chatbot."

        try:
            max_iterations = 3
            current_query = user_input
            last_reason = ""

            for _ in range(max_iterations):
                # Process through multiagent system
                result = self.multiagent_system.process_query(current_query)

                if not result.get("success", False):
                    error_msg = result.get("error", "Unknown error")
                    return (
                        "🤖 I apologize, but I encountered an issue processing your request.\n"
                        "Please try rephrasing your question or contact our support team directly.\n"
                        f"Technical details: {error_msg}"
                    )

                response = result.get("response", "No response generated")

                # Evaluate alignment if evaluator is available
                passes = True
                reason = ""
                if self.evaluator_llm is not None:
                    try:
                        prompt = ChatPromptTemplate.from_messages(
                            [
                                (
                                    "system",
                                    "You are an evaluation agent. Decide if the assistant's response fully addresses the user's query."
                                    " Respond ONLY in JSON with keys: passes (true/false) and reason (short).",
                                ),
                                (
                                    "human",
                                    "User query: {query}\nAssistant response: {answer}\nJudge strictly: does the response directly solve or answer the query without missing critical parts?",
                                ),
                            ]
                        )
                        chain = prompt | self.evaluator_llm
                        res = chain.invoke({"query": user_input, "answer": response})
                        content = getattr(res, "content", str(res))
                        import json as _json

                        try:
                            data = _json.loads(content)
                            passes = bool(data.get("passes", False))
                            reason = str(data.get("reason", ""))
                        except Exception:
                            # Heuristic fallback if JSON parsing fails
                            lowered = content.lower()
                            passes = "true" in lowered and "false" not in lowered
                            reason = content[:200]
                    except Exception:
                        # If evaluation fails, accept first response
                        passes = True

                if passes:
                    # Store in conversation history and return
                    agent = result.get("selected_agent", "unknown")
                    confidence = result.get("confidence", 0.0)
                    self.conversation_history.append(
                        {
                            "user": user_input,
                            "assistant": response,
                            "agent": agent,
                            "confidence": confidence,
                            "timestamp": datetime.now().isoformat(),
                        }
                    )
                    return response

                # If not passing, try to refine query via intent analysis rewrite
                last_reason = reason
                try:
                    if (
                        getattr(self.multiagent_system, "intent_analysis", None)
                        is not None
                    ):
                        ia = self.multiagent_system.intent_analysis.analyze_intent(
                            current_query, {}, []
                        )
                        rewritten = ia.get("rewritten_query", current_query)
                        current_query = rewritten
                    # Nudge the system with evaluator feedback
                    current_query = (
                        f"{current_query}\n(Note: Improve to address: {last_reason})"
                    )
                except Exception:
                    # If rewrite fails, retry original query
                    current_query = current_query

            # If all attempts failed, return the last response with note
            return (
                "🤖 I'm sorry, I couldn't fully address your request after several attempts.\n"
                f"Reason: {last_reason or 'Evaluation did not pass.'}"
            )

        except Exception as e:
            return (
                "🤖 I apologize, but I encountered an issue processing your request.\n"
                "Please try rephrasing your question or contact our support team directly.\n"
                f"Technical details: {str(e)}"
            )

    def run(self):
        """Run the interactive chatbot"""
        self.initialize()

        if not self.multiagent_system:
            return

        while True:
            try:
                # Get user input
                user_input = input("\n💬 Ask me anything: ").strip()

                # Check for quit command
                if user_input.lower() in ["quit", "exit", "bye", "q"]:
                    print("\n👋 Thank you for using Rapid Agents! Goodbye!")
                    break

                if not user_input:
                    print("Please enter a question or type 'quit' to exit.")
                    continue

                print("\n🤖 Analyzing your question...")

                # Process the query
                response = self.process_user_input(user_input)

                if response:
                    print(f"\n{response}")

            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                print("Please try again or type 'quit' to exit.")


def main():
    """Main function"""
    chatbot = ChatbotInterface()
    chatbot.run()


if __name__ == "__main__":
    main()
