#!/usr/bin/env python3
"""
Start MCP-Atlassian Server
Script to start the MCP-Atlassian server with environment variables from .env file
"""

import os
import subprocess
import sys
from pathlib import Path
from config.settings import settings


def start_mcp_server():
    """Start the MCP-Atlassian server with environment variables"""

    print("🚀 Starting MCP-Atlassian Server")
    print("=" * 50)

    # Check if credentials are available (try both naming conventions)
    base_url = settings.atlassian_base_url or settings.confluence_url
    email = settings.atlassian_email or settings.confluence_username
    api_token = settings.atlassian_api_token or settings.confluence_api_token

    if not base_url:
        print("❌ ATLASSIAN_BASE_URL or CONFLUENCE_URL not found in .env file")
        return False

    if not email:
        print("❌ ATLASSIAN_EMAIL or CONFLUENCE_USERNAME not found in .env file")
        return False

    if not api_token:
        print("❌ ATLASSIAN_API_TOKEN or CONFLUENCE_API_TOKEN not found in .env file")
        return False

    print("✅ Found Atlassian credentials in .env file")
    print(f"📍 URL: {base_url}")
    print(f"👤 User: {email}")
    print(f"🔑 Token: ***{api_token[-4:]}")

    # Set environment variables for MCP server
    env_vars = os.environ.copy()
    env_vars.update(
        {
            "ATLASSIAN_BASE_URL": base_url,
            "ATLASSIAN_EMAIL": email,
            "ATLASSIAN_API_TOKEN": api_token,
            "ATLASSIAN_PRODUCTS": "confluence,jira",
        }
    )

    print("\n🔄 Starting MCP server...")

    try:
        # Check if mcp-atlassian is installed (locally or globally)
        local_path = Path("node_modules/.bin/mcp-atlassian")

        if local_path.exists():
            print("✅ Found mcp-atlassian (local installation)")
            mcp_command = ["./node_modules/.bin/mcp-atlassian"]
        else:
            # Check global installation
            result = subprocess.run(
                ["which", "mcp-atlassian"], capture_output=True, text=True
            )

            if result.returncode == 0:
                print("✅ Found mcp-atlassian (global installation)")
                mcp_command = ["mcp-atlassian"]
            else:
                # Try npx as fallback
                print("✅ Using npx to run mcp-atlassian")
                mcp_command = ["npx", "mcp-atlassian"]

        # Start the MCP server
        print("🚀 Starting MCP server on port 3000...")
        print("Press Ctrl+C to stop the server")
        print("-" * 50)

        # Use the detected command
        command = mcp_command + ["--port", "3000"]
        process = subprocess.run(
            command,
            env=env_vars,
            cwd=str(Path.cwd()),
        )

        return True

    except KeyboardInterrupt:
        print("\n🛑 MCP server stopped")
        return True
    except Exception as e:
        print(f"❌ Failed to start MCP server: {e}")
        return False


def main():
    """Main function"""
    print("This script will start the MCP-Atlassian server using your .env credentials")
    print("\nPrerequisites:")
    print("1. Node.js installed")
    print("2. mcp-atlassian package installed: npm install -g mcp-atlassian")
    print("3. Credentials in .env file (✅ you already have this)")

    choice = input("\nStart MCP server? (y/n): ").lower()
    if choice == "y":
        start_mcp_server()
    else:
        print("Setup cancelled")


if __name__ == "__main__":
    main()
