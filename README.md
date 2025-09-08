# Rapid Agents - Multiagent Customer Service System

A comprehensive multiagent system designed to serve customers through intelligent agent coordination and real-time data integration.

## 🏗️ System Architecture

### Overview
The Rapid Agents system uses a sophisticated pipeline with specialized agents that intelligently route queries and provide accurate responses using your Confluence documentation.

![Architecture Diagram](docs/images/architecture.svg)

### Workflow Sequence
Here's how a technical query (like "person detector update history") flows through the system:

![Workflow Sequence](docs/images/workflow-sequence.svg)

## 🤖 Agent Specialists

- **🔬 Technical Support**: Handles AI/ML issues, detection systems, technical problems (uses Confluence only)
- **💰 Account Management**: Billing, subscriptions, account changes (uses online search)
- **🔐 Access Systems**: Login issues, permissions, user management (uses online search)
- **🏢 Customer Service**: General inquiries, complaints, information requests (uses online search)
- **🎯 Orchestrator**: Intelligent routing (no search tools, routing only)

## 🚀 Usage Examples

### Technical Support Queries (Uses Confluence)
```
"Can you help me check the person detector update history in confluence page?"
"What are the latest AI model improvements?"
"Show me the technical documentation for the detection system"
```

### Account Management Queries
```
"I need help with my billing"
"How do I upgrade my subscription?"
"Can you explain my invoice?"
```

### Access System Queries
```
"I can't log into my account"
"How do I reset my password?"
"What permissions do I have?"
```

### General Customer Service
```
"What are your business hours?"
"How do I contact support?"
"I have a complaint about the service"
```

## 📚 Documentation

- **[Complete Architecture Guide](ARCHITECTURE.md)** - Detailed system architecture and components
- **[Solution Summary](SOLUTION_SUMMARY.md)** - Recent fixes and improvements
- **[Mermaid Diagrams](docs/)** - Source files for architecture diagrams

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Confluence Connection
```bash
# Copy the example configuration
cp config_example.env .env

# Edit .env with your credentials
nano .env
```

### 3. Set Up Your Confluence Credentials

You have two authentication options:

#### Option A: API Token (Recommended)
1. Go to your Atlassian account settings: https://id.atlassian.com/manage-profile/security/api-tokens
2. Create a new API token
3. In your `.env` file:
```
CONFLUENCE_URL=https://your-company.atlassian.net
CONFLUENCE_USERNAME=your-email@company.com
CONFLUENCE_API_TOKEN=your-api-token-here
```

#### Option B: Username/Password
In your `.env` file:
```
CONFLUENCE_URL=https://your-company.atlassian.net
CONFLUENCE_USERNAME=your-username
CONFLUENCE_PASSWORD=your-password
```

### 4. Index Confluence Content
```bash
# Index your Confluence pages for technical support
python examples/confluence_indexer.py
```

### 5. Run the Multiagent System
```bash
# Start the interactive chatbot
python web_chatbot.py

# Or run the multiagent system directly
python agents/multiagent_system.py
```

## 💬 Web Chatbot

Run the web UI and chat with the multiagent system in your browser.

```bash
python web_chatbot.py
# Open http://localhost:5000
```

The web app uses assets from `frontend/templates` and `frontend/static`. You can customize styles in `frontend/static/css/style.css`.

### Web UI (screenshot)


![Web Chatbot UI](docs/images/web-chatbot.png)

### 6. Test Confluence Connection (Optional)
```bash
cd integrations
python confluence_connector.py
```

## Project Structure

```
rapid-agents/
├── agents/                    # Multiagent system components
│   ├── core/                 # Core components (RAG tools, data loader)
│   ├── specialists/          # Specialist agents (technical, customer service, etc.)
│   └── multiagent_system.py  # Main system orchestrator
├── config/                    # Configuration management
├── data/                      # Data storage and processed documents
│   └── confluence/
│       └── confluence_index.db  # SQLite database with Confluence content
├── docs/                      # Architecture diagrams and documentation
│   └── archive/               # Historical notes (kept for reference)
├── examples/                  # Example utilities (e.g., confluence indexer)
│   └── confluence_indexer.py
├── frontend/                  # Web UI assets
│   ├── templates/             # Jinja templates
│   └── static/                # CSS/JS assets
├── integrations/              # External system connectors (Confluence, etc.)
├── mcp/                       # MCP-related scripts and config
│   ├── start_mcp.py
│   └── mcp_config.json
├── scripts/                   # Helper scripts
├── tests/                     # Test scripts
├── ARCHITECTURE.md            # Detailed architecture documentation
├── SOLUTION_SUMMARY.md        # Recent fixes and improvements
└── web_chatbot.py            # Web interface entrypoint
```

## Security Notes

- **Never commit your `.env` file** - it contains sensitive credentials
- Use API tokens instead of passwords when possible
- Consider using environment variables in production
- Regularly rotate your API tokens

## Next Steps

1. Test your Confluence connection
2. Explore your available spaces and pages
3. Set up the multiagent system core components
4. Configure additional data sources

## Troubleshooting

### Multiagent System Issues

#### Technical Queries Not Using Confluence
**Symptoms**: System uses online search instead of Confluence for technical queries

**Solution**: Check these log messages:
```
✅ 🎯 Orchestrator created with NO search tools - routing only
✅ 🚫 Technical support agent does NOT have access to search_online
✅ ✅ Using agent executor with confluence search tools
```

**If missing**: The recent fixes should resolve this automatically.

#### Confluence Database Issues
**Symptoms**: "Confluence documentation index not available"

**Solution**:
```bash
# Re-index your Confluence content
python examples/confluence_indexer.py

# Check if database exists
ls -la data/confluence/confluence_index.db
```

#### Agent Routing Problems
**Symptoms**: Queries go to wrong agent

**Check**: Look for intent analysis in logs:
```
🔍 Intent Analysis Specialist analyzing: 'your query'
Intent: technical_support (should match query type)
🎯 Orchestrator routed to: technical_support
```

### Connection Issues
- Verify your Confluence URL (should include https://)
- Check if your credentials are correct
- Ensure your account has proper permissions
- For Confluence Cloud, make sure you're using the correct URL format

### Common URL Formats
- Confluence Cloud: `https://your-company.atlassian.net`
- Confluence Server: `https://confluence.your-company.com`

### Performance Issues
- **Slow responses**: Check if Confluence database needs rebuilding
- **Memory usage**: Large Confluence databases may require more RAM
- **API limits**: Confluence API has rate limits for live searches
