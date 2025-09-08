#!/usr/bin/env python3
"""
Graph RAG Engine
Intelligent knowledge retrieval system combining graph relationships and vector search
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import hashlib

# Vector and embedding libraries
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

# Graph processing
import networkx as nx

# Caching
import redis
from functools import lru_cache

# Data processing
import pandas as pd

logger = logging.getLogger(__name__)


class GraphRAGEngine:
    """
    Graph-enhanced Retrieval Augmented Generation Engine
    Combines knowledge graphs with vector search for intelligent information retrieval
    """

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}

        # Initialize paths
        self.data_dir = Path("data")
        self.raw_dir = self.data_dir / "raw"
        self.processed_dir = self.data_dir / "processed"
        self.embeddings_dir = self.data_dir / "embeddings"
        self.graph_dir = self.data_dir / "knowledge_graphs"

        # Create directories
        for dir_path in [self.processed_dir, self.embeddings_dir, self.graph_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)

        # Initialize components
        self.embedding_model = None
        self.vector_index = None
        self.knowledge_graph = None
        self.cache = None

        # Document store
        self.documents = []
        self.document_metadata = {}

        # Performance tracking
        self.query_stats = {
            "total_queries": 0,
            "cache_hits": 0,
            "avg_response_time": 0.0,
        }

        logger.info("GraphRAGEngine initialized")

    def initialize(self):
        """Initialize all components of the RAG engine"""
        logger.info("🚀 Initializing Graph RAG Engine...")

        try:
            # 1. Load embedding model
            self._initialize_embedding_model()

            # 2. Load and process documents
            self._load_all_documents()

            # 3. Build vector index
            self._build_vector_index()

            # 4. Build knowledge graph
            self._build_knowledge_graph()

            # 5. Initialize cache
            self._initialize_cache()

            logger.info("✅ Graph RAG Engine fully initialized")

        except Exception as e:
            logger.error(f"❌ Failed to initialize RAG engine: {e}")
            raise

    def _initialize_embedding_model(self):
        """Initialize the sentence transformer model for embeddings"""
        logger.info("📥 Loading embedding model...")

        try:
            # Use a lightweight but effective model
            model_name = self.config.get("embedding_model", "all-MiniLM-L6-v2")
            self.embedding_model = SentenceTransformer(model_name)

            logger.info(f"✅ Loaded embedding model: {model_name}")

        except Exception as e:
            logger.error(f"❌ Failed to load embedding model: {e}")
            # Fallback to a basic model
            self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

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
        conversations_file = (
            self.raw_dir / "customer_service" / "sample_conversations.json"
        )
        if conversations_file.exists():
            count += self._load_json_dataset(conversations_file, "sample_conversations")

        # Load FAQs
        faq_file = self.raw_dir / "faq" / "sample_faqs.json"
        if faq_file.exists():
            count += self._load_json_dataset(faq_file, "sample_faqs")

        # Load support tickets
        tickets_file = (
            self.raw_dir / "technical_support" / "sample_support_tickets.json"
        )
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
        for file_pattern in ["*.json", "*.jsonl", "*.csv", "*.parquet"]:
            for file_path in support_dir.glob(file_pattern):
                try:
                    if file_path.suffix == ".json":
                        count += self._load_json_dataset(file_path, "customer_support")
                    elif file_path.suffix == ".jsonl":
                        count += self._load_jsonl_dataset(file_path, "customer_support")
                    elif file_path.suffix == ".csv":
                        count += self._load_csv_dataset(file_path, "customer_support")
                    elif file_path.suffix == ".parquet":
                        count += self._load_parquet_dataset(
                            file_path, "customer_support"
                        )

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
                    document = self._create_document_from_item(
                        item, doc_id, source_type, file_path.name
                    )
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
                        document = self._create_document_from_item(
                            item, doc_id, source_type, file_path.name
                        )
                        if document:
                            self.documents.append(document)
                            self.document_metadata[doc_id] = document
                            count += 1

            return count

        except Exception as e:
            logger.error(f"Failed to load JSONL dataset {file_path}: {e}")
            return 0

    def _load_csv_dataset(self, file_path: Path, source_type: str) -> int:
        """Load CSV dataset"""
        try:
            df = pd.read_csv(file_path)
            count = 0

            for i, row in df.iterrows():
                doc_id = f"{source_type}_{i}"
                document = self._create_document_from_item(
                    row.to_dict(), doc_id, source_type, file_path.name
                )
                if document:
                    self.documents.append(document)
                    self.document_metadata[doc_id] = document
                    count += 1

            return count

        except Exception as e:
            logger.error(f"Failed to load CSV dataset {file_path}: {e}")
            return 0

    def _load_parquet_dataset(self, file_path: Path, source_type: str) -> int:
        """Load Parquet dataset"""
        try:
            df = pd.read_parquet(file_path)
            count = 0

            for i, row in df.iterrows():
                doc_id = f"{source_type}_{i}"
                document = self._create_document_from_item(
                    row.to_dict(), doc_id, source_type, file_path.name
                )
                if document:
                    self.documents.append(document)
                    self.document_metadata[doc_id] = document
                    count += 1

            return count

        except Exception as e:
            logger.error(f"Failed to load Parquet dataset {file_path}: {e}")
            return 0

    def _create_document_from_item(
        self, item: Dict, doc_id: str, source_type: str, filename: str
    ) -> Optional[Dict]:
        """Create a standardized document from a data item"""
        try:
            # Extract text content from various possible fields
            content_fields = [
                "text",
                "content",
                "message",
                "description",
                "question",
                "answer",
                "customer_issue",
                "agent_response",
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
            title_fields = [
                "title",
                "subject",
                "question",
                "conversation_id",
                "ticket_id",
            ]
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

    def _build_vector_index(self):
        """Build FAISS vector index for semantic search"""
        logger.info("🔍 Building vector index...")

        if not self.documents:
            logger.warning("No documents to index")
            return

        try:
            # Extract text for embedding
            texts = []
            for doc in self.documents:
                # Combine title and content for better embeddings
                text = f"{doc['title']} {doc['content']}"
                texts.append(text)

            # Generate embeddings
            logger.info(f"Generating embeddings for {len(texts)} documents...")
            embeddings = self.embedding_model.encode(texts, show_progress_bar=True)

            # Build FAISS index
            dimension = embeddings.shape[1]
            self.vector_index = faiss.IndexFlatIP(
                dimension
            )  # Inner product for cosine similarity

            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)

            # Add to index
            self.vector_index.add(embeddings.astype(np.float32))

            # Save embeddings and index
            embeddings_file = self.embeddings_dir / "document_embeddings.npy"
            np.save(embeddings_file, embeddings)

            index_file = self.embeddings_dir / "faiss_index.bin"
            faiss.write_index(self.vector_index, str(index_file))

            logger.info(f"✅ Built vector index with {len(texts)} documents")

        except Exception as e:
            logger.error(f"❌ Failed to build vector index: {e}")
            raise

    def _build_knowledge_graph(self):
        """Build knowledge graph from documents"""
        logger.info("🕸️  Building knowledge graph...")

        try:
            self.knowledge_graph = nx.DiGraph()

            # Add document nodes
            for doc in self.documents:
                self.knowledge_graph.add_node(
                    doc["id"],
                    type="document",
                    title=doc["title"],
                    source=doc["source"],
                    content_length=len(doc["content"]),
                )

            # Add entity relationships (simplified for now)
            self._extract_entities_and_relationships()

            # Save graph
            graph_file = self.graph_dir / "knowledge_graph.gml"
            nx.write_gml(self.knowledge_graph, graph_file)

            logger.info(
                f"✅ Built knowledge graph with {self.knowledge_graph.number_of_nodes()} nodes and {self.knowledge_graph.number_of_edges()} edges"
            )

        except Exception as e:
            logger.error(f"❌ Failed to build knowledge graph: {e}")
            # Continue without graph - vector search will still work
            self.knowledge_graph = nx.DiGraph()

    def _extract_entities_and_relationships(self):
        """Extract entities and relationships from documents (simplified)"""
        # Group documents by source and type
        source_groups = {}
        for doc in self.documents:
            source = doc["source"]
            if source not in source_groups:
                source_groups[source] = []
            source_groups[source].append(doc["id"])

        # Add source nodes and relationships
        for source, doc_ids in source_groups.items():
            source_node = f"source_{source}"
            self.knowledge_graph.add_node(source_node, type="source", name=source)

            for doc_id in doc_ids:
                self.knowledge_graph.add_edge(source_node, doc_id, relation="contains")

    def _initialize_cache(self):
        """Initialize Redis cache for performance"""
        try:
            # Try to connect to Redis
            self.cache = redis.Redis(
                host="localhost", port=6379, db=0, decode_responses=True
            )
            self.cache.ping()  # Test connection
            logger.info("✅ Connected to Redis cache")

        except Exception as e:
            logger.warning(f"Redis not available, using memory cache: {e}")
            # Use simple dict cache as fallback
            self.cache = {}

    def search(
        self, query: str, top_k: int = 5, include_metadata: bool = True
    ) -> List[Dict]:
        """
        Search for relevant documents using hybrid approach
        Combines vector similarity with graph relationships
        """
        start_time = datetime.now()

        try:
            # Check cache first
            cache_key = hashlib.md5(f"{query}_{top_k}".encode()).hexdigest()

            if isinstance(self.cache, dict):
                cached_result = self.cache.get(cache_key)
            else:
                cached_result = self.cache.get(cache_key)
                if cached_result:
                    cached_result = json.loads(cached_result)

            if cached_result:
                self.query_stats["cache_hits"] += 1
                return cached_result

            # Perform vector search
            vector_results = self._vector_search(
                query, top_k * 2
            )  # Get more candidates

            # Enhance with graph information
            enhanced_results = self._enhance_with_graph(vector_results, query)

            # Rank and filter final results
            final_results = self._rank_results(enhanced_results, query, top_k)

            # Add metadata if requested
            if include_metadata:
                final_results = self._add_metadata(final_results)

            # Cache results
            if isinstance(self.cache, dict):
                self.cache[cache_key] = final_results
            else:
                self.cache.setex(
                    cache_key, 3600, json.dumps(final_results)
                )  # 1 hour cache

            # Update stats
            self.query_stats["total_queries"] += 1
            response_time = (datetime.now() - start_time).total_seconds()
            self.query_stats["avg_response_time"] = (
                self.query_stats["avg_response_time"]
                * (self.query_stats["total_queries"] - 1)
                + response_time
            ) / self.query_stats["total_queries"]

            return final_results

        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []

    def _vector_search(self, query: str, top_k: int) -> List[Dict]:
        """Perform vector similarity search"""
        if not self.vector_index or not self.embedding_model:
            return []

        try:
            # Encode query
            query_embedding = self.embedding_model.encode([query])
            faiss.normalize_L2(query_embedding)

            # Search
            scores, indices = self.vector_index.search(
                query_embedding.astype(np.float32), top_k
            )

            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(self.documents):
                    result = {
                        "document": self.documents[idx],
                        "score": float(score),
                        "method": "vector",
                    }
                    results.append(result)

            return results

        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []

    def _enhance_with_graph(self, vector_results: List[Dict], query: str) -> List[Dict]:
        """Enhance vector results with graph relationships"""
        if not self.knowledge_graph:
            return vector_results

        enhanced_results = []

        for result in vector_results:
            doc_id = result["document"]["id"]

            # Add graph context
            graph_context = {
                "neighbors": (
                    list(self.knowledge_graph.neighbors(doc_id))
                    if doc_id in self.knowledge_graph
                    else []
                ),
                "degree": (
                    self.knowledge_graph.degree(doc_id)
                    if doc_id in self.knowledge_graph
                    else 0
                ),
            }

            result["graph_context"] = graph_context
            enhanced_results.append(result)

        return enhanced_results

    def _rank_results(self, results: List[Dict], query: str, top_k: int) -> List[Dict]:
        """Final ranking of results"""
        # Simple ranking based on vector score for now
        # Can be enhanced with graph features, recency, etc.

        ranked_results = sorted(results, key=lambda x: x["score"], reverse=True)
        return ranked_results[:top_k]

    def _add_metadata(self, results: List[Dict]) -> List[Dict]:
        """Add rich metadata to results"""
        for result in results:
            doc_id = result["document"]["id"]
            if doc_id in self.document_metadata:
                result["metadata"] = self.document_metadata[doc_id]

        return results

    def get_stats(self) -> Dict:
        """Get engine statistics"""
        return {
            "documents_count": len(self.documents),
            "graph_nodes": (
                self.knowledge_graph.number_of_nodes() if self.knowledge_graph else 0
            ),
            "graph_edges": (
                self.knowledge_graph.number_of_edges() if self.knowledge_graph else 0
            ),
            "query_stats": self.query_stats,
            "cache_type": "redis" if not isinstance(self.cache, dict) else "memory",
        }


def main():
    """Test the RAG engine"""
    logging.basicConfig(level=logging.INFO)

    # Initialize and test
    rag = GraphRAGEngine()
    rag.initialize()

    # Test search
    test_queries = [
        "How do I reset my password?",
        "Account access issues",
        "Billing problems",
        "System performance",
    ]

    print("\n🔍 Testing Graph RAG Engine:")
    print("=" * 50)

    for query in test_queries:
        print(f"\n📝 Query: {query}")
        results = rag.search(query, top_k=3)

        for i, result in enumerate(results, 1):
            doc = result["document"]
            score = result["score"]
            print(f"  {i}. [{score:.3f}] {doc['title']} ({doc['source']})")
            print(f"     {doc['content'][:100]}...")

    # Print stats
    stats = rag.get_stats()
    print(f"\n📊 Engine Statistics:")
    print(f"Documents: {stats['documents_count']}")
    print(f"Graph nodes: {stats['graph_nodes']}")
    print(f"Queries: {stats['query_stats']['total_queries']}")
    print(f"Cache hits: {stats['query_stats']['cache_hits']}")
    print(f"Avg response time: {stats['query_stats']['avg_response_time']:.3f}s")


if __name__ == "__main__":
    main()
