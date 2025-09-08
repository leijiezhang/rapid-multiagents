#!/usr/bin/env python3
"""
Enhanced Confluence Space Finder
More thorough discovery including personal spaces, private spaces, etc.
"""

import os
import json
import requests
from requests.auth import HTTPBasicAuth
import time
import sys

# Add project root to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))


class ConfluenceSpaceFinder:
    def __init__(self):
        self.load_credentials()
        self.auth = HTTPBasicAuth(self.username, self.api_token)
        self.api_base = f"{self.base_url}/wiki/rest/api"
        self.session = requests.Session()
        self.session.auth = self.auth

    def load_credentials(self):
        """Load credentials from .env file"""
        env_vars = {}
        env_path = os.path.join(os.path.dirname(__file__), "../../.env")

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

    def search_spaces_by_keyword(self, keywords):
        """Search for spaces using keywords"""
        print(f"🔍 Searching for spaces with keywords: {keywords}")

        found_spaces = []
        for keyword in keywords:
            try:
                # Search using CQL (Confluence Query Language)
                response = self.session.get(
                    f"{self.api_base}/search",
                    params={
                        "cql": f'type=space AND title~"{keyword}"',
                        "limit": 100,
                        "expand": "space",
                    },
                    timeout=15,
                )
                response.raise_for_status()
                data = response.json()

                for result in data.get("results", []):
                    if "space" in result:
                        space = result["space"]
                        if space not in found_spaces:
                            found_spaces.append(space)
                            print(f"  Found: {space['key']} - {space['name']}")

                time.sleep(0.5)  # Rate limiting

            except Exception as e:
                print(f"⚠️  Error searching for '{keyword}': {e}")

        return found_spaces

    def get_all_spaces_comprehensive(self):
        """Get spaces using multiple methods"""
        print("🔍 Comprehensive space discovery...")
        all_spaces = []

        # Method 1: Standard API call
        print("\n📋 Method 1: Standard space listing")
        try:
            start = 0
            limit = 100

            while True:
                response = self.session.get(
                    f"{self.api_base}/space",
                    params={
                        "start": start,
                        "limit": limit,
                        "expand": "description,homepage",
                        "status": "current",  # Only current spaces
                    },
                    timeout=15,
                )
                response.raise_for_status()
                data = response.json()

                batch_spaces = data.get("results", [])
                if not batch_spaces:
                    break

                for space in batch_spaces:
                    if space not in all_spaces:
                        all_spaces.append(space)
                        print(f"  {space['key']}: {space['name']}")

                if len(batch_spaces) < limit:
                    break

                start += limit
                time.sleep(0.5)

        except Exception as e:
            print(f"⚠️  Error with standard method: {e}")

        # Method 2: Search for personal spaces
        print("\n👤 Method 2: Searching for personal spaces")
        personal_keywords = ["Leijie", "LJ", "Zhang", self.username.split("@")[0]]
        personal_spaces = self.search_spaces_by_keyword(personal_keywords)

        for space in personal_spaces:
            if space not in all_spaces:
                all_spaces.append(space)

        # Method 3: Search for common space patterns
        print("\n🏢 Method 3: Searching for common space patterns")
        common_keywords = [
            "team",
            "project",
            "personal",
            "private",
            "user",
            "documentation",
        ]
        common_spaces = self.search_spaces_by_keyword(common_keywords)

        for space in common_spaces:
            if space not in all_spaces:
                all_spaces.append(space)

        # Method 4: Try to get user's personal space directly
        print("\n🎯 Method 4: Looking for user personal space")
        try:
            # Personal spaces often have tilde format: ~username
            username_part = self.username.split("@")[0].replace(".", "").lower()
            potential_keys = [
                f"~{username_part}",
                f"~{self.username.replace('@', '').replace('.', '').lower()}",
                f"personal-{username_part}",
                username_part.upper(),
                "LJ",
                "LEIJIE",
            ]

            for key in potential_keys:
                try:
                    response = self.session.get(
                        f"{self.api_base}/space/{key}",
                        params={"expand": "description,homepage"},
                        timeout=10,
                    )
                    if response.status_code == 200:
                        space = response.json()
                        if space not in all_spaces:
                            all_spaces.append(space)
                            print(
                                f"  Found personal space: {space['key']} - {space['name']}"
                            )
                except:
                    pass  # Space doesn't exist, continue

                time.sleep(0.2)

        except Exception as e:
            print(f"⚠️  Error searching personal spaces: {e}")

        return all_spaces

    def get_user_content_directly(self):
        """Search for content created by the user"""
        print("\n📝 Searching for content created by you...")

        try:
            # Search for content by current user
            response = self.session.get(
                f"{self.api_base}/search",
                params={
                    "cql": f'creator="{self.username}"',
                    "limit": 50,
                    "expand": "content,space",
                },
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()

            user_spaces = set()
            user_content = []

            for result in data.get("results", []):
                if "content" in result:
                    content = result["content"]
                    user_content.append(
                        {
                            "id": content["id"],
                            "title": content["title"],
                            "type": content["type"],
                            "space_key": content["space"]["key"],
                            "space_name": content["space"]["name"],
                        }
                    )
                    user_spaces.add(content["space"]["key"])

            print(f"📊 Found {len(user_content)} pieces of content you created")
            print(f"📁 In {len(user_spaces)} different spaces:")

            for space_key in sorted(user_spaces):
                content_in_space = [
                    c for c in user_content if c["space_key"] == space_key
                ]
                space_name = (
                    content_in_space[0]["space_name"] if content_in_space else "Unknown"
                )
                print(f"  {space_key} ({space_name}): {len(content_in_space)} items")
                for content in content_in_space[:3]:  # Show first 3 items
                    print(f"    - {content['title']} ({content['type']})")
                if len(content_in_space) > 3:
                    print(f"    ... and {len(content_in_space) - 3} more")

            return user_content, list(user_spaces)

        except Exception as e:
            print(f"⚠️  Error searching user content: {e}")
            return [], []

    def check_space_permissions(self, space_key):
        """Check what permissions we have on a space"""
        try:
            # Try to get space details
            response = self.session.get(
                f"{self.api_base}/space/{space_key}",
                params={"expand": "permissions"},
                timeout=10,
            )

            if response.status_code == 200:
                space = response.json()
                return {
                    "accessible": True,
                    "name": space.get("name", "Unknown"),
                    "type": space.get("type", "Unknown"),
                }
            elif response.status_code == 404:
                return {"accessible": False, "reason": "Space not found"}
            elif response.status_code == 403:
                return {"accessible": False, "reason": "Access denied"}
            else:
                return {"accessible": False, "reason": f"HTTP {response.status_code}"}

        except Exception as e:
            return {"accessible": False, "reason": str(e)}

    def run_comprehensive_discovery(self):
        """Run all discovery methods"""
        print("🚀 Starting comprehensive Confluence space discovery...")
        print("=" * 70)

        # Get all spaces using multiple methods
        all_spaces = self.get_all_spaces_comprehensive()

        # Get user's content
        user_content, user_spaces = self.get_user_content_directly()

        # Combine results
        print(f"\n📊 DISCOVERY SUMMARY")
        print("=" * 70)
        print(f"🏢 Total spaces found: {len(all_spaces)}")
        print(f"📝 Your content found in: {len(user_spaces)} spaces")

        # Check if we found user's spaces
        user_space_found = False
        for space in all_spaces:
            space_key = space["key"]
            space_name = space["name"].lower()
            if any(name in space_name for name in ["leijie", "lj", "zhang"]) or any(
                name in space_key.lower() for name in ["leijie", "lj", "zhang"]
            ):
                user_space_found = True
                print(
                    f"✅ Found potential personal space: {space_key} - {space['name']}"
                )

        if not user_space_found:
            print("⚠️  No obvious personal spaces found in standard listing")

        # Show spaces where user has content
        if user_spaces:
            print(f"\n📁 Spaces containing your content:")
            for space_key in user_spaces:
                space_info = self.check_space_permissions(space_key)
                if space_info["accessible"]:
                    print(
                        f"  ✅ {space_key}: {space_info['name']} ({space_info['type']})"
                    )
                else:
                    print(f"  ❌ {space_key}: {space_info['reason']}")

        # Detailed space listing
        print(f"\n📋 ALL DISCOVERED SPACES:")
        print("-" * 70)
        for i, space in enumerate(all_spaces, 1):
            space_type = space.get("type", "unknown")
            print(f"{i:2d}. {space['key']:30} | {space['name'][:40]:40} | {space_type}")

        # Save results
        results = {
            "discovery_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_spaces": len(all_spaces),
            "spaces": all_spaces,
            "user_content": user_content,
            "user_spaces": user_spaces,
        }

        # Save to confluence data directory
        output_dir = os.path.join(
            os.path.dirname(__file__), "../../data/raw/confluence"
        )
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, "confluence_discovery_results.json")

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        print(f"\n✅ Results saved to {output_file}")

        return results


def main():
    """Main execution function"""
    try:
        finder = ConfluenceSpaceFinder()
        results = finder.run_comprehensive_discovery()

        print(f"\n🎯 NEXT STEPS:")
        print(
            "1. Check data/raw/confluence/confluence_discovery_results.json for full results"
        )
        print("2. Look for your personal spaces in the user_spaces section")
        print("3. Run the data extractor on spaces that contain your content")

    except Exception as e:
        print(f"❌ Discovery failed: {e}")


if __name__ == "__main__":
    main()
