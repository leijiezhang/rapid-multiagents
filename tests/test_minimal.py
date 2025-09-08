#!/usr/bin/env python3
"""
Minimal test to see exactly what breaks when processing 'hi'
"""

import sys
import os
import logging

sys.path.insert(0, os.path.dirname(__file__))

# Enable all logging to see what's happening
logging.basicConfig(level=logging.DEBUG)


def test_minimal():
    """Test the absolute minimum to see what breaks"""

    print("🔍 MINIMAL TEST - WHAT BREAKS WITH 'hi'")
    print("=" * 50)

    try:
        print("1. Import test...")
        from agents.multiagent_system import RapidAgentsSystem

        print("   ✅ Import successful")

        print("2. System creation test...")
        system = RapidAgentsSystem()
        print("   ✅ System created")

        print("3. Processing 'hi' query...")
        result = system.process_query("hi")
        print("   ✅ Query processed")

        print("4. Result analysis...")
        print(f"   Success: {result.get('success', False)}")
        print(f"   Response: {result.get('response', 'No response')}")
        print(f"   Error: {result.get('error', 'No error')}")

        if result.get("success"):
            print("🎉 SYSTEM WORKS!")
        else:
            print(f"❌ SYSTEM FAILED: {result.get('error')}")

    except Exception as e:
        print(f"❌ CRITICAL FAILURE: {e}")
        print(f"❌ Error type: {type(e).__name__}")
        import traceback

        print("\n📋 Full traceback:")
        traceback.print_exc()


if __name__ == "__main__":
    test_minimal()
