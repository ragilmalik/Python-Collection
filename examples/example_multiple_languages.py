#!/usr/bin/env python3
"""
Example: Collect Top Projects from Multiple Languages
Collects top 50 repos from Python, JavaScript, Go, and Rust
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from github_to_excel import GitHubCollector, ExcelExporter
from datetime import datetime

def main():
    print("🚀 Multi-Language Repository Collection")
    print("=" * 60)

    languages = ['python', 'javascript', 'go', 'rust', 'java']
    collector = GitHubCollector()

    for lang in languages:
        print(f"\n📊 Collecting {lang.upper()} repositories...")

        repos = collector.collect_repos_comprehensive(
            language=lang,
            min_stars=1000,
            max_repos=50,
            include_readme=False
        )

        filename = f'{lang}_top_50_{datetime.now().strftime("%Y%m%d")}.xlsx'
        exporter = ExcelExporter(filename)
        exporter.export(repos, include_readme=False)

        print(f"✅ {lang}: {len(repos)} repos → {filename}")

    print(f"\n{'='*60}")
    print("🎉 All collections complete!")

if __name__ == '__main__':
    main()
