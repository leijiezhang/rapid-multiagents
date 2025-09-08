#!/usr/bin/env python3
"""
Test agent creation step by step to find the issue
"""

import sys
import os
import logging

sys.path.insert(0, os.path.dirname(__file__))

# Set up logging to see errors
logging.basicConfig(level=logging.INFO)


def test_agent_creation():
    """Test each component step by step"""

    print("🔍 TESTING AGENT CREATION STEP BY STEP")
    print("=" * 60)

    try:
        print("1. Testing LLM creation...")
        from langchain_openai import ChatOpenAI
        from config.settings import settings

        llm = ChatOpenAI(
            model="gpt-3.5-turbo", temperature=0.1, api_key=settings.openai_api_key
        )
        print("   ✅ LLM created successfully")

        print("2. Testing RAG tools creation...")
        from agents.core.rag_tools import RAGTools

        rag_tools_obj = RAGTools()
        rag_tools = rag_tools_obj.get_tools()
        print(f"   ✅ RAG tools created: {list(rag_tools.keys())}")

        print("3. Testing individual agent creation...")

        # Test technical support agent
        print("   🔄 Testing TechnicalSupportAgent...")
        try:
            from agents.specialists.technical_support import TechnicalSupportAgent

            tech_agent = TechnicalSupportAgent(llm, rag_tools)
            print("   ✅ Technical support agent works!")
        except Exception as e:
            print(f"   ❌ Technical support agent failed: {e}")
            import traceback

            traceback.print_exc()

        # Test customer service agent
        print("   🔄 Testing CustomerServiceAgent...")
        try:
            from agents.specialists.customer_service import CustomerServiceAgent

            cs_agent = CustomerServiceAgent(llm, rag_tools)
            print("   ✅ Customer service agent works!")
        except Exception as e:
            print(f"   ❌ Customer service agent failed: {e}")
            import traceback

            traceback.print_exc()

        # Test account management agent
        print("   🔄 Testing AccountManagementAgent...")
        try:
            from agents.specialists.account_management import AccountManagementAgent

            am_agent = AccountManagementAgent(llm, rag_tools)
            print("   ✅ Account management agent works!")
        except Exception as e:
            print(f"   ❌ Account management agent failed: {e}")
            import traceback

            traceback.print_exc()

        # Test access systems agent
        print("   🔄 Testing AccessSystemsAgent...")
        try:
            from agents.specialists.access_systems import AccessSystemsAgent

            as_agent = AccessSystemsAgent(llm, rag_tools)
            print("   ✅ Access systems agent works!")
        except Exception as e:
            print(f"   ❌ Access systems agent failed: {e}")
            import traceback

            traceback.print_exc()

    except Exception as e:
        print(f"❌ Basic setup failed: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    test_agent_creation()
