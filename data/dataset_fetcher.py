#!/usr/bin/env python3
"""
Automated Dataset Fetcher
Downloads and organizes public datasets for the multiagent system
"""

import os
import json
import requests
import zipfile
import tarfile
import pandas as pd
from pathlib import Path
import time
from datetime import datetime
import hashlib
from typing import Dict, List, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatasetFetcher:
    def __init__(self):
        self.data_dir = Path("data")
        self.raw_dir = self.data_dir / "raw"
        self.processed_dir = self.data_dir / "processed"

        # Create directories
        for dir_path in [self.raw_dir, self.processed_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)

        # Dataset registry
        self.datasets = {
            # Customer Service Conversations
            "abcd_dataset": {
                "name": "Action-Based Conversations Dataset",
                "description": "10,000+ human-to-human customer service dialogues",
                "category": "customer_service",
                "url": "https://raw.githubusercontent.com/asappresearch/abcd/main/data/abcd_v1.1.json.gz",
                "format": "json",
                "priority": "high",
                "size_mb": 15,
            },
            # FAQ Dataset
            "squad_qa": {
                "name": "SQuAD Question Answering",
                "description": "Reading comprehension dataset with Q&A pairs",
                "category": "faq",
                "url": "https://rajpurkar.github.io/SQuAD-explorer/dataset/train-v2.0.json",
                "format": "json",
                "priority": "medium",
                "size_mb": 30,
            },
            # Customer Support Tickets
            "customer_support_tickets": {
                "name": "Customer Support Ticket Classification",
                "description": "Categorized support tickets with resolutions",
                "category": "technical_support",
                "url": "https://www.kaggle.com/datasets/suraj520/customer-support-ticket-dataset",
                "format": "csv",
                "priority": "high",
                "size_mb": 15,
                "note": "Requires manual download from Kaggle",
            },
            # Banking/Financial Customer Service
            "banking_complaints": {
                "name": "Consumer Financial Protection Bureau Complaints",
                "description": "Real consumer complaints about financial products",
                "category": "account_management",
                "url": "https://files.consumerfinance.gov/ccdb/complaints.csv.zip",
                "format": "csv",
                "priority": "medium",
                "size_mb": 200,
            },
            # E-commerce Customer Reviews
            "amazon_reviews": {
                "name": "Amazon Product Reviews",
                "description": "Customer reviews and ratings for sentiment analysis",
                "category": "customer_feedback",
                "url": "https://snap.stanford.edu/data/amazon/productGraph/categoryFiles/reviews_Electronics_5.json.gz",
                "format": "json",
                "priority": "low",
                "size_mb": 100,
            },
            # Alternative Customer Service Dataset
            "customer_service_tweets": {
                "name": "Customer Service on Twitter",
                "description": "Customer service conversations from Twitter",
                "category": "customer_service",
                "url": "https://raw.githubusercontent.com/thoughtworks/customer_service_chatbot/master/data/customer_service_twitter.csv",
                "format": "csv",
                "priority": "high",
                "size_mb": 5,
            },
            # FAQ Dataset Alternative
            "ms_marco": {
                "name": "MS MARCO Q&A",
                "description": "Question answering dataset from Microsoft",
                "category": "faq",
                "url": "https://msmarco.blob.core.windows.net/msmarcoranking/queries.tar.gz",
                "format": "tsv",
                "priority": "medium",
                "size_mb": 20,
            },
            # Simple Customer Support Dataset
            "bitext_support": {
                "name": "Bitext Customer Support Dataset",
                "description": "Multilingual customer support conversations",
                "category": "customer_service",
                "url": "https://raw.githubusercontent.com/bitext/customer-support-llm-chatbot-training-dataset/main/Bitext_Sample_Customer_Support_Training_Dataset_27K_responses-v11.csv",
                "format": "csv",
                "priority": "high",
                "size_mb": 8,
            },
        }

        # Create category directories
        for dataset in self.datasets.values():
            category_dir = self.raw_dir / dataset["category"]
            category_dir.mkdir(exist_ok=True)

    def download_file(
        self, url: str, destination: Path, chunk_size: int = 8192
    ) -> bool:
        """Download a file with progress tracking"""
        try:
            logger.info(f"Downloading {url} to {destination}")

            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()

            total_size = int(response.headers.get("content-length", 0))
            downloaded = 0

            with open(destination, "wb") as f:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)

                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            print(f"\r  Progress: {progress:.1f}%", end="", flush=True)

            print()  # New line after progress
            logger.info(f"Successfully downloaded {destination.name}")
            return True

        except requests.exceptions.RequestException as e:
            logger.error(f"Network error downloading {url}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error downloading {url}: {e}")
            return False

    def extract_archive(self, archive_path: Path, extract_to: Path) -> bool:
        """Extract zip or tar archives"""
        try:
            logger.info(f"Extracting {archive_path.name}")

            if archive_path.suffix.lower() == ".zip":
                with zipfile.ZipFile(archive_path, "r") as zip_ref:
                    zip_ref.extractall(extract_to)
            elif archive_path.suffix.lower() in [".gz", ".tar"]:
                with tarfile.open(archive_path, "r:*") as tar_ref:
                    tar_ref.extractall(extract_to)
            else:
                logger.warning(f"Unknown archive format: {archive_path}")
                return False

            logger.info(f"Successfully extracted to {extract_to}")
            return True

        except Exception as e:
            logger.error(f"Failed to extract {archive_path}: {e}")
            return False

    def verify_file_integrity(
        self, file_path: Path, expected_size_mb: Optional[int] = None
    ) -> bool:
        """Verify downloaded file integrity"""
        if not file_path.exists():
            return False

        file_size_mb = file_path.stat().st_size / (1024 * 1024)

        if expected_size_mb:
            # Allow 20% variance in file size
            size_diff = abs(file_size_mb - expected_size_mb) / expected_size_mb
            if size_diff > 0.2:
                logger.warning(
                    f"File size mismatch: expected ~{expected_size_mb}MB, got {file_size_mb:.1f}MB"
                )
                return False

        logger.info(f"File verified: {file_path.name} ({file_size_mb:.1f}MB)")
        return True

    def fetch_dataset(self, dataset_key: str) -> bool:
        """Fetch a specific dataset"""
        if dataset_key not in self.datasets:
            logger.error(f"Unknown dataset: {dataset_key}")
            return False

        dataset = self.datasets[dataset_key]
        category_dir = self.raw_dir / dataset["category"]

        print(f"\n📥 Fetching: {dataset['name']}")
        print(f"📊 Category: {dataset['category']}")
        print(f"📝 Description: {dataset['description']}")
        print(f"💾 Size: ~{dataset['size_mb']}MB")

        # Handle special cases
        if "note" in dataset:
            print(f"⚠️  Note: {dataset['note']}")
            return False

        # Determine file name from URL
        url = dataset["url"]
        file_name = url.split("/")[-1]
        if not file_name or "." not in file_name:
            file_name = f"{dataset_key}.{dataset['format']}"

        destination = category_dir / file_name

        # Skip if already exists and verified
        if destination.exists() and self.verify_file_integrity(
            destination, dataset.get("size_mb")
        ):
            logger.info(f"Dataset already exists: {destination}")
            return True

        # Download the file
        success = self.download_file(url, destination)
        if not success:
            return False

        # Verify download
        if not self.verify_file_integrity(destination, dataset.get("size_mb")):
            logger.error(f"File verification failed: {destination}")
            return False

        # Extract if it's an archive
        if destination.suffix.lower() in [".zip", ".gz", ".tar"]:
            extract_dir = category_dir / dataset_key
            extract_dir.mkdir(exist_ok=True)

            if self.extract_archive(destination, extract_dir):
                # Keep the original archive for reference
                logger.info(f"Archive extracted to: {extract_dir}")

        return True

    def fetch_priority_datasets(self, priority: str = "high") -> Dict[str, bool]:
        """Fetch all datasets of a specific priority"""
        print(f"\n🚀 Fetching {priority} priority datasets...")
        print("=" * 60)

        results = {}
        priority_datasets = {
            k: v for k, v in self.datasets.items() if v.get("priority") == priority
        }

        if not priority_datasets:
            print(f"No datasets found with priority: {priority}")
            return results

        for dataset_key in priority_datasets:
            try:
                results[dataset_key] = self.fetch_dataset(dataset_key)
                time.sleep(1)  # Rate limiting
            except Exception as e:
                logger.error(f"Failed to fetch {dataset_key}: {e}")
                results[dataset_key] = False

        return results

    def fetch_all_datasets(self) -> Dict[str, bool]:
        """Fetch all available datasets"""
        print("\n🚀 Fetching all datasets...")
        print("=" * 60)

        results = {}

        # Fetch in priority order
        for priority in ["high", "medium", "low"]:
            priority_results = self.fetch_priority_datasets(priority)
            results.update(priority_results)

        return results

    def create_dataset_inventory(self) -> Dict:
        """Create an inventory of all downloaded datasets"""
        inventory = {
            "created_at": datetime.now().isoformat(),
            "total_datasets": len(self.datasets),
            "categories": {},
            "datasets": {},
        }

        for dataset_key, dataset_info in self.datasets.items():
            category = dataset_info["category"]
            category_dir = self.raw_dir / category

            # Initialize category if not exists
            if category not in inventory["categories"]:
                inventory["categories"][category] = {
                    "count": 0,
                    "total_size_mb": 0,
                    "datasets": [],
                }

            # Check if dataset exists
            dataset_files = list(category_dir.glob(f"{dataset_key}*"))
            if not dataset_files:
                dataset_files = list(category_dir.glob("*"))

            dataset_status = {
                "name": dataset_info["name"],
                "description": dataset_info["description"],
                "priority": dataset_info["priority"],
                "expected_size_mb": dataset_info["size_mb"],
                "downloaded": len(dataset_files) > 0,
                "files": [str(f.relative_to(self.raw_dir)) for f in dataset_files],
                "actual_size_mb": (
                    sum(f.stat().st_size for f in dataset_files) / (1024 * 1024)
                    if dataset_files
                    else 0
                ),
            }

            inventory["datasets"][dataset_key] = dataset_status
            inventory["categories"][category]["datasets"].append(dataset_key)
            inventory["categories"][category]["count"] += 1

            if dataset_status["downloaded"]:
                inventory["categories"][category]["total_size_mb"] += dataset_status[
                    "actual_size_mb"
                ]

        # Save inventory
        inventory_file = self.data_dir / "dataset_inventory.json"
        with open(inventory_file, "w", encoding="utf-8") as f:
            json.dump(inventory, f, indent=2, ensure_ascii=False)

        logger.info(f"Dataset inventory saved to: {inventory_file}")
        return inventory

    def print_summary(self, results: Dict[str, bool]):
        """Print a summary of fetch results"""
        print("\n" + "=" * 60)
        print("📊 DATASET FETCH SUMMARY")
        print("=" * 60)

        successful = sum(1 for success in results.values() if success)
        total = len(results)

        print(f"✅ Successfully fetched: {successful}/{total} datasets")

        if successful < total:
            print(f"❌ Failed to fetch: {total - successful} datasets")
            failed_datasets = [k for k, v in results.items() if not v]
            for dataset_key in failed_datasets:
                dataset = self.datasets[dataset_key]
                reason = dataset.get("note", "Download failed")
                print(f"  - {dataset['name']}: {reason}")

        # Create and display inventory
        inventory = self.create_dataset_inventory()

        print(f"\n📁 Downloaded by category:")
        for category, info in inventory["categories"].items():
            downloaded = sum(
                1
                for ds_key in info["datasets"]
                if inventory["datasets"][ds_key]["downloaded"]
            )
            print(
                f"  {category}: {downloaded}/{info['count']} datasets ({info['total_size_mb']:.1f}MB)"
            )

        total_size = sum(
            info["total_size_mb"] for info in inventory["categories"].values()
        )
        print(f"\n💾 Total downloaded: {total_size:.1f}MB")

        print(f"\n📋 Next steps:")
        print("1. Check data/raw/ directories for downloaded datasets")
        print("2. Run data preprocessing to clean and standardize formats")
        print("3. Create embeddings for RAG system integration")


def main():
    """Main execution function"""
    import argparse

    parser = argparse.ArgumentParser(description="Fetch datasets for multiagent system")
    parser.add_argument(
        "--priority",
        choices=["high", "medium", "low"],
        help="Fetch datasets of specific priority",
    )
    parser.add_argument("--dataset", help="Fetch a specific dataset by key")
    parser.add_argument("--all", action="store_true", help="Fetch all datasets")
    parser.add_argument(
        "--inventory", action="store_true", help="Create dataset inventory only"
    )

    args = parser.parse_args()

    fetcher = DatasetFetcher()

    if args.inventory:
        fetcher.create_dataset_inventory()
        return

    results = {}

    if args.dataset:
        results = {args.dataset: fetcher.fetch_dataset(args.dataset)}
    elif args.priority:
        results = fetcher.fetch_priority_datasets(args.priority)
    elif args.all:
        results = fetcher.fetch_all_datasets()
    else:
        # Default: fetch high priority datasets
        results = fetcher.fetch_priority_datasets("high")

    fetcher.print_summary(results)


if __name__ == "__main__":
    main()
