#!/usr/bin/env python3
"""
Simple RAG Engine
Lightweight version using basic similarity without complex dependencies
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import hashlib
import re
from collections import Counter
import math

logger = logging.getLogger(__name__)

class SimpleRAGEngine:
    """
    Simple Retrieval Augmented Generation Engine
    Uses TF-IDF and basic text similarity without heavy dependencies
    """
    
    def __init__(self):
        # Initialize paths
        self.data_dir = Path("data")
        self.raw_dir = self.data_dir / "raw"
        self.processed_dir = self.data_dir / "processed"
        
        # Create directories
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        
        # Document store
        self.documents = []
        self.document_metadata = {}
        self.word_freq = {}
        self.doc_freq = {}
        self.total_docs = 0
        
        # Simple cache
        self.cache = {}
        
        # Performance tracking
        self.query_stats = {
            "total_queries": 0,
            "cache_hits": 0,
            "avg_response_time": 0.0,
        }
        
        logger.info("SimpleRAGEngine initialized")
    
    def initialize(self):
        """Initialize the RAG engine"""
        logger.info("🚀 Initializing Simple RAG Engine...")
        
        try:
            # Load all documents
            self._load_all_documents()
            
            # Build TF-IDF index
            self._build_tfidf_index()
            
            logger.info("✅ Simple RAG Engine fully initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize RAG engine: {e}")
            raise
    
    def _load_all_documents(self):
        """Load documents from all data sources"""
        logger.info("📚 Loading documents from all sources...")
        
        document_count = 0
        
        # 1. Load Confluence data
        document_count += self._load_confluence_documents()
        
        # 2. Load sample datasets
        document_count += self._load_sample_datasets()
        
        # 3. Load real customer support data
        document_count += self._load_customer_support_data()
        
        self.total_docs = len(self.documents)
        logger.info(f"✅ Loaded {document_count} documents total")
    
    def _load_confluence_documents(self) -> int:
        """Load documents from Confluence data"""
        confluence_dir = self.raw_dir / "confluence"
        
        if not confluence_dir.exists():
            logger.warning("No Confluence data found")
            return 0
        
        count = 0
        
        # Load analysis report
        analysis_file = confluence_dir / "confluence_analysis_report.json"
        if analysis_file.exists():
            with open(analysis_file, "r", encoding="utf-8") as f:
                analysis_data = json.load(f)
            
            # Extract documents from spaces
            for space in analysis_data.get("spaces", []):
                for page in space.get("pages", []):
                    if page.get("content_preview"):
                        doc_id = f"confluence_{page['id']}"
                        document = {
                            "id": doc_id,
                            "title": page["title"],
                            "content": page["content_preview"],
                            "source": "confluence",
                            "space_key": space["space_key"],
                            "space_name": space["space_name"],
                            "content_type": page.get("content_type", "documentation"),
                            "url": page.get("url", ""),
                            "last_modified": page.get("last_modified", ""),
                        }
                        
                        self.documents.append(document)
                        self.document_metadata[doc_id] = document
                        count += 1
        
        logger.info(f"📄 Loaded {count} Confluence documents")
        return count
    
    def _load_sample_datasets(self) -> int:
        """Load sample datasets"""
        count = 0
        
        # Load customer service conversations
        conversations_file = self.raw_dir / "customer_service" / "sample_conversations.json"
        if conversations_file.exists():
            count += self._load_json_dataset(conversations_file, "sample_conversations")
        
        # Load FAQs
        faq_file = self.raw_dir / "faq" / "sample_faqs.json"
        if faq_file.exists():
            count += self._load_json_dataset(faq_file, "sample_faqs")
        
        # Load support tickets
        tickets_file = self.raw_dir / "technical_support" / "sample_support_tickets.json"
        if tickets_file.exists():
            count += self._load_json_dataset(tickets_file, "sample_tickets")
        
        # Load account data
        accounts_file = self.raw_dir / "account_management" / "sample_accounts.json"
        if accounts_file.exists():
            count += self._load_json_dataset(accounts_file, "sample_accounts")
        
        logger.info(f"📊 Loaded {count} sample dataset documents")
        return count
    
    def _load_customer_support_data(self) -> int:
        """Load real customer support data from predibase dataset"""
        support_dir = self.raw_dir / "customer_service" / "customer_support_accounts"
        
        if not support_dir.exists():
            logger.warning("No customer support accounts data found")
            return 0
        
        count = 0
        
        # Look for common dataset files
        for file_pattern in ["*.json", "*.jsonl", "*.csv"]:
            for file_path in support_dir.glob(file_pattern):
                try:
                    if file_path.suffix == ".json":
                        count += self._load_json_dataset(file_path, "customer_support")
                    elif file_path.suffix == ".jsonl":
                        count += self._load_jsonl_dataset(file_path, "customer_support")
                    elif file_path.suffix == ".csv":
                        count += self._load_csv_dataset(file_path, "customer_support")
                        
                except Exception as e:
                    logger.warning(f"Failed to load {file_path}: {e}")
        
        logger.info(f"💬 Loaded {count} customer support documents")
        return count
    
    def _load_json_dataset(self, file_path: Path, source_type: str) -> int:
        """Load JSON dataset"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            count = 0
            if isinstance(data, list):
                for i, item in enumerate(data):
                    doc_id = f"{source_type}_{i}"
                    document = self._create_document_from_item(item, doc_id, source_type, file_path.name)
                    if document:
                        self.documents.append(document)
                        self.document_metadata[doc_id] = document
                        count += 1
            
            return count
            
        except Exception as e:
            logger.error(f"Failed to load JSON dataset {file_path}: {e}")
            return 0
    
    def _load_jsonl_dataset(self, file_path: Path, source_type: str) -> int:
        """Load JSONL dataset"""
        try:
            count = 0
            with open(file_path, "r", encoding="utf-8") as f:
                for i, line in enumerate(f):
                    if line.strip():
                        item = json.loads(line)
                        doc_id = f"{source_type}_{i}"
                        document = self._create_document_from_item(item, doc_id, source_type, file_path.name)
                        if document:
                            self.documents.append(document)
                            self.document_metadata[doc_id] = document
                            count += 1
            
            return count
            
        except Exception as e:
            logger.error(f"Failed to load JSONL dataset {file_path}: {e}")
            return 0
    
    def _load_csv_dataset(self, file_path: Path, source_type: str) -> int:
        """Load CSV dataset using basic CSV parsing"""
        try:
            count = 0
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
                if not lines:
                    return 0
                
                # Simple CSV parsing (assumes comma separation)
                header = lines[0].strip().split(',')
                
                for i, line in enumerate(lines[1:], 1):
                    try:
                        values = line.strip().split(',')
                        if len(values) == len(header):
                            item = dict(zip(header, values))
                            doc_id = f"{source_type}_{i}"
                            document = self._create_document_from_item(item, doc_id, source_type, file_path.name)
                            if document:
                                self.documents.append(document)
                                self.document_metadata[doc_id] = document
                                count += 1
                    except Exception as e:
                        continue  # Skip malformed rows
            
            return count
            
        except Exception as e:
            logger.error(f"Failed to load CSV dataset {file_path}: {e}")
            return 0
    
    def _create_document_from_item(self, item: Dict, doc_id: str, source_type: str, filename: str) -> Optional[Dict]:
        """Create a standardized document from a data item"""
        try:
            # Extract text content from various possible fields
            content_fields = [
                "text", "content", "message", "description", "question", 
                "answer", "customer_issue", "agent_response"
            ]
            content = ""
            title = ""
            
            # Try to find content
            for field in content_fields:
                if field in item and item[field]:
                    if not content:
                        content = str(item[field])
                    else:
                        content += f" {item[field]}"
            
            # Try to find title
            title_fields = ["title", "subject", "question", "conversation_id", "ticket_id"]
            for field in title_fields:
                if field in item and item[field]:
                    title = str(item[field])
                    break
            
            if not content:
                return None
            
            # Create standardized document
            document = {
                "id": doc_id,
                "title": title or doc_id,
                "content": content,
                "source": source_type,
                "filename": filename,
                "metadata": item,
                "created_at": datetime.now().isoformat(),
            }
            
            return document
            
        except Exception as e:
            logger.warning(f"Failed to create document from item: {e}")
            return None
    
    def _build_tfidf_index(self):
        """Build TF-IDF index for text search"""
        logger.info("🔍 Building TF-IDF index...")
        
        if not self.documents:
            logger.warning("No documents to index")
            return
        
        try:
            # Build word frequency and document frequency
            for doc in self.documents:
                text = f"{doc['title']} {doc['content']}".lower()
                words = self._tokenize(text)
                
                # Count word frequencies in this document
                doc_word_count = Counter(words)
                doc['word_count'] = doc_word_count
                
                # Update global word frequencies
                for word, count in doc_word_count.items():
                    if word not in self.word_freq:
                        self.word_freq[word] = 0
                        self.doc_freq[word] = 0
                    
                    self.word_freq[word] += count
                    
                # Update document frequencies (how many docs contain each word)
                unique_words = set(doc_word_count.keys())
                for word in unique_words:
                    self.doc_freq[word] += 1
            
            logger.info(f"✅ Built TF-IDF index with {len(self.word_freq)} unique words")
            
        except Exception as e:
            logger.error(f"❌ Failed to build TF-IDF index: {e}")
            raise
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization"""
        # Convert to lowercase and split on non-alphanumeric characters
        words = re.findall(r'\b\w+\b', text.lower())
        # Filter out very short words and common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'}
        return [word for word in words if len(word) > 2 and word not in stop_words]
    
    def _calculate_tfidf_score(self, query_words: List[str], document: Dict) -> float:
        """Calculate TF-IDF score between query and document"""
        if 'word_count' not in document:
            return 0.0
        
        score = 0.0
        doc_word_count = document['word_count']
        doc_length = sum(doc_word_count.values())
        
        for word in query_words:
            if word in doc_word_count:
                # TF: term frequency in document
                tf = doc_word_count[word] / doc_length
                
                # IDF: inverse document frequency
                if word in self.doc_freq and self.doc_freq[word] > 0:
                    idf = math.log(self.total_docs / self.doc_freq[word])
                else:
                    idf = 1.0
                
                score += tf * idf
        
        return score
    
    def search(self, query: str, top_k: int = 5, include_metadata: bool = True) -> List[Dict]:
        """
        Search for relevant documents using TF-IDF similarity
        """
        start_time = datetime.now()
        
        try:
            # Check cache first
            cache_key = hashlib.md5(f"{query}_{top_k}".encode()).hexdigest()
            
            if cache_key in self.cache:
                self.query_stats["cache_hits"] += 1
                return self.cache[cache_key]
            
            # Tokenize query
            query_words = self._tokenize(query)
            
            if not query_words:
                return []
            
            # Calculate scores for all documents
            scored_docs = []
            for doc in self.documents:
                score = self._calculate_tfidf_score(query_words, doc)
                if score > 0:
                    result = {
                        "document": doc,
                        "score": score,
                        "method": "tfidf"
                    }
                    scored_docs.append(result)
            
            # Sort by score and take top_k
            scored_docs.sort(key=lambda x: x["score"], reverse=True)
            final_results = scored_docs[:top_k]
            
            # Add metadata if requested
            if include_metadata:
                for result in final_results:
                    doc_id = result["document"]["id"]
                    if doc_id in self.document_metadata:
                        result["metadata"] = self.document_metadata[doc_id]
            
            # Cache results
            self.cache[cache_key] = final_results
            
            # Update stats
            self.query_stats["total_queries"] += 1
            response_time = (datetime.now() - start_time).total_seconds()
            self.query_stats["avg_response_time"] = (
                self.query_stats["avg_response_time"] * (self.query_stats["total_queries"] - 1) + response_time
            ) / self.query_stats["total_queries"]
            
            return final_results
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """Get engine statistics"""
        return {
            "documents_count": len(self.documents),
            "vocabulary_size": len(self.word_freq),
            "query_stats": self.query_stats,
            "cache_size": len(self.cache)
        }


def main():
    """Test the simple RAG engine"""
    logging.basicConfig(level=logging.INFO)
    
    # Initialize and test
    rag = SimpleRAGEngine()
    rag.initialize()
    
    # Test search
    test_queries = [
        "How do I reset my password?",
        "Account access issues",
        "Billing problems",
        "System performance",
        "User permissions"
    ]
    
    print("\n🔍 Testing Simple RAG Engine:")
    print("=" * 50)
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        results = rag.search(query, top_k=3)
        
        if results:
            for i, result in enumerate(results, 1):
                doc = result["document"]
                score = result["score"]
                print(f"  {i}. [{score:.3f}] {doc['title']} ({doc['source']})")
                print(f"     {doc['content'][:100]}...")
        else:
            print("  No results found")
    
    # Print stats
    stats = rag.get_stats()
    print(f"\n📊 Engine Statistics:")
    print(f"Documents: {stats['documents_count']}")
    print(f"Vocabulary: {stats['vocabulary_size']} words")
    print(f"Queries: {stats['query_stats']['total_queries']}")
    print(f"Cache hits: {stats['query_stats']['cache_hits']}")
    print(f"Avg response time: {stats['query_stats']['avg_response_time']:.3f}s")


if __name__ == "__main__":
    main()
