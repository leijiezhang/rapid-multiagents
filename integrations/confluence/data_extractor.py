#!/usr/bin/env python3
"""
Confluence Data Extractor
Comprehensive tool to extract and analyze data from all accessible Confluence spaces
"""

import os
import json
import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime
import time
from pathlib import Path
import csv
import sys

# Add project root to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

class ConfluenceDataExtractor:
    def __init__(self):
        self.load_credentials()
        self.auth = HTTPBasicAuth(self.username, self.api_token)
        self.api_base = f"{self.base_url}/wiki/rest/api"
        self.session = requests.Session()
        self.session.auth = self.auth

        # Create data directories
        self.data_dir = Path(os.path.join(os.path.dirname(__file__), '../../data'))
        self.raw_dir = self.data_dir / "raw" / "confluence"
        self.raw_dir.mkdir(parents=True, exist_ok=True)

    def load_credentials(self):
        """Load credentials from .env file"""
        env_vars = {}
        env_path = os.path.join(os.path.dirname(__file__), '../../.env')
        
        if os.path.exists(env_path):
            with open(env_path, "r") as f:
                for line in f:
                    line = line.strip()
                    if line and "=" in line and not line.startswith("#"):
                        key, value = line.split("=", 1)
                        env_vars[key.strip()] = value.strip()

        self.base_url = env_vars.get("CONFLUENCE_URL", "")
        self.username = env_vars.get("CONFLUENCE_USERNAME", "")
        self.api_token = env_vars.get("CONFLUENCE_API_TOKEN", "")

        if not all([self.base_url, self.username, self.api_token]):
            raise ValueError("Missing Confluence credentials in .env file")

    def get_all_spaces(self):
        """Get all accessible spaces with details"""
        print("🔍 Discovering all accessible Confluence spaces...")

        spaces = []
        start = 0
        limit = 50

        while True:
            response = self.session.get(
                f"{self.api_base}/space",
                params={
                    "start": start,
                    "limit": limit,
                    "expand": "description,homepage",
                },
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()

            batch_spaces = data.get("results", [])
            if not batch_spaces:
                break

            spaces.extend(batch_spaces)

            if len(batch_spaces) < limit:
                break

            start += limit
            time.sleep(0.5)  # Rate limiting

        print(f"✅ Found {len(spaces)} total spaces")
        return spaces

    def analyze_space(self, space):
        """Analyze a single space - get pages, content types, etc."""
        space_key = space["key"]
        space_name = space["name"]

        print(f"📊 Analyzing space: {space_key} ({space_name})")

        # Get pages from this space
        pages = self.get_space_pages(space_key)

        # Analyze content
        analysis = {
            "space_key": space_key,
            "space_name": space_name,
            "space_type": space.get("type", "unknown"),
            "total_pages": len(pages),
            "pages": [],
            "content_types": {},
            "total_content_length": 0,
            "last_updated": None,
        }

        for page in pages[:10]:  # Analyze first 10 pages for sample
            page_analysis = self.analyze_page(page)
            if page_analysis:
                analysis["pages"].append(page_analysis)

                # Update content type counts
                content_type = page_analysis.get("content_type", "unknown")
                analysis["content_types"][content_type] = (
                    analysis["content_types"].get(content_type, 0) + 1
                )

                # Update total content length
                analysis["total_content_length"] += page_analysis.get(
                    "content_length", 0
                )

                # Track latest update
                page_updated = page_analysis.get("last_modified")
                if page_updated and (
                    not analysis["last_updated"]
                    or page_updated > analysis["last_updated"]
                ):
                    analysis["last_updated"] = page_updated

        return analysis

    def get_space_pages(self, space_key, limit=100):
        """Get pages from a specific space"""
        try:
            response = self.session.get(
                f"{self.api_base}/space/{space_key}/content/page",
                params={"limit": limit, "expand": "version,ancestors"},
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()
            return data.get("results", [])
        except Exception as e:
            print(f"⚠️  Error getting pages from {space_key}: {e}")
            return []

    def analyze_page(self, page):
        """Analyze a single page"""
        try:
            page_id = page["id"]

            # Get full page content
            response = self.session.get(
                f"{self.api_base}/content/{page_id}",
                params={"expand": "body.storage,version,space"},
                timeout=10,
            )
            response.raise_for_status()
            full_page = response.json()

            # Extract content
            content = ""
            if "body" in full_page and "storage" in full_page["body"]:
                content = full_page["body"]["storage"]["value"]

            # Determine content type
            content_type = self.classify_content_type(page["title"], content)

            return {
                "id": page_id,
                "title": page["title"],
                "content_type": content_type,
                "content_length": len(content),
                "content_preview": content[:300].replace("\n", " ").strip(),
                "last_modified": full_page["version"]["when"],
                "version": full_page["version"]["number"],
                "url": f"{self.base_url}/wiki{full_page['_links']['webui']}",
            }

        except Exception as e:
            print(f"⚠️  Error analyzing page {page.get('title', 'unknown')}: {e}")
            return None

    def classify_content_type(self, title, content):
        """Classify content type based on title and content"""
        title_lower = title.lower()
        content_lower = content.lower()

        if any(word in title_lower for word in ["faq", "question", "q&a"]):
            return "faq"
        elif any(
            word in title_lower for word in ["process", "procedure", "workflow", "step"]
        ):
            return "process"
        elif any(
            word in title_lower
            for word in ["troubleshoot", "error", "issue", "problem"]
        ):
            return "troubleshooting"
        elif any(
            word in title_lower for word in ["guide", "tutorial", "how to", "manual"]
        ):
            return "guide"
        elif any(
            word in title_lower
            for word in ["policy", "rule", "compliance", "requirement"]
        ):
            return "policy"
        elif "overview" in title_lower or len(content) < 500:
            return "overview"
        else:
            return "documentation"

    def export_space_data(self, space_key, max_pages=50):
        """Export all data from a specific space"""
        print(f"📥 Exporting data from space: {space_key}")

        pages = self.get_space_pages(space_key, limit=max_pages)

        exported_data = {
            "space_key": space_key,
            "export_timestamp": datetime.now().isoformat(),
            "total_pages": len(pages),
            "pages": [],
        }

        for i, page in enumerate(pages, 1):
            print(f"  Processing page {i}/{len(pages)}: {page['title']}")

            page_data = self.analyze_page(page)
            if page_data:
                exported_data["pages"].append(page_data)

            time.sleep(0.2)  # Rate limiting

        # Save to file
        output_file = self.raw_dir / f"{space_key}_export.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(exported_data, f, indent=2, ensure_ascii=False)

        print(f"✅ Exported {len(exported_data['pages'])} pages to {output_file}")
        return exported_data

    def create_analysis_report(self, space_analyses):
        """Create a comprehensive analysis report"""
        print("📊 Creating analysis report...")

        report = {
            "analysis_timestamp": datetime.now().isoformat(),
            "total_spaces": len(space_analyses),
            "spaces": space_analyses,
            "summary": {
                "total_pages": sum(s["total_pages"] for s in space_analyses),
                "total_content_length": sum(
                    s["total_content_length"] for s in space_analyses
                ),
                "content_types": {},
                "most_active_spaces": [],
                "largest_spaces": [],
            },
        }

        # Aggregate content types
        for space in space_analyses:
            for content_type, count in space["content_types"].items():
                report["summary"]["content_types"][content_type] = (
                    report["summary"]["content_types"].get(content_type, 0) + count
                )

        # Find most active and largest spaces
        report["summary"]["most_active_spaces"] = sorted(
            space_analyses,
            key=lambda x: x["last_updated"] or "1900-01-01",
            reverse=True,
        )[:5]

        report["summary"]["largest_spaces"] = sorted(
            space_analyses, key=lambda x: x["total_pages"], reverse=True
        )[:5]

        # Save report
        report_file = self.raw_dir / "confluence_analysis_report.json"
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        # Create CSV summary
        csv_file = self.raw_dir / "confluence_spaces_summary.csv"
        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "Space Key",
                    "Space Name",
                    "Total Pages",
                    "Content Length",
                    "Last Updated",
                    "Primary Content Type",
                ]
            )

            for space in space_analyses:
                primary_type = (
                    max(space["content_types"].items(), key=lambda x: x[1])[0]
                    if space["content_types"]
                    else "unknown"
                )
                writer.writerow(
                    [
                        space["space_key"],
                        space["space_name"],
                        space["total_pages"],
                        space["total_content_length"],
                        space["last_updated"],
                        primary_type,
                    ]
                )

        print(f"✅ Analysis report saved to {report_file}")
        print(f"✅ CSV summary saved to {csv_file}")

        return report

    def run_full_analysis(self):
        """Run complete Confluence analysis"""
        print("🚀 Starting comprehensive Confluence analysis...")
        print("=" * 60)

        try:
            # Get all spaces
            spaces = self.get_all_spaces()

            # Analyze each space
            space_analyses = []
            for i, space in enumerate(spaces, 1):
                print(f"\n[{i}/{len(spaces)}] Processing space...")
                analysis = self.analyze_space(space)
                space_analyses.append(analysis)
                time.sleep(1)  # Rate limiting between spaces

            # Create comprehensive report
            report = self.create_analysis_report(space_analyses)

            # Print summary
            self.print_summary(report)

            return report

        except Exception as e:
            print(f"❌ Analysis failed: {e}")
            return None

    def print_summary(self, report):
        """Print analysis summary"""
        print("\n" + "=" * 60)
        print("📊 CONFLUENCE ANALYSIS SUMMARY")
        print("=" * 60)

        summary = report["summary"]

        print(f"🏢 Total Spaces: {report['total_spaces']}")
        print(f"📄 Total Pages: {summary['total_pages']}")
        print(f"📝 Total Content: {summary['total_content_length']:,} characters")

        print(f"\n📋 Content Types:")
        for content_type, count in sorted(
            summary["content_types"].items(), key=lambda x: x[1], reverse=True
        ):
            print(f"  {content_type}: {count} pages")

        print(f"\n🏆 Largest Spaces:")
        for space in summary["largest_spaces"]:
            print(f"  {space['space_key']}: {space['total_pages']} pages")

        print(f"\n⚡ Most Recently Updated:")
        for space in summary["most_active_spaces"]:
            last_update = (
                space["last_updated"][:10] if space["last_updated"] else "Unknown"
            )
            print(f"  {space['space_key']}: {last_update}")


def main():
    """Main execution function"""
    try:
        extractor = ConfluenceDataExtractor()
        report = extractor.run_full_analysis()

        if report:
            print(
                f"\n✅ Analysis complete! Check the 'data/raw/confluence/' directory for detailed results."
            )

    except Exception as e:
        print(f"❌ Failed to run analysis: {e}")


if __name__ == "__main__":
    main()
