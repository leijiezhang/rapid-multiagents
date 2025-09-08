# Confluence Integration

This directory contains all Confluence-related integration tools for the Rapid Agents multiagent system.

## 📁 Directory Structure

```
integrations/confluence/
├── __init__.py              # Package initialization
├── connector.py             # Simple Confluence API connector
├── space_finder.py          # Advanced space discovery tool
├── data_extractor.py        # Comprehensive data extraction
└── README.md               # This file
```

## 🔧 Components

### 1. **connector.py** - Simple Confluence Connector
- Basic Confluence API operations
- Authentication handling (API token + username/password)
- Space listing, page retrieval, content search
- HTML content cleaning

### 2. **space_finder.py** - Enhanced Space Discovery
- Multiple discovery methods for finding all spaces
- Personal space detection (handles ~username format)
- User content search to find spaces containing your documents
- Comprehensive space permissions checking

### 3. **data_extractor.py** - Data Extraction & Analysis
- Full space analysis with content classification
- Content type detection (FAQ, guides, processes, etc.)
- Export functionality for individual spaces
- Comprehensive reporting with CSV summaries

## 🚀 Usage

### Quick Connection Test
```bash
# Test basic connection
source venv/bin/activate
python integrations/confluence/connector.py
```

### Find All Spaces (Including Hidden/Personal)
```bash
# Comprehensive space discovery
python integrations/confluence/space_finder.py
```

### Extract and Analyze Data
```bash
# Full data extraction and analysis
python integrations/confluence/data_extractor.py
```

## 📊 Output Files

All output files are saved to `data/raw/confluence/`:

- `confluence_discovery_results.json` - Space discovery results
- `confluence_analysis_report.json` - Full analysis report  
- `confluence_spaces_summary.csv` - Quick CSV summary
- `{SPACE_KEY}_export.json` - Individual space exports

## 🔑 Authentication

Make sure your `.env` file contains:
```
CONFLUENCE_URL=https://rapidglobal.atlassian.net
CONFLUENCE_USERNAME=your-email@company.com
CONFLUENCE_API_TOKEN=your-api-token
```

## 📋 Content Classification

The system automatically classifies content into:
- **FAQ** - Questions and answers
- **Process** - Workflows and procedures  
- **Guide** - Tutorials and manuals
- **Troubleshooting** - Error resolution
- **Policy** - Rules and compliance
- **Overview** - Summary pages
- **Documentation** - General documentation

## 🎯 Next Steps

1. **Run space_finder.py** to discover all your spaces
2. **Check the results** for your personal spaces (Leijie/LJ content)
3. **Run data_extractor.py** to analyze and extract data
4. **Review the reports** to understand your knowledge base structure
