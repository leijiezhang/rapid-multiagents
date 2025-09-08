# 🏗️ Rapid Agents Multiagent System Architecture

## 🎯 System Overview

The Rapid Agents system is a sophisticated multiagent customer service platform that intelligently routes queries to specialized agents based on intent analysis.

## 📊 Core Architecture

### 🔄 Processing Pipeline

```
User Query → Intent Analysis → Orchestration → Specialist Agent → Response Synthesis → Final Aggregation → User Response
```

## 🤖 Agent Components

### 1. **Intent Analysis Agent**
- **Purpose**: Analyzes user queries and determines intent
- **Tools**: General search tools for context understanding
- **Output**: Intent classification, confidence score, query rewriting

### 2. **Orchestrator Agent** 🎯
- **Purpose**: Routes queries to appropriate specialist agents
- **Tools**: ❌ **NO TOOLS** (routing only)
- **Logic**: Simple intent mapping to agent selection
- **Key Fix**: Removed search tools to prevent interference

### 3. **Specialist Agents**

#### 🔬 Technical Support Agent
- **Handles**: AI/ML issues, detection systems, technical problems
- **Tools**: 
  - ✅ `local_confluence_index` (Confluence database search)
  - ❌ `search_online` (intentionally excluded)
- **Data Source**: 22MB SQLite database with Confluence content
- **Key Content**: Person detector updates, technical documentation

#### 💰 Account Management Agent
- **Handles**: Billing, subscriptions, account changes
- **Tools**: 
  - ✅ `search_online`
  - ✅ `domain_expertise`

#### 🔐 Access Systems Agent
- **Handles**: Login issues, permissions, user management
- **Tools**: 
  - ✅ `search_online`
  - ✅ `domain_expertise`

#### 🏢 Customer Service Agent
- **Handles**: General inquiries, complaints, information requests
- **Tools**: 
  - ✅ `search_online`
  - ✅ `domain_expertise`

### 4. **Response Processing Agents**

#### 📝 Response Synthesis Agent
- **Purpose**: Synthesizes raw information into clean responses
- **Input**: Raw search results from specialist agents
- **Output**: Polished, user-friendly responses

#### 🔗 Final Aggregation Agent
- **Purpose**: Final quality check and response formatting
- **Input**: Synthesized responses
- **Output**: Final user response

## 🛠️ Tools & Data Sources

### 📚 Confluence Database
- **File**: `confluence_index.db` (22MB SQLite)
- **Content**: Technical documentation, person detector updates, system guides
- **Access**: Full-text search with ranking
- **Used By**: Technical Support Agent ONLY

### 🌐 Online Search
- **Purpose**: External information and current updates
- **Used By**: All agents EXCEPT Technical Support
- **Fallback**: When local documentation insufficient

### 🎯 Domain Expertise
- **Purpose**: Specialized knowledge for different domains
- **Used By**: All agents EXCEPT Technical Support

## 🔀 Intent Routing Logic

### Intent Classification → Agent Mapping
```
technical_support     → Technical Support Agent
technical_issue       → Technical Support Agent
account_management    → Account Management Agent
access_systems       → Access Systems Agent
access_issue          → Access Systems Agent
customer_service      → Customer Service Agent
general_inquiry       → Customer Service Agent
complaint            → Customer Service Agent
emergency            → Technical Support Agent
feature_request      → Customer Service Agent
```

## 🔧 Key Fixes Applied

### Problem: Using Online Search Instead of Confluence
**Root Cause**: Orchestrator had search tools and wrong intent mapping

**Solutions**:
1. ✅ **Removed tools from Orchestrator** - Now routing-only
2. ✅ **Fixed intent mapping** - Added "technical_support" → "technical_support"
3. ✅ **Enhanced Technical Support** - Better tool validation and fallbacks
4. ✅ **Tool restrictions** - Technical Support gets ONLY Confluence search

## 📈 Workflow States

### AgentState Structure
```python
{
    "query": str,                    # User's original/rewritten query
    "intent": Dict[str, Any],        # Intent analysis results
    "routing_decision": Dict,        # Orchestrator routing decision
    "selected_agent": str,           # Chosen specialist agent
    "agent_response": str,           # Raw agent response
    "raw_information": str,          # Unprocessed search results
    "ranked_results": str,           # Re-ranked results
    "synthesized_response": str,     # Final polished response
    "confidence": float,             # Overall confidence score
    "sources": List[Dict],           # Source references
    "context": Dict[str, Any],       # Additional context
    "messages": List[Any]            # Chat history
}
```

## 🎯 Success Metrics

### For Technical Queries (e.g., Person Detector Updates)
- ✅ **Correct Routing**: Query routes to Technical Support Agent
- ✅ **Tool Usage**: Uses `local_confluence_index` (NOT `search_online`)
- ✅ **Content Quality**: Returns actual Confluence documentation
- ✅ **Response Accuracy**: Finds specific pages like "Person detector update on 4th Nov. 2024"

## 🔍 Monitoring & Debugging

### Key Log Messages to Watch
```
🎯 Orchestrator created with NO search tools - routing only
🚫 Technical support agent does NOT have access to search_online
✅ Using agent executor with confluence search tools
✅ Found X confluence documents
```

### Red Flags
```
❌ Invoking: search_online (from any agent for technical queries)
❌ local_confluence_index tool not available
❌ Orchestrator routing failed
```

## 🚀 Performance Characteristics

- **Response Time**: ~3-5 seconds for complex technical queries
- **Accuracy**: High for technical queries with Confluence content
- **Scalability**: Handles multiple concurrent requests
- **Reliability**: Fallback mechanisms for agent failures

## 🔮 Future Enhancements

1. **Dynamic Tool Assignment**: Runtime tool configuration
2. **Advanced Intent Models**: ML-based intent classification
3. **Multi-modal Support**: Image and document analysis
4. **Real-time Learning**: Continuous improvement from interactions
