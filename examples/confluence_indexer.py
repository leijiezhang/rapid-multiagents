#!/usr/bin/env python3
"""
Confluence Content Indexer - Extract and index all Confluence content locally
"""

import sys
import os
import sqlite3
import requests
from requests.auth import HTTPBasicAuth
import json
from datetime import datetime
from bs4 import BeautifulSoup

sys.path.insert(0, os.path.dirname(__file__))
from config.settings import settings


class ConfluenceIndexer:
    """Extract and index Confluence content for local search"""

    def __init__(self):
        self.base_url = settings.atlassian_base_url or settings.confluence_url
        self.username = settings.atlassian_email or settings.confluence_username
        self.api_token = settings.atlassian_api_token or settings.confluence_api_token

        if not all([self.base_url, self.username, self.api_token]):
            raise ValueError("Confluence credentials not available")

        self.auth = HTTPBasicAuth(self.username, self.api_token)
        self.api_base = f"{self.base_url}/wiki/rest/api"

        # Initialize local database
        self.db_path = "confluence_index.db"
        self.init_database()

    def init_database(self):
        """Initialize SQLite database for content indexing"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create content table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS content (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT,
                space_key TEXT,
                space_name TEXT,
                type TEXT,
                url TEXT,
                created_date TEXT,
                updated_date TEXT,
                author TEXT,
                indexed_date TEXT
            )
        """
        )

        # Create full-text search index
        cursor.execute(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS content_fts USING fts5(
                title, content, space_name,
                content='content', content_rowid='rowid'
            )
        """
        )

        conn.commit()
        conn.close()
        print(f"✅ Database initialized: {self.db_path}")

    def get_all_spaces(self):
        """Get all accessible spaces"""
        print("🔍 Discovering all spaces...")

        spaces = []
        start = 0
        limit = 50

        while True:
            response = requests.get(
                f"{self.api_base}/space",
                auth=self.auth,
                params={"start": start, "limit": limit},
            )

            if response.status_code != 200:
                print(f"❌ Failed to get spaces: {response.status_code}")
                break

            data = response.json()
            batch_spaces = data.get("results", [])

            if not batch_spaces:
                break

            spaces.extend(batch_spaces)

            if len(batch_spaces) < limit:
                break

            start += limit

        print(f"📋 Found {len(spaces)} spaces")
        return spaces

    def get_space_content(self, space_key, limit=100):
        """Get all content from a specific space"""
        print(f"📄 Indexing space: {space_key}")

        content_items = []
        start = 0

        while True:
            response = requests.get(
                f"{self.api_base}/content",
                auth=self.auth,
                params={
                    "spaceKey": space_key,
                    "start": start,
                    "limit": limit,
                    "expand": "body.view,space,version,history",
                },
            )

            if response.status_code != 200:
                print(
                    f"❌ Failed to get content for space {space_key}: {response.status_code}"
                )
                break

            data = response.json()
            batch_content = data.get("results", [])

            if not batch_content:
                break

            content_items.extend(batch_content)
            print(
                f"   📄 Retrieved {len(batch_content)} items (total: {len(content_items)})"
            )

            if len(batch_content) < limit:
                break

            start += limit

        return content_items

    def clean_html_content(self, html_content):
        """Clean HTML content to plain text"""
        if not html_content:
            return ""

        soup = BeautifulSoup(html_content, "html.parser")
        return soup.get_text(separator=" ", strip=True)

    def index_content_item(self, item, cursor):
        """Index a single content item"""
        try:
            # Extract metadata
            content_id = item.get("id", "")
            title = item.get("title", "")
            content_type = item.get("type", "")

            # Extract content
            body = item.get("body", {}).get("view", {}).get("value", "")
            clean_content = self.clean_html_content(body)

            # Extract space info
            space = item.get("space", {})
            space_key = space.get("key", "")
            space_name = space.get("name", "")

            # Extract dates and author
            version = item.get("version", {})
            history = item.get("history", {})

            created_date = history.get("createdDate", "")
            updated_date = version.get("when", "")
            author = version.get("by", {}).get("displayName", "")

            # Create URL
            url = f"{self.base_url}/wiki{item.get('_links', {}).get('webui', '')}"

            # Insert into database
            cursor.execute(
                """
                INSERT OR REPLACE INTO content 
                (id, title, content, space_key, space_name, type, url, 
                 created_date, updated_date, author, indexed_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    content_id,
                    title,
                    clean_content,
                    space_key,
                    space_name,
                    content_type,
                    url,
                    created_date,
                    updated_date,
                    author,
                    datetime.now().isoformat(),
                ),
            )

            # Insert into FTS index
            cursor.execute(
                """
                INSERT OR REPLACE INTO content_fts (title, content, space_name)
                VALUES (?, ?, ?)
            """,
                (title, clean_content, space_name),
            )

            return True

        except Exception as e:
            print(f"❌ Error indexing item {item.get('id', 'unknown')}: {e}")
            return False

    def index_all_content(self):
        """Index all accessible Confluence content"""
        print("🚀 Starting full Confluence indexing...")

        # Get all spaces
        spaces = self.get_all_spaces()

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        total_indexed = 0

        for space in spaces:
            space_key = space.get("key", "")
            space_name = space.get("name", "")

            print(f"\n📂 Processing space: {space_name} ({space_key})")

            # Get all content from this space
            content_items = self.get_space_content(space_key)

            # Index each item
            space_indexed = 0
            for item in content_items:
                if self.index_content_item(item, cursor):
                    space_indexed += 1

                # Commit every 50 items
                if space_indexed % 50 == 0:
                    conn.commit()

            conn.commit()
            total_indexed += space_indexed
            print(f"✅ Indexed {space_indexed} items from {space_name}")

        conn.close()
        print(f"\n🎉 Indexing complete! Total items indexed: {total_indexed}")

    def search_local_index(self, query, limit=10):
        """Search the local index"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Use FTS for full-text search
        cursor.execute(
            """
            SELECT c.id, c.title, c.space_name, c.space_key, c.url, c.type,
                   snippet(content_fts, 1, '<mark>', '</mark>', '...', 32) as snippet
            FROM content_fts 
            JOIN content c ON content_fts.rowid = c.rowid
            WHERE content_fts MATCH ?
            ORDER BY rank
            LIMIT ?
        """,
            (query, limit),
        )

        results = cursor.fetchall()
        conn.close()

        return results


def main():
    """Main indexing function"""
    indexer = ConfluenceIndexer()

    print("🔍 CONFLUENCE CONTENT INDEXER")
    print("=" * 50)

    # Index all content
    indexer.index_all_content()

    # Test search
    print(f"\n🧪 Testing search for 'person detector':")
    results = indexer.search_local_index("person detector")

    for i, (
        content_id,
        title,
        space_name,
        space_key,
        url,
        content_type,
        snippet,
    ) in enumerate(results, 1):
        print(f"{i}. 📄 {title}")
        print(f"   🏢 Space: {space_name} ({space_key})")
        print(f"   🔗 {url}")
        print(f"   📝 {snippet}")
        print()


if __name__ == "__main__":
    main()
