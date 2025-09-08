#!/usr/bin/env python3
"""
Simple web chatbot without complex workflow - just direct agent calls
"""

import sys
import os
import logging
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from agents.core.rag_tools import RAGTools
from agents.specialists.technical_support import TechnicalSupportAgent
from langchain_openai import ChatOpenAI
from config.settings import settings

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize simple system
try:
    llm = ChatOpenAI(
        model="gpt-3.5-turbo", temperature=0.1, api_key=settings.openai_api_key
    )
    rag_tools = RAGTools()
    tools = rag_tools.get_tools()
    technical_agent = TechnicalSupportAgent(llm, tools)
    logger.info("✅ Simple system initialized")
except Exception as e:
    logger.error(f"❌ Failed to initialize: {e}")
    technical_agent = None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        user_message = data.get("message", "").strip()

        if not user_message:
            return jsonify({"error": "Empty message", "success": False}), 400

        if not technical_agent:
            return jsonify({"error": "System not available", "success": False}), 500

        logger.info(f"📨 Processing: {user_message}")

        # Direct call to technical support agent
        response = technical_agent.process_query(user_message)

        return jsonify(
            {
                "message": response,
                "agent": "technical_support",
                "confidence": 0.8,
                "intent": "technical",
                "timestamp": datetime.now().isoformat(),
                "success": True,
            }
        )

    except Exception as e:
        logger.error(f"❌ Chat failed: {e}")
        return jsonify({"error": str(e), "success": False}), 500


@app.route("/api/health")
def health():
    return jsonify(
        {
            "status": "healthy",
            "system": technical_agent is not None,
            "timestamp": datetime.now().isoformat(),
        }
    )


if __name__ == "__main__":
    print("🚀 Starting Simple Rapid Agents Web Interface")
    print("🌐 Web address: http://localhost:5000")

    if technical_agent:
        print("✅ Technical support agent ready")
    else:
        print("❌ Agent not available")

    app.run(host="0.0.0.0", port=5000, debug=True)
