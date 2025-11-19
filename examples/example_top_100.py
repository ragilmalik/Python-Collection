#!/usr/bin/env python3
"""
Example: Collect Top 100 Python Repositories
Fast collection without README (takes ~5 minutes)
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from github_to_excel import GitHubCollector, ExcelExporter

def main():
    print("🚀 Collecting Top 100 Python Repositories...")
    print("=" * 60)

    # Initialize collector
    collector = GitHubCollector()

    # Collect top 100 repos (no README for speed)
    repos = collector.collect_repos_comprehensive(
        language='python',
        min_stars=1000,
        max_repos=100,
        include_readme=False
    )

    # Export to Excel
    exporter = ExcelExporter('top_100_python_repos.xlsx')
    exporter.export(repos, include_readme=False)

    print(f"\n✅ Done! Collected {len(repos)} repositories")
    print(f"📂 File: top_100_python_repos.xlsx")

if __name__ == '__main__':
    main()
