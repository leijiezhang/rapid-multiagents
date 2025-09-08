#!/usr/bin/env python3
"""
Data Loader for RAG System
Loads and formats documents from all data sources for the vector store
"""

import json
import logging
from pathlib import Path
from typing import List, Dict
from langchain_core.documents import Document

logger = logging.getLogger(__name__)


class DataLoader:
    """
    Loads documents from all data sources and formats them for RAG
    """

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.raw_dir = data_dir / "raw"
        logger.info("DataLoader initialized")

    def load_all_documents(self) -> List[Document]:
        """Load all documents from all sources"""
        documents = []

        # Load from each source
        documents.extend(self.load_confluence_documents())
        documents.extend(self.load_sample_datasets())
        documents.extend(self.load_customer_support_data())

        logger.info(f"Loaded {len(documents)} total documents")
        return documents

    def load_confluence_documents(self) -> List[Document]:
        """Load Confluence data optimized for RAG"""
        documents = []

        analysis_file = self.raw_dir / "confluence" / "confluence_analysis_report.json"
        if not analysis_file.exists():
            logger.warning("No Confluence analysis file found")
            return documents

        try:
            with open(analysis_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            for space in data.get("spaces", []):
                for page in space.get("pages", []):
                    if page.get("content_preview"):
                        # Clean and filter the content
                        raw_content = page["content_preview"]
                        cleaned_content = self._clean_confluence_content(raw_content)

                        # Skip if content is too short or mostly HTML
                        if len(cleaned_content) < 50:
                            continue

                        # Create rich document content
                        content = f"""Title: {page['title']}
Space: {space['space_name']} ({space['space_key']})
Content Type: {page.get('content_type', 'documentation')}
Content: {cleaned_content}"""

                        doc = Document(
                            page_content=content,
                            metadata={
                                "id": f"confluence_{page['id']}",
                                "title": page["title"],
                                "source": "confluence",
                                "domain": self._map_space_to_domain(space["space_key"]),
                                "space_key": space["space_key"],
                                "space_name": space["space_name"],
                                "content_type": page.get(
                                    "content_type", "documentation"
                                ),
                            },
                        )
                        documents.append(doc)

        except Exception as e:
            logger.error(f"Failed to load Confluence documents: {e}")

        logger.info(f"Loaded {len(documents)} Confluence documents")
        return documents

    def load_sample_datasets(self) -> List[Document]:
        """Load sample training datasets"""
        documents = []

        dataset_mappings = [
            (
                "customer_service/sample_conversations.json",
                "customer_service",
                "conversation",
            ),
            ("faq/sample_faqs.json", "customer_service", "faq"),
            (
                "technical_support/sample_support_tickets.json",
                "technical_support",
                "ticket",
            ),
            (
                "account_management/sample_accounts.json",
                "account_management",
                "account",
            ),
        ]

        for file_path, domain, doc_type in dataset_mappings:
            full_path = self.raw_dir / file_path
            if full_path.exists():
                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        data = json.load(f)

                    for i, item in enumerate(data):
                        content = self._format_sample_content(item, doc_type)
                        if content:
                            doc = Document(
                                page_content=content,
                                metadata={
                                    "id": f"{doc_type}_{i}",
                                    "source": f"sample_{doc_type}",
                                    "domain": domain,
                                    "type": doc_type,
                                },
                            )
                            documents.append(doc)

                except Exception as e:
                    logger.warning(f"Failed to load {file_path}: {e}")

        logger.info(f"Loaded {len(documents)} sample dataset documents")
        return documents

    def load_customer_support_data(self) -> List[Document]:
        """Load real customer support data"""
        documents = []

        support_dir = self.raw_dir / "customer_service" / "customer_support_accounts"
        if not support_dir.exists():
            logger.warning("No customer support data directory found")
            return documents

        for file_path in support_dir.glob("*.json*"):
            try:
                if file_path.suffix == ".json":
                    with open(file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)

                    if isinstance(data, list):
                        for i, item in enumerate(data):
                            content = self._format_support_content(item)
                            if content:
                                doc = Document(
                                    page_content=content,
                                    metadata={
                                        "id": f"real_support_{i}",
                                        "source": "customer_support",
                                        "domain": "customer_service",
                                        "type": "real_data",
                                    },
                                )
                                documents.append(doc)

                elif file_path.suffix == ".jsonl":
                    with open(file_path, "r", encoding="utf-8") as f:
                        for i, line in enumerate(f):
                            if line.strip():
                                item = json.loads(line)
                                content = self._format_support_content(item)
                                if content:
                                    doc = Document(
                                        page_content=content,
                                        metadata={
                                            "id": f"real_support_{i}",
                                            "source": "customer_support",
                                            "domain": "customer_service",
                                            "type": "real_data",
                                        },
                                    )
                                    documents.append(doc)

            except Exception as e:
                logger.warning(f"Failed to load {file_path}: {e}")

        logger.info(f"Loaded {len(documents)} customer support documents")
        return documents

    def _map_space_to_domain(self, space_key: str) -> str:
        """Map Confluence space to agent domain"""
        space_key_lower = space_key.lower()

        if space_key in ["AS", "Access Systems"] or "access" in space_key_lower:
            return "access_systems"
        elif (
            space_key in ["AMT", "Account Management Team"]
            or "account" in space_key_lower
        ):
            return "account_management"
        elif "risk" in space_key_lower or "ai" in space_key_lower:
            return "technical_support"
        else:
            return "customer_service"

    def _format_sample_content(self, item: Dict, doc_type: str) -> str:
        """Format sample dataset items for RAG"""
        if doc_type == "conversation":
            return f"Customer Issue: {item.get('customer_issue', '')}\nAgent Response: {item.get('agent_response', '')}\nCategory: {item.get('category', '')}"
        elif doc_type == "faq":
            return f"Question: {item.get('question', '')}\nAnswer: {item.get('answer', '')}\nCategory: {item.get('category', '')}"
        elif doc_type == "ticket":
            return f"Ticket: {item.get('title', '')}\nDescription: {item.get('description', '')}\nCategory: {item.get('category', '')}\nStatus: {item.get('status', '')}"
        elif doc_type == "account":
            return f"Account Type: {item.get('account_type', '')}\nStatus: {item.get('status', '')}\nCompany: {item.get('company_name', '')}"
        else:
            return str(item)

    def _format_support_content(self, item: Dict) -> str:
        """Format customer support data for RAG"""
        content_fields = [
            "text",
            "content",
            "message",
            "description",
            "question",
            "answer",
        ]
        content_parts = []

        for field in content_fields:
            if field in item and item[field]:
                content_parts.append(
                    f"{field.replace('_', ' ').title()}: {item[field]}"
                )

        return "\n".join(content_parts) if content_parts else ""

    def _clean_confluence_content(self, raw_content: str) -> str:
        """Clean Confluence HTML content to extract readable text"""
        try:
            from bs4 import BeautifulSoup

            # Parse HTML
            soup = BeautifulSoup(raw_content, "html.parser")

            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()

            # Get text content
            text = soup.get_text()

            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            cleaned_text = " ".join(chunk for chunk in chunks if chunk)

            # Remove confluence-specific artifacts
            cleaned_text = cleaned_text.replace("ac:layout", "")
            cleaned_text = cleaned_text.replace("ac:layout-section", "")
            cleaned_text = cleaned_text.replace("ac:layout-cell", "")

            return cleaned_text.strip()

        except ImportError:
            # Fallback if BeautifulSoup not available
            # Simple text cleaning
            cleaned = raw_content

            # Remove HTML tags (basic)
            import re

            cleaned = re.sub(r"<[^>]+>", " ", cleaned)

            # Remove extra whitespace
            cleaned = " ".join(cleaned.split())

            return cleaned.strip()

        except Exception as e:
            logger.warning(f"Content cleaning failed: {e}")
            return raw_content
