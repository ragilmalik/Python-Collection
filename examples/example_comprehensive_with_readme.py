#!/usr/bin/env python3
"""
Example: Comprehensive Collection with README
Collects Python repos with 100+ stars including full README content
This will take several hours depending on the number of repos!
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from github_to_excel import GitHubCollector, ExcelExporter
from datetime import datetime

def main():
    print("🚀 Comprehensive Python Repository Collection with README")
    print("=" * 60)
    print("⚠️  This will take several hours!")
    print("=" * 60)

    # Get user confirmation
    response = input("\nContinue? (y/n): ")
    if response.lower() != 'y':
        print("Cancelled.")
        return

    # Initialize collector
    collector = GitHubCollector()

    # Collect repos with README
    repos = collector.collect_repos_comprehensive(
        language='python',
        min_stars=100,
        max_repos=5000,  # Limit to 5000 for reasonable time
        include_readme=True
    )

    # Export to Excel
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f'python_comprehensive_{timestamp}.xlsx'

    exporter = ExcelExporter(filename)
    exporter.export(repos, include_readme=True)

    print(f"\n{'='*60}")
    print(f"✅ Done! Collected {len(repos)} repositories with README")
    print(f"📂 File: {filename}")
    print(f"💾 File size: {os.path.getsize(filename) / 1024 / 1024:.2f} MB")
    print(f"{'='*60}")

if __name__ == '__main__':
    main()
