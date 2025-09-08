#!/usr/bin/env python3
"""
Debug exactly what tools the technical support agent gets
"""

import sys
import os
import logging

sys.path.insert(0, os.path.dirname(__file__))

# Enable logging
logging.basicConfig(level=logging.INFO)


def debug_tools():
    """Debug tool assignment step by step"""

    print("🔍 DEBUGGING TOOL ASSIGNMENT")
    print("=" * 50)

    try:
        from agents.core.rag_tools import RAGTools

        print("1. Testing RAGTools creation...")
        rag_tools_obj = RAGTools()
        print("   ✅ RAGTools created")

        print("2. Testing get_tools for technical_support...")
        tech_tools = rag_tools_obj.get_tools("technical_support")
        print(f"   ✅ Tech tools: {list(tech_tools.keys())}")

        print("3. Testing get_tools for general...")
        general_tools = rag_tools_obj.get_tools("general")
        print(f"   ✅ General tools: {list(general_tools.keys())}")

        print("4. Testing technical support agent creation...")
        from agents.specialists.technical_support import TechnicalSupportAgent
        from langchain_openai import ChatOpenAI
        from config.settings import settings

        llm = ChatOpenAI(
            model="gpt-3.5-turbo", temperature=0.1, api_key=settings.openai_api_key
        )
        tech_agent = TechnicalSupportAgent(llm, tech_tools)
        print("   ✅ Technical support agent created")

        print("5. Checking agent's actual tools...")
        agent_tools = tech_agent.rag_tools
        print(f"   ✅ Agent's tools: {list(agent_tools.keys())}")

        print("6. Testing if local_confluence_index is callable...")
        if "local_confluence_index" in agent_tools:
            tool = agent_tools["local_confluence_index"]
            print(f"   ✅ Tool type: {type(tool)}")
            print(f"   ✅ Tool callable: {callable(tool)}")

            # Test tool invocation
            try:
                result = tool.invoke({"query": "test", "limit": 1})
                print(f"   ✅ Tool invocation works: {result[:100]}...")
            except Exception as e:
                print(f"   ❌ Tool invocation failed: {e}")
        else:
            print("   ❌ local_confluence_index not found in agent tools")

    except Exception as e:
        print(f"❌ Debug failed: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    debug_tools()
