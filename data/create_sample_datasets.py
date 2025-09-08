#!/usr/bin/env python3
"""
Create Sample Datasets
Generate realistic sample datasets for the multiagent system when public datasets are unavailable
"""

import json
import csv
import random
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd


class SampleDatasetCreator:
    def __init__(self):
        self.data_dir = Path("data/raw")
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # Sample data templates
        self.customer_issues = [
            "I can't log into my account",
            "My password reset isn't working",
            "I'm having trouble with billing",
            "The system is running slowly",
            "I need help with user permissions",
            "How do I access the new features?",
            "My data isn't syncing properly",
            "I'm getting error messages",
            "Can you help me with the setup process?",
            "I need to update my account information",
        ]

        self.agent_responses = [
            "I'd be happy to help you with that. Let me check your account status.",
            "I understand your concern. Let's troubleshoot this step by step.",
            "Thank you for contacting us. I can assist you with this issue.",
            "I see the problem. Let me walk you through the solution.",
            "That's a common issue. Here's how we can resolve it:",
            "I'll need to gather some information to help you better.",
            "Let me escalate this to our technical team for a quick resolution.",
            "I can guide you through the process. Are you ready to begin?",
            "I've found the issue in our system. Here's what we'll do:",
            "Thank you for your patience. I have a solution for you.",
        ]

        self.categories = [
            "account_access",
            "billing",
            "technical_support",
            "feature_request",
            "data_sync",
            "permissions",
            "setup",
            "troubleshooting",
            "general_inquiry",
        ]

        self.departments = [
            "Customer Service",
            "Technical Support",
            "Account Management",
            "Billing",
            "Product Support",
            "IT Helpdesk",
        ]

    def create_customer_service_conversations(self, num_conversations=1000):
        """Create sample customer service conversations"""
        conversations = []

        for i in range(num_conversations):
            conversation = {
                "conversation_id": f"conv_{i+1:04d}",
                "timestamp": (
                    datetime.now() - timedelta(days=random.randint(0, 365))
                ).isoformat(),
                "customer_issue": random.choice(self.customer_issues),
                "agent_response": random.choice(self.agent_responses),
                "category": random.choice(self.categories),
                "department": random.choice(self.departments),
                "resolution_time_minutes": random.randint(5, 120),
                "satisfaction_score": random.randint(1, 5),
                "resolved": random.choice([True, False]),
            }
            conversations.append(conversation)

        # Save as JSON
        output_dir = self.data_dir / "customer_service"
        output_dir.mkdir(exist_ok=True)

        json_file = output_dir / "sample_conversations.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(conversations, f, indent=2, ensure_ascii=False)

        # Save as CSV
        csv_file = output_dir / "sample_conversations.csv"
        df = pd.DataFrame(conversations)
        df.to_csv(csv_file, index=False)

        print(f"✅ Created {num_conversations} customer service conversations")
        print(f"   📄 JSON: {json_file}")
        print(f"   📊 CSV: {csv_file}")

        return conversations

    def create_faq_dataset(self, num_faqs=500):
        """Create sample FAQ dataset"""
        faq_templates = [
            {
                "question": "How do I reset my password?",
                "answer": "You can reset your password by clicking 'Forgot Password' on the login page and following the instructions sent to your email.",
                "category": "account_access",
            },
            {
                "question": "What are your business hours?",
                "answer": "Our support team is available Monday through Friday, 9 AM to 6 PM EST. Emergency support is available 24/7.",
                "category": "general_info",
            },
            {
                "question": "How do I update my billing information?",
                "answer": "You can update your billing information in the Account Settings section under 'Billing & Payments'.",
                "category": "billing",
            },
            {
                "question": "Why is the system running slowly?",
                "answer": "System performance can be affected by network connectivity, browser cache, or high server load. Try clearing your cache first.",
                "category": "technical_support",
            },
            {
                "question": "How do I add new users to my account?",
                "answer": "Go to User Management in your admin panel and click 'Add User'. Fill in the required information and set appropriate permissions.",
                "category": "user_management",
            },
        ]

        faqs = []
        for i in range(num_faqs):
            base_faq = random.choice(faq_templates)
            faq = {
                "id": f"faq_{i+1:04d}",
                "question": base_faq["question"],
                "answer": base_faq["answer"],
                "category": base_faq["category"],
                "views": random.randint(10, 1000),
                "helpful_votes": random.randint(0, 50),
                "last_updated": (
                    datetime.now() - timedelta(days=random.randint(0, 180))
                ).isoformat(),
            }
            faqs.append(faq)

        # Save FAQ dataset
        output_dir = self.data_dir / "faq"
        output_dir.mkdir(exist_ok=True)

        json_file = output_dir / "sample_faqs.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(faqs, f, indent=2, ensure_ascii=False)

        csv_file = output_dir / "sample_faqs.csv"
        df = pd.DataFrame(faqs)
        df.to_csv(csv_file, index=False)

        print(f"✅ Created {num_faqs} FAQ entries")
        print(f"   📄 JSON: {json_file}")
        print(f"   📊 CSV: {csv_file}")

        return faqs

    def create_support_tickets(self, num_tickets=800):
        """Create sample support ticket dataset"""
        priorities = ["low", "medium", "high", "urgent"]
        statuses = ["open", "in_progress", "resolved", "closed"]

        tickets = []
        for i in range(num_tickets):
            ticket = {
                "ticket_id": f"TICKET-{i+1:05d}",
                "created_at": (
                    datetime.now() - timedelta(days=random.randint(0, 90))
                ).isoformat(),
                "title": random.choice(self.customer_issues),
                "description": f"Customer is experiencing: {random.choice(self.customer_issues)}. Need assistance with resolution.",
                "category": random.choice(self.categories),
                "priority": random.choice(priorities),
                "status": random.choice(statuses),
                "assigned_department": random.choice(self.departments),
                "customer_id": f"CUST-{random.randint(1000, 9999)}",
                "resolution_notes": (
                    random.choice(self.agent_responses)
                    if random.choice([True, False])
                    else ""
                ),
                "resolution_time_hours": (
                    random.randint(1, 72) if random.choice([True, False]) else None
                ),
            }
            tickets.append(ticket)

        # Save support tickets
        output_dir = self.data_dir / "technical_support"
        output_dir.mkdir(exist_ok=True)

        json_file = output_dir / "sample_support_tickets.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(tickets, f, indent=2, ensure_ascii=False)

        csv_file = output_dir / "sample_support_tickets.csv"
        df = pd.DataFrame(tickets)
        df.to_csv(csv_file, index=False)

        print(f"✅ Created {num_tickets} support tickets")
        print(f"   📄 JSON: {json_file}")
        print(f"   📊 CSV: {csv_file}")

        return tickets

    def create_account_management_data(self, num_accounts=300):
        """Create sample account management dataset"""
        account_types = ["basic", "premium", "enterprise"]
        account_statuses = ["active", "suspended", "pending", "cancelled"]

        accounts = []
        for i in range(num_accounts):
            account = {
                "account_id": f"ACC-{i+1:06d}",
                "company_name": f"Company {i+1}",
                "account_type": random.choice(account_types),
                "status": random.choice(account_statuses),
                "created_date": (
                    datetime.now() - timedelta(days=random.randint(30, 1095))
                ).isoformat(),
                "last_login": (
                    datetime.now() - timedelta(days=random.randint(0, 30))
                ).isoformat(),
                "monthly_usage_gb": random.randint(1, 1000),
                "billing_amount": round(random.uniform(50, 5000), 2),
                "support_tickets_count": random.randint(0, 20),
                "satisfaction_score": round(random.uniform(1, 5), 1),
            }
            accounts.append(account)

        # Save account data
        output_dir = self.data_dir / "account_management"
        output_dir.mkdir(exist_ok=True)

        json_file = output_dir / "sample_accounts.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(accounts, f, indent=2, ensure_ascii=False)

        csv_file = output_dir / "sample_accounts.csv"
        df = pd.DataFrame(accounts)
        df.to_csv(csv_file, index=False)

        print(f"✅ Created {num_accounts} account records")
        print(f"   📄 JSON: {json_file}")
        print(f"   📊 CSV: {csv_file}")

        return accounts

    def create_all_sample_datasets(self):
        """Create all sample datasets"""
        print("🚀 Creating comprehensive sample datasets...")
        print("=" * 60)

        # Create all datasets
        conversations = self.create_customer_service_conversations(1000)
        faqs = self.create_faq_dataset(500)
        tickets = self.create_support_tickets(800)
        accounts = self.create_account_management_data(300)

        # Create summary
        summary = {
            "created_at": datetime.now().isoformat(),
            "datasets": {
                "customer_service_conversations": {
                    "count": len(conversations),
                    "description": "Customer service conversation examples",
                },
                "faqs": {
                    "count": len(faqs),
                    "description": "Frequently asked questions and answers",
                },
                "support_tickets": {
                    "count": len(tickets),
                    "description": "Technical support ticket examples",
                },
                "account_management": {
                    "count": len(accounts),
                    "description": "Account management data examples",
                },
            },
            "total_records": len(conversations)
            + len(faqs)
            + len(tickets)
            + len(accounts),
        }

        summary_file = self.data_dir / "sample_datasets_summary.json"
        with open(summary_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)

        print("\n" + "=" * 60)
        print("📊 SAMPLE DATASETS CREATED SUCCESSFULLY")
        print("=" * 60)
        print(f"📁 Total records: {summary['total_records']}")
        print(f"📋 Datasets: {len(summary['datasets'])}")
        print(f"💾 Storage location: {self.data_dir}")
        print(f"📄 Summary: {summary_file}")

        return summary


def main():
    """Main execution function"""
    creator = SampleDatasetCreator()
    summary = creator.create_all_sample_datasets()

    print(f"\n🎯 Next steps:")
    print("1. Review the generated datasets in data/raw/ directories")
    print("2. Customize the sample data to match your specific use cases")
    print("3. Use these datasets to train and test your multiagent system")


if __name__ == "__main__":
    main()
