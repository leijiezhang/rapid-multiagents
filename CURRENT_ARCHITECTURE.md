# 🏗️ Rapid Agents Current Architecture (Updated)

## 🎯 **Complete System Architecture**

```
                                    USER QUERY
                                         │
                                         ▼
                              ┌─────────────────────┐
                              │   INTENT ANALYSIS   │
                              │       AGENT         │
                              │   (LLM-based when   │
                              │     available)      │
                              └─────────────────────┘
                                         │
                                         ▼
                              ┌─────────────────────┐
                              │   ORCHESTRATOR      │
                              │       AGENT         │
                              │  (Intelligent       │
                              │    Routing)         │
                              └─────────────────────┘
                                         │
                     ┌───────────────────┼───────────────────┐
                     │                   │                   │
                     ▼                   ▼                   ▼
        ┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐
        │   RAPID DOCUMENT    │ │   SAFETY COLLEGE    │ │   TECHNICAL SUPPORT │
        │    CHECK AGENT      │ │       AGENT         │ │       AGENT         │
        │  🛡️ Safety &       │ │  🎓 Course &        │ │  🔬 AI/ML &         │
        │   Compliance        │ │   Training          │ │   Detection         │
        └─────────────────────┘ └─────────────────────┘ └─────────────────────┘
                     │                   │                   │
                     └───────────────────┼───────────────────┘
                                         │
                     ┌───────────────────┼───────────────────┐
                     │                   │                   │
                     ▼                   ▼                   ▼
        ┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐
        │   ACCOUNT MGMT      │ │   ACCESS SYSTEMS    │ │   CUSTOMER SERVICE  │
        │       AGENT         │ │       AGENT         │ │       AGENT         │
        │  💰 Billing &       │ │  🔐 Login &         │ │  🏢 General         │
        │   Subscriptions     │ │   Permissions       │ │   Support           │
        └─────────────────────┘ └─────────────────────┘ └─────────────────────┘
                                         │
                                         ▼
                              ┌─────────────────────┐
                              │ FINAL AGGREGATION   │
                              │       AGENT         │
                              │  ✨ Response        │
                              │    Polishing        │
                              └─────────────────────┘
                                         │
                                         ▼
                                 POLISHED RESPONSE
```

## 🎯 **Agent Specializations**

### **🛡️ RAPID DOCUMENT CHECK AGENT**
- **Focus**: Safety protocols, compliance documents, well-being guidelines
- **Keywords**: safety, compliance, well-being, protocols, emergency, risk
- **Priority**: Highest priority for safety-related queries
- **Tools**: Confluence database (safety documentation)

### **🎓 SAFETY COLLEGE AGENT** (NEW!)
- **Focus**: Course services, training programs, certifications, education
- **Keywords**: course, training, education, certification, program, enrollment
- **Priority**: High priority for educational queries
- **Tools**: Confluence database (course documentation)

### **🔬 TECHNICAL SUPPORT AGENT**
- **Focus**: AI/ML systems, detection algorithms, technical documentation
- **Keywords**: detector, technical, AI, ML, algorithm, system, bug
- **Priority**: High priority for technical queries
- **Tools**: Confluence database (technical documentation)

### **💰 ACCOUNT MANAGEMENT AGENT**
- **Focus**: Billing, subscriptions, account changes, payments
- **Keywords**: billing, payment, account, subscription, invoice
- **Priority**: Medium priority for financial queries
- **Tools**: Online search, domain expertise

### **🔐 ACCESS SYSTEMS AGENT**
- **Focus**: Login issues, permissions, security, authentication
- **Keywords**: login, password, access, permission, security
- **Priority**: Medium priority for access queries
- **Tools**: Online search, domain expertise

### **🏢 CUSTOMER SERVICE AGENT**
- **Focus**: General inquiries, complaints, information requests
- **Keywords**: Default for unmatched queries
- **Priority**: Default fallback agent
- **Tools**: Online search, domain expertise

## 🔄 **Routing Priority Order**

```
1. 🛡️ Safety & Compliance    → Rapid Document Check Agent
2. 🎓 Course & Training      → Safety College Agent  
3. 🔬 Technical & AI/ML      → Technical Support Agent
4. 💰 Billing & Account      → Account Management Agent
5. 🔐 Login & Access         → Access Systems Agent
6. 🏢 General & Default      → Customer Service Agent
```

## 🛠️ **Tool Configuration**

### **Confluence Database Agents** (Full Content Access)
- **🛡️ Rapid Document Check**: Safety & compliance documentation
- **🎓 Safety College**: Course catalogs & training materials
- **🔬 Technical Support**: Technical & AI/ML documentation

### **Online Search Agents** (External Information)
- **💰 Account Management**: Current billing & subscription info
- **🔐 Access Systems**: Security & authentication resources
- **🏢 Customer Service**: General information & support

### **No Tools Agents** (Routing Only)
- **🎯 Orchestrator**: Pure routing logic, no search capabilities

## 📊 **Data Sources**

### **📚 Confluence Database (22MB SQLite)**
```
confluence_index.db
├── Safety & Compliance Documents    → Rapid Document Check Agent
├── Course & Training Materials      → Safety College Agent
├── Technical & AI/ML Documentation  → Technical Support Agent
└── General Company Information      → All agents
```

### **🌐 Online Search APIs**
- Account management information
- Access system resources
- General support information

## 🚀 **Current Status**

### **✅ ACTIVE COMPONENTS**
- **🧠 Intent Analysis Agent**: LLM-based query understanding
- **🎯 Orchestrator Agent**: Intelligent routing system
- **🛡️ Rapid Document Check Agent**: Safety documentation specialist
- **🎓 Safety College Agent**: Course services specialist (NEW!)
- **🔬 Technical Support Agent**: Technical documentation specialist
- **✨ Final Aggregation Agent**: Response polishing and quality assurance

### **⚠️ AVAILABLE BUT UNUSED**
- **📊 Re-ranking Agent**: Created but not in workflow
- **💬 Response Synthesis Agent**: Created but not in workflow

### **🔧 PARTIALLY ACTIVE**
- **💰 Account Management**: Basic responses (limited online search)
- **🔐 Access Systems**: Basic responses (limited online search)
- **🏢 Customer Service**: Basic responses (limited online search)

## 🎯 **Example Query Routing**

### **Safety Documentation**
```
"Show me the safety protocols" → 🛡️ Rapid Document Check Agent
```

### **Course Information** (NEW!)
```
"What training courses are available?" → 🎓 Safety College Agent
```

### **Technical Support**
```
"Person detector updates" → 🔬 Technical Support Agent
```

### **Account Issues**
```
"Billing questions" → 💰 Account Management Agent
```

## 🚀 **Enhanced Capabilities**

**Your Rapid Agents system now provides comprehensive support for:**

1. **🛡️ Safety & Compliance**: Protocols, regulations, well-being guidelines
2. **🎓 Education & Training**: Courses, certifications, professional development
3. **🔬 Technical Support**: AI/ML systems, detection algorithms, technical docs
4. **💰 Financial Services**: Billing, accounts, subscriptions
5. **🔐 Security Services**: Access, permissions, authentication
6. **🏢 General Support**: Information, guidance, customer service

**The system now covers the complete spectrum of Rapid Global customer needs with specialized agents for safety documentation AND safety education!** 🎯
