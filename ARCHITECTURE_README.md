# Rapid Agents Architecture (with Evaluation Loop)

Below is the current system architecture as a Mermaid diagram. Render it with a Mermaid-capable viewer (e.g., GitHub, VS Code Mermaid preview, docs tools).

```mermaid
graph TB
    subgraph "USER INTERFACE LAYER"
        A["👤 USER QUERY<br/>Web Interface / API"]
    end

    subgraph "INTENT & ROUTING LAYER"
        B["🧠 INTENT ANALYSIS AGENT<br/>LLM-based Query Understanding<br/>Query Rewriting & Classification"]
        C["🎯 ORCHESTRATOR AGENT<br/>Intelligent Routing System<br/>Agent Selection Logic"]
    end

    subgraph "SPECIALIST AGENTS LAYER"
        D["🛡️ RAPID DOCUMENT CHECK<br/>Safety & Compliance<br/>Well-being Guidelines<br/>Emergency Protocols"]
        E["🎓 SAFETY COLLEGE<br/>Course Services<br/>Training Programs<br/>Certifications"]
        F["🔬 TECHNICAL SUPPORT<br/>AI/ML Systems<br/>Detection Algorithms<br/>Technical Documentation"]
        G["💰 ACCOUNT MANAGEMENT<br/>Billing & Subscriptions<br/>Payment Processing<br/>Account Changes"]
        H["🔐 ACCESS SYSTEMS<br/>Login & Authentication<br/>Permissions Management<br/>Security Protocols"]
        I["🏢 CUSTOMER SERVICE<br/>General Inquiries<br/>Information Requests<br/>Basic Support"]
    end

    subgraph "DATA SOURCES LAYER"
        J["📚 CONFLUENCE DATABASE<br/>confluence_index.db (22MB)<br/>Full-Text Search<br/>SQLite FTS"]
        K["🌐 ONLINE SEARCH API<br/>External Information<br/>Current Updates<br/>Live Data"]
        L["🎯 DOMAIN EXPERTISE<br/>Specialized Knowledge<br/>Best Practices<br/>Procedures"]
    end

    subgraph "RESPONSE PROCESSING LAYER"
        M["✨ FINAL AGGREGATION AGENT<br/>Response Polishing<br/>Quality Assurance<br/>Professional Formatting"]
        N["📊 RE-RANKING AGENT<br/>(Available but Unused)<br/>Result Relevance Scoring"]
        O["💬 RESPONSE SYNTHESIS AGENT<br/>(Available but Unused)<br/>Content Synthesis"]
    end

    subgraph "EVALUATION LAYER"
        Q{"✅ EVALUATION AGENT<br/>Does response solve the query?"}
    end

    subgraph "OUTPUT LAYER"
        P["📝 POLISHED RESPONSE<br/>User-Friendly Format<br/>Professional Presentation"]
    end

    A --> B
    B --> C

    C -->|Safety/Compliance| D
    C -->|Course/Training| E
    C -->|Technical/AI| F
    C -->|Billing/Account| G
    C -->|Login/Access| H
    C -->|General/Default| I

    D --> J
    E --> J
    F --> J
    G --> K
    H --> K
    I --> K

    D --> M
    E --> M
    F --> M
    G --> M
    H --> M
    I --> M

    M --> Q
    Q -- Yes --> P
    Q -- No --> B

    style A fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style B fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style C fill:#fff3e0,stroke:#e65100,stroke-width:3px
    style D fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    style E fill:#e3f2fd,stroke:#0d47a1,stroke-width:2px
    style F fill:#fff8e1,stroke:#ff6f00,stroke-width:2px
    style G fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    style H fill:#f1f8e9,stroke:#33691e,stroke-width:2px
    style I fill:#e0f2f1,stroke:#004d40,stroke-width:2px
    style J fill:#e8eaf6,stroke:#283593,stroke-width:3px
    style K fill:#f9fbe7,stroke:#827717,stroke-width:2px
    style L fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    style M fill:#fce4ec,stroke:#ad1457,stroke-width:3px
    style N fill:#f5f5f5,stroke:#757575,stroke-width:1px
    style O fill:#f5f5f5,stroke:#757575,stroke-width:1px
    style P fill:#e8f5e8,stroke:#2e7d32,stroke-width:3px
    style Q fill:#fffde7,stroke:#f57f17,stroke-width:3px
```

## Notes
- Source of truth: `agents/multiagent_system.py` and `agents/specialists/`.
- The Evaluation Agent loop is implemented in `chatbot.py` and `web_chatbot.py` (up to 3 attempts with query rewriting when needed).
