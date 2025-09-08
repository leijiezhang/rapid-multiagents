# Real Dataset Sources for Multiagent Customer Service System

This document lists verified, high-quality datasets that you can download manually for training your multiagent system.

## 🎯 **High Priority Datasets**

### 1. **Customer Service Conversations**

#### **ABCD (Action-Based Conversations Dataset)**
- **Source**: HuggingFace Datasets
- **Dataset ID**: `abcd_dataset` 
- **URL**: https://huggingface.co/datasets/abcd
- **Description**: 10,000+ human-to-human customer service dialogues with 55 distinct user intents
- **Size**: ~50MB
- **Format**: JSON
- **Use Case**: Train conversation flow and intent recognition
- **Download Command**: `huggingface-cli download abcd`

#### **MultiWOZ 2.2**
- **Source**: HuggingFace Datasets  
- **Dataset ID**: `multi_woz_v22`
- **URL**: https://huggingface.co/datasets/multi_woz_v22
- **Description**: 10,000+ multi-domain task-oriented dialogues
- **Size**: ~100MB
- **Format**: JSON
- **Use Case**: Multi-domain conversation handling
- **Download Command**: `huggingface-cli download multi_woz_v22`

#### **Schema-Guided Dialogue (SGD)**
- **Source**: Google Research
- **Dataset ID**: `schema_guided_dialogue`
- **URL**: https://huggingface.co/datasets/schema_guided_dialogue
- **Description**: 16,000+ multi-domain conversations across 16 domains
- **Size**: ~200MB
- **Format**: JSON
- **Use Case**: Scalable multi-domain agents

### 2. **Customer Support Tickets**

#### **Banking77**
- **Source**: HuggingFace Datasets
- **Dataset ID**: `banking77`
- **URL**: https://huggingface.co/datasets/banking77
- **Description**: 13,083 customer service queries from banking domain with 77 intents
- **Size**: ~5MB
- **Format**: CSV/JSON
- **Use Case**: Intent classification for financial services
- **Download Command**: `huggingface-cli download banking77`

#### **CLINC150**
- **Source**: HuggingFace Datasets
- **Dataset ID**: `clinc_oos`
- **URL**: https://huggingface.co/datasets/clinc_oos
- **Description**: 23,700 queries covering 150 intents across 10 domains
- **Size**: ~10MB
- **Format**: JSON
- **Use Case**: Out-of-scope detection and multi-domain intent classification

### 3. **FAQ & Question Answering**

#### **SQuAD 2.0**
- **Source**: HuggingFace Datasets
- **Dataset ID**: `squad_v2`
- **URL**: https://huggingface.co/datasets/squad_v2
- **Description**: 150,000+ questions with both answerable and unanswerable questions
- **Size**: ~50MB
- **Format**: JSON
- **Use Case**: Reading comprehension and FAQ answering
- **Download Command**: `huggingface-cli download squad_v2`

#### **Natural Questions**
- **Source**: HuggingFace Datasets
- **Dataset ID**: `natural_questions`
- **URL**: https://huggingface.co/datasets/natural_questions
- **Description**: Real questions from Google search with Wikipedia answers
- **Size**: ~500MB
- **Format**: JSON
- **Use Case**: Real-world question answering

## 🎯 **Medium Priority Datasets**

### 4. **Account Management & Financial**

#### **Consumer Complaints Database**
- **Source**: Consumer Financial Protection Bureau
- **Dataset ID**: `cfpb_complaints`
- **URL**: https://www.consumerfinance.gov/data-research/consumer-complaints/
- **Description**: Real consumer complaints about financial products and services
- **Size**: ~200MB
- **Format**: CSV
- **Use Case**: Account management and complaint resolution
- **Manual Download**: Visit URL and download CSV

#### **Credit Card Fraud Detection**
- **Source**: Kaggle
- **Dataset ID**: `creditcardfraud`
- **URL**: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud
- **Description**: Credit card transaction data with fraud labels
- **Size**: ~150MB
- **Format**: CSV
- **Use Case**: Financial risk assessment

### 5. **Technical Support**

#### **Stack Overflow Questions**
- **Source**: HuggingFace Datasets
- **Dataset ID**: `stack_overflow_questions`
- **URL**: https://huggingface.co/datasets/stack_overflow_questions
- **Description**: Programming questions and answers
- **Size**: ~1GB
- **Format**: JSON
- **Use Case**: Technical support patterns
- **Download Command**: `huggingface-cli download stack_overflow_questions`

## 🎯 **Alternative Sources**

### **Kaggle Datasets** (Require Kaggle Account)
1. **Customer Service Tickets**: https://www.kaggle.com/datasets/suraj520/customer-support-ticket-dataset
2. **E-commerce Support**: https://www.kaggle.com/datasets/thoughtvector/customer-support-on-twitter
3. **Chatbot Training**: https://www.kaggle.com/datasets/grafstor/simple-dialogs-for-chatbot

### **GitHub Repositories with Datasets**
1. **Customer Service Chatbot**: https://github.com/microsoft/DialoGPT
2. **Support Ticket Classification**: https://github.com/explosion/projects/tree/v3/tutorials/textcat_gpt3_5
3. **FAQ Datasets**: https://github.com/sebastianruder/NLP-progress/blob/master/english/question_answering.md

## 📋 **Download Instructions**

### **Method 1: HuggingFace CLI (Recommended)**
```bash
# Install HuggingFace CLI
pip install huggingface_hub

# Download specific datasets
huggingface-cli download abcd --local-dir data/raw/customer_service/abcd/
huggingface-cli download banking77 --local-dir data/raw/customer_service/banking77/
huggingface-cli download squad_v2 --local-dir data/raw/faq/squad_v2/
```

### **Method 2: Python Script**
```python
from datasets import load_dataset

# Load and save datasets
abcd = load_dataset("abcd")
abcd.save_to_disk("data/raw/customer_service/abcd/")

banking77 = load_dataset("banking77")
banking77.save_to_disk("data/raw/customer_service/banking77/")
```

### **Method 3: Direct Download**
1. Visit the HuggingFace dataset page
2. Click "Files and versions" tab
3. Download the data files directly

## 🎯 **Recommended Download Order**

**Start with these 4 datasets:**
1. **ABCD** - Core customer service conversations
2. **Banking77** - Intent classification examples  
3. **SQuAD 2.0** - FAQ and Q&A training
4. **Consumer Complaints** - Real account management scenarios

These will give you:
- ~250MB of high-quality training data
- Multiple domains (customer service, banking, Q&A)
- Various formats (conversations, intents, complaints)
- Real-world examples from actual customer interactions

## 📊 **Dataset Organization**

Once downloaded, organize them like this:
```
data/raw/
├── customer_service/
│   ├── abcd/
│   ├── banking77/
│   └── multi_woz_v22/
├── faq/
│   ├── squad_v2/
│   └── natural_questions/
├── account_management/
│   └── cfpb_complaints/
└── technical_support/
    └── stack_overflow_questions/
```

## 🚀 **Next Steps After Download**

1. **Validate Downloads**: Check file sizes and formats
2. **Data Exploration**: Examine structure and content
3. **Preprocessing**: Clean and standardize formats
4. **Integration**: Load into your multiagent system
5. **Training**: Use for agent training and testing
