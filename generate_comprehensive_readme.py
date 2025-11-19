#!/usr/bin/env python3
"""
Comprehensive README Generator for Python Repository Collection
Creates a main README with top 20 per category + separate category README files
"""

import json
import os
from datetime import datetime
from typing import Dict, List

def format_number(num: int) -> str:
    """Format number with commas"""
    return f"{num:,}"

def format_date(date_str: str) -> str:
    """Format ISO date to readable format"""
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d')
    except:
        return date_str

def escape_markdown(text: str) -> str:
    """Escape pipe characters in markdown tables"""
    return text.replace('|', '\\|').replace('\n', ' ').replace('\r', '')

def create_repo_table_row(repo: Dict, index: int) -> str:
    """Create a single table row for a repository"""
    name = escape_markdown(repo['name'])
    description = escape_markdown(repo['description'])

    # Use 500 character limit for full descriptions
    MAX_DESC_LENGTH = 500
    if len(description) > MAX_DESC_LENGTH:
        description = description[:MAX_DESC_LENGTH - 3] + '...'

    stars = format_number(repo['stars'])
    updated = format_date(repo['last_updated'])

    return f"| {index} | [{name}]({repo['html_url']}) | {description} | ⭐ {stars} | {updated} |"

def create_category_anchor(category: str) -> str:
    """Create GitHub-compatible anchor link"""
    return category.lower().replace(' & ', '-').replace(' ', '-')

def generate_category_readme(category: str, repos: List[Dict], output_dir: str = 'categories') -> str:
    """Generate a dedicated README file for a category"""
    os.makedirs(output_dir, exist_ok=True)

    # Create filename
    filename = f"{create_category_anchor(category)}.md"
    filepath = os.path.join(output_dir, filename)

    content = f"# {category}\n\n"
    content += f"[![Back to Main](https://img.shields.io/badge/⬅️-Back%20to%20Main-blue)](../README.md)\n\n"
    content += f"**Total Repositories**: {len(repos)}\n\n"

    if repos:
        content += f"**Star Range**: ⭐ {format_number(repos[0]['stars'])} to ⭐ {format_number(repos[-1]['stars'])}\n\n"

    content += "---\n\n"
    content += "## All Repositories\n\n"
    content += "| # | Repository | Description | Stars | Last Update |\n"
    content += "|---|------------|-------------|-------|-------------|\n"

    for idx, repo in enumerate(repos, 1):
        content += create_repo_table_row(repo, idx) + "\n"

    content += "\n---\n\n"
    content += f"*Last updated: {datetime.now().strftime('%Y-%m-%d')}*\n\n"
    content += "[![Back to Main](https://img.shields.io/badge/⬅️-Back%20to%20Main-blue)](../README.md)\n"

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    return filename

