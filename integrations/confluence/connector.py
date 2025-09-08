#!/usr/bin/env python3
"""
Simple Confluence Connector
Reliable connector using requests library directly
"""

import logging
import requests
from requests.auth import HTTPBasicAuth
from typing import List, Dict, Optional, Any
from bs4 import BeautifulSoup
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))
from config.settings import settings

logger = logging.getLogger(__name__)

class SimpleConfluenceConnector:
    """
    Simple Confluence connector using requests library directly
    More reliable than the atlassian-python-api package
    """

    def __init__(self):
        self.base_url = settings.confluence_url
        self.username = settings.confluence_username
        self.password = settings.confluence_password
        self.api_token = settings.confluence_api_token

        # Set up authentication
        if self.api_token:
            self.auth = HTTPBasicAuth(self.username, self.api_token)
            logger.info("Using API token authentication")
        elif self.password:
            self.auth = HTTPBasicAuth(self.username, self.password)
            logger.info("Using username/password authentication")
        else:
            raise ValueError("Either API token or password must be provided")

        # Base API URL
        self.api_base = f"{self.base_url}/wiki/rest/api"

        self._test_connection()

    def _test_connection(self):
        """Test the Confluence connection"""
        try:
            response = requests.get(
                f"{self.api_base}/space", auth=self.auth, timeout=10
            )
            response.raise_for_status()
            logger.info("Successfully connected to Confluence")
        except requests.exceptions.RequestException as e:
            logger.error(f"Connection test failed: {str(e)}")
            raise

    def get_all_spaces(self) -> List[Dict[str, Any]]:
        """Get all accessible Confluence spaces"""
        try:
            response = requests.get(
                f"{self.api_base}/space",
                auth=self.auth,
                params={"limit": 100},
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
            spaces = data.get("results", [])
            logger.info(f"Found {len(spaces)} spaces")
            return spaces
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get spaces: {str(e)}")
            return []

    def get_space_pages(self, space_key: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all pages from a specific space"""
        try:
            response = requests.get(
                f"{self.api_base}/space/{space_key}/content/page",
                auth=self.auth,
                params={"limit": limit, "expand": "version,ancestors"},
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
            pages = data.get("results", [])
            logger.info(f"Found {len(pages)} pages in space '{space_key}'")
            return pages
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get pages from space '{space_key}': {str(e)}")
            return []

    def get_page_content(self, page_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed content of a specific page"""
        try:
            response = requests.get(
                f"{self.api_base}/content/{page_id}",
                auth=self.auth,
                params={"expand": "body.storage,version,ancestors,children.page"},
                timeout=10,
            )
            response.raise_for_status()
            page = response.json()

            # Extract and clean content
            if "body" in page and "storage" in page["body"]:
                raw_content = page["body"]["storage"]["value"]
                cleaned_content = self._clean_confluence_content(raw_content)
                page["cleaned_content"] = cleaned_content

            logger.info(f"Retrieved page: {page.get('title', 'Unknown')}")
            return page

        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get page content for ID '{page_id}': {str(e)}")
            return None

    def search_content(self, query: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Search for content across Confluence using CQL"""
        try:
            response = requests.get(
                f"{self.api_base}/search",
                auth=self.auth,
                params={
                    "cql": f'text ~ "{query}"',
                    "limit": limit,
                    "expand": "content.body.storage,content.version",
                },
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()

            search_results = []
            for result in data.get("results", []):
                if "content" in result:
                    content = result["content"]
                    if "body" in content and "storage" in content["body"]:
                        raw_content = content["body"]["storage"]["value"]
                        content["cleaned_content"] = self._clean_confluence_content(
                            raw_content
                        )
                    search_results.append(content)

            logger.info(f"Found {len(search_results)} results for query: '{query}'")
            return search_results

        except requests.exceptions.RequestException as e:
            logger.error(f"Search failed for query '{query}': {str(e)}")
            return []

    def _clean_confluence_content(self, raw_content: str) -> str:
        """Clean Confluence HTML content and convert to readable text"""
        try:
            # Parse HTML content
            soup = BeautifulSoup(raw_content, "html.parser")

            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()

            # Get text content
            text = soup.get_text()

            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = " ".join(chunk for chunk in chunks if chunk)

            return text

        except Exception as e:
            logger.error(f"Failed to clean content: {str(e)}")
            return raw_content

    def get_page_tree(self, space_key: str) -> Dict[str, Any]:
        """Get hierarchical structure of pages in a space"""
        try:
            pages = self.get_space_pages(space_key)

            # Build tree structure
            page_tree = {"space_key": space_key, "total_pages": len(pages), "pages": []}

            for page in pages:
                page_info = {
                    "id": page["id"],
                    "title": page["title"],
                    "url": f"{self.base_url}/wiki{page['_links']['webui']}",
                    "last_modified": page["version"]["when"],
                    "version": page["version"]["number"],
                }
                page_tree["pages"].append(page_info)

            return page_tree

        except Exception as e:
            logger.error(f"Failed to build page tree for space '{space_key}': {str(e)}")
            return {}

    def export_space_content(self, space_key: str) -> Dict[str, Any]:
        """Export all content from a space"""
        try:
            pages = self.get_space_pages(space_key)
            exported_content = {
                "space_key": space_key,
                "total_pages": len(pages),
                "pages": [],
            }

            for page in pages:
                page_content = self.get_page_content(page["id"])
                if page_content:
                    exported_page = {
                        "id": page_content["id"],
                        "title": page_content["title"],
                        "content": page_content.get("cleaned_content", ""),
                        "url": f"{self.base_url}/wiki{page_content['_links']['webui']}",
                        "last_modified": page_content["version"]["when"],
                        "version": page_content["version"]["number"],
                    }
                    exported_content["pages"].append(exported_page)

            logger.info(
                f"Exported {len(exported_content['pages'])} pages from space '{space_key}'"
            )
            return exported_content

        except Exception as e:
            logger.error(f"Failed to export space '{space_key}': {str(e)}")
            return {}
