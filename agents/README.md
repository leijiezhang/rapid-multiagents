# Rapid Agents - Multiagent System

Professional customer service multiagent system using LangChain and LangGraph.

## 🏗️ Architecture

```
Customer Query → Intent Analysis → Orchestrator → RAG-enhanced Specialist Agent → Response
```

## 📁 Directory Structure

```
agents/
├── __init__.py              # Package initialization
├── multiagent_system.py     # Main system implementation
└── README.md               # This documentation
```

## 🤖 System Components

### **Intent Analysis Engine**
- Classifies customer queries into categories (technical, account, access, general)
- Determines urgency level (low, medium, high, critical)
- Provides confidence scores and reasoning

### **Orchestrator Agent**
- Intelligent routing based on intent analysis and RAG context
- Uses company knowledge to make informed routing decisions
- Provides reasoning for routing choices
- Handles escalation and complex multi-domain queries

### **Specialist Agents**
- **Customer Service**: General inquiries, FAQ, basic support
- **Technical Support**: System issues, performance, troubleshooting
- **Account Management**: Billing, subscriptions, account changes
- **Access Systems**: Permissions, authentication, user management

### **RAG Integration**
Each specialist agent has access to RAG tools:
- `knowledge_search`: Search all company knowledge with domain filtering
- `confluence_search`: Search specific Confluence spaces
- `case_search`: Find similar past cases and solutions

## 🎯 Data Sources

The system uses your complete knowledge base:
- **442 Confluence pages** across 187 company spaces
- **2,300 training examples** (conversations, FAQ, tickets, accounts)
- **Real customer support data** (predibase dataset)

## 🚀 Usage

### Initialize System
```python
from agents.multiagent_system import RapidAgentsSystem

# Create and initialize
system = RapidAgentsSystem()
system.initialize()  # Uses OPENAI_API_KEY from .env

# Process customer queries
response = system.process_query("I can't log into my account")
print(response['response'])
```

### Command Line Testing
```bash
# Test the complete system
python agents/multiagent_system.py
```

## 📊 Response Format

```json
{
  "query": "Customer's original question",
  "intent_analysis": {
    "intent": "access_issue",
    "urgency": "high", 
    "confidence": 0.85,
    "keywords": ["login", "account", "access"],
    "reasoning": "Clear access-related issue with urgency indicators"
  },
  "selected_agent": "access_systems",
  "response": "Detailed helpful response using company knowledge...",
  "confidence": 0.85,
  "workflow_completed": true,
  "timestamp": "2024-01-XX...",
  "success": true
}
```

## 🔧 Configuration

Required in `.env` file:
```bash
# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-3.5-turbo

# Confluence Configuration  
CONFLUENCE_URL=https://rapidglobal.atlassian.net
CONFLUENCE_USERNAME=your-email@rapidglobal.com
CONFLUENCE_API_TOKEN=your-confluence-token
```

## 🎯 Key Features

- ✅ **Intelligent Intent Classification** - Understands what customers really need
- ✅ **Smart Orchestration** - Routes to the best specialist for each query
- ✅ **RAG-Enhanced Responses** - Uses your actual company knowledge
- ✅ **Domain Expertise** - Specialists trained for specific problem types
- ✅ **Fallback Mechanisms** - Graceful error handling and safe defaults
- ✅ **Performance Tracking** - Confidence scores and success metrics
- ✅ **Scalable Architecture** - Easy to add new agents or capabilities

## 📈 Performance

- **Sub-second routing** to appropriate specialists
- **Context-aware responses** using company-specific knowledge
- **High accuracy** through intent classification and RAG retrieval
- **Robust error handling** with meaningful fallbacks

This system provides production-ready customer service automation using your company's actual knowledge base!
