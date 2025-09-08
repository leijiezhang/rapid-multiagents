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
            # Process through multiagent system
            result = self.multiagent_system.process_query(user_input)

            if result.get("success", False):
                response = result.get("response", "No response generated")

                # Add metadata for debugging
                agent = result.get("selected_agent", "unknown")
                confidence = result.get("confidence", 0.0)

                # Store in conversation history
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
            else:
                error_msg = result.get("error", "Unknown error")
                return f"🤖 I apologize, but I encountered an issue processing your request.\nPlease try rephrasing your question or contact our support team directly.\nTechnical details: {error_msg}"

        except Exception as e:
            return f"🤖 I apologize, but I encountered an issue processing your request.\nPlease try rephrasing your question or contact our support team directly.\nTechnical details: {str(e)}"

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