def generate_main_readme(categorized: Dict[str, List[Dict]], show_top: int = 20) -> str:
    """Generate the main README with top projects and links to category files"""

    # Calculate total UNIQUE repos
    unique_repos = {}
    for category, repos in categorized.items():
        for repo in repos:
            repo_id = repo.get('id', repo['html_url'])
            if repo_id not in unique_repos:
                unique_repos[repo_id] = repo

    total_repos = len(unique_repos)
    total_stars = sum(repo['stars'] for repo in unique_repos.values())

    # Start building README
    readme = "# 🐍 The Ultimate Python Projects Collection\n\n"

    readme += "[![Awesome](https://awesome.re/badge.svg)](https://awesome.re) "
    readme += "[![GitHub stars](https://img.shields.io/github/stars/ragilmalik/Python-Collection?style=social)](https://github.com/ragilmalik/Python-Collection/stargazers)\n\n"

    readme += "> 🚀 **The most comprehensive and immersive collection of Python projects on GitHub!**\n"
    readme += "> \n"
    readme += "> Curated with ❤️ for developers, by developers. Featuring over **5,000 repositories** across **18 categories**!\n\n"

    # Statistics
    readme += "## 📊 Collection Statistics\n\n"
    readme += f"| Metric | Value |\n"
    readme += f"|--------|-------|\n"
    readme += f"| **Total Projects** | {format_number(total_repos)} |\n"
    readme += f"| **Total Stars** | ⭐ {format_number(total_stars)} |\n"
    readme += f"| **Categories** | {len(categorized)} |\n"
    readme += f"| **Last Updated** | {datetime.now().strftime('%Y-%m-%d')} |\n\n"

    # Description
    readme += "## 🎯 About This Collection\n\n"
    readme += "This repository contains the **largest curated collection** of Python projects on GitHub! "
    readme += "Every project is carefully categorized and sorted by popularity (GitHub stars).\n\n"

    readme += "### ✨ Features\n\n"
    readme += f"- 🏆 **Top {show_top}** projects displayed for each category in this README\n"
    readme += "- 📂 **Dedicated category pages** with ALL repositories (click \"View All\" links below)\n"
    readme += "- ⭐ **Sorted by GitHub stars** (highest to lowest)\n"
    readme += "- 📅 **Last update date** for each project\n"
    readme += "- 🔗 **Direct links** to all repositories\n"
    readme += "- 📈 **Regular updates** with new projects\n"
    readme += "- 🎨 **Clean, organized** presentation\n\n"

    # Quick Navigation
    readme += "## 📚 Quick Navigation\n\n"
    readme += "| Category | Repositories | Top Star | Link |\n"
    readme += "|----------|--------------|----------|------|\n"

    for category in sorted(categorized.keys()):
        count = len(categorized[category])
        anchor = create_category_anchor(category)
        top_stars = format_number(categorized[category][0]['stars']) if categorized[category] else "0"
        readme += f"| [{category}](#{anchor}) | {count} | ⭐ {top_stars} | [View All →](categories/{anchor}.md) |\n"

    readme += "\n---\n\n"

    # Generate category sections
    for category, repos in categorized.items():
        anchor = create_category_anchor(category)

        readme += f"## {category}\n\n"

        if not repos:
            readme += "*No repositories in this category yet.*\n\n"
            continue

        # Category header with stats
        readme += f"📦 **{len(repos)} repositories** | "
        readme += f"⭐ **{format_number(repos[0]['stars'])}** (highest) | "
        readme += f"[**View All {len(repos)} →**](categories/{anchor}.md)\n\n"

        # Table header
        readme += "| # | Repository | Description | Stars | Last Update |\n"
        readme += "|---|------------|-------------|-------|-------------|\n"

        # Top repos (show_top most popular)
        top_repos = repos[:show_top]
        for idx, repo in enumerate(top_repos, 1):
            readme += create_repo_table_row(repo, idx) + "\n"

        # Link to full category file
        remaining = len(repos) - show_top
        if remaining > 0:
            readme += f"\n[**📂 View all {len(repos)} {category} repositories →**](categories/{anchor}.md)\n"

        readme += "\n---\n\n"

    # Footer
    readme += "## 🤝 Contributing\n\n"
    readme += "Found an amazing Python project that should be here? Contributions are welcome!\n\n"
    readme += "1. Fork this repository\n"
    readme += "2. Add your project to the appropriate category\n"
    readme += "3. Submit a pull request\n\n"

    readme += "**Contribution Guidelines:**\n"
    readme += "- Project must be primarily written in Python\n"
    readme += "- Must have clear documentation\n"
    readme += "- Should be actively maintained (or historically significant)\n"
    readme += "- Include accurate description and metadata\n\n"

    readme += "## 📝 License\n\n"
    readme += "This collection is available under the MIT License. Individual projects have their own licenses.\n\n"

    readme += "## 🌟 Show Your Support\n\n"
    readme += "If you find this collection helpful:\n\n"
    readme += "- ⭐ **Star this repository** on GitHub\n"
    readme += "- 🔄 **Share it** with fellow developers\n"
    readme += "- 🤝 **Contribute** your favorite Python projects\n\n"

    readme += "## 🔍 Explore By Category\n\n"

    for category in sorted(categorized.keys()):
        anchor = create_category_anchor(category)
        count = len(categorized[category])
        readme += f"- [{category}](categories/{anchor}.md) - {count} repositories\n"

    readme += "\n---\n\n"
    readme += f"*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC*\n\n"
    readme += "**Made with ❤️ by the Python community**\n\n"
    readme += "[![Star History Chart](https://api.star-history.com/svg?repos=ragilmalik/Python-Collection&type=Date)](https://star-history.com/#ragilmalik/Python-Collection&Date)\n"

    return readme

def main():
    print("\n" + "="*70)
    print("🐍 Generating Comprehensive README Structure")
    print("="*70 + "\n")

    # Load categorized data
    print("📂 Loading categorized data...")
    with open('repos_categorized.json', 'r', encoding='utf-8') as f:
        categorized = json.load(f)

    # Sort categories by number of repos (descending)
    categorized = dict(sorted(categorized.items(), key=lambda x: len(x[1]), reverse=True))

    print(f"✅ Loaded {len(categorized)} categories")

    # Generate category README files
    print("\n📝 Generating category README files...")
    for category, repos in categorized.items():
        filename = generate_category_readme(category, repos)
        print(f"   ✅ {category}: {len(repos)} repos → categories/{filename}")

    # Generate main README
    print("\n📝 Generating main README...")
    main_readme = generate_main_readme(categorized, show_top=20)

    with open('README.md', 'w', encoding='utf-8') as f:
        f.write(main_readme)

    print("   ✅ Main README.md generated")

    # Summary
    total_repos = sum(len(repos) for repos in categorized.values())
    print("\n" + "="*70)
    print("✅ Generation Complete!")
    print("="*70)
    print(f"📊 Total repositories: {total_repos}")
    print(f"📂 Categories: {len(categorized)}")
    print(f"📄 Files generated: 1 main README + {len(categorized)} category READMEs")
    print("="*70 + "\n")

if __name__ == '__main__':
    main()
