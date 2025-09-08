# Rapid Agents Documentation

This directory contains architecture diagrams and documentation for the Rapid Agents multiagent system.

## 📊 Architecture Diagrams

### Mermaid Source Files
- **[architecture-overview.mmd](architecture-overview.mmd)** - Complete system architecture overview
- **[workflow-sequence.mmd](workflow-sequence.mmd)** - Sequence diagram showing query processing flow  
- **[processing-pipeline.mmd](processing-pipeline.mmd)** - Detailed processing pipeline with all stages

### How to Use These Diagrams

#### In GitHub/GitLab
These `.mmd` files will render automatically as diagrams when viewed in GitHub or GitLab.

#### In Documentation Tools
Copy the content of these files into any documentation tool that supports Mermaid diagrams:
- Notion
- Confluence
- GitBook
- MkDocs
- Docusaurus

#### Generate Images
To convert to images, you can use:
```bash
# Install mermaid-cli
npm install -g @mermaid-js/mermaid-cli

# Generate PNG images
mmdc -i architecture-overview.mmd -o architecture-overview.png
mmdc -i workflow-sequence.mmd -o workflow-sequence.png
mmdc -i processing-pipeline.mmd -o processing-pipeline.png
```

## 📚 Related Documentation

- **[Main README](../README.md)** - Quick start and usage guide
- **[Architecture Guide](../ARCHITECTURE.md)** - Detailed technical architecture
- **[Solution Summary](../SOLUTION_SUMMARY.md)** - Recent fixes and improvements

## 🎯 Key Features Shown in Diagrams

1. **Intelligent Routing** - How queries are analyzed and routed to the right specialist
2. **Tool Separation** - Technical Support uses only Confluence, others use online search
3. **Response Processing** - Multi-stage response synthesis and aggregation
4. **Data Sources** - Clear separation between Confluence DB and external APIs
