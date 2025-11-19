#!/usr/bin/env python3
"""
README Generator for Python Repository Collection
Creates a beautiful README with collapsible sections and proper formatting
"""

import json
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

def create_repo_table_row(repo: Dict, index: int, truncate: bool = False) -> str:
    """Create a single table row for a repository"""
    name = escape_markdown(repo['name'])
    full_name = escape_markdown(repo['full_name'])
    description = escape_markdown(repo['description'])

    # HARD LIMIT: Max 300 characters for descriptions to prevent table overflow
    # Top visible rows get 100 chars, collapsible get 300 chars max
    if truncate:
        # Top visible rows - shorter for readability
        if len(description) > 100:
            description = description[:97] + '...'
    else:
        # Collapsible sections - hard limit to 300 chars
        if len(description) > 300:
            description = description[:297] + '...'

    stars = format_number(repo['stars'])
    updated = format_date(repo['last_updated'])

    return f"| {index} | [{name}]({repo['html_url']}) | {description} | ⭐ {stars} | {updated} |"

def generate_category_section(category: str, repos: List[Dict], show_top: int = 10) -> str:
    """Generate a category section with top repos and collapsible rest"""
    section = f"\n## {category}\n\n"

    if not repos:
        return section + "*No repositories in this category yet.*\n"

    # Table header
    section += "| # | Repository | Description | Stars | Last Update |\n"
    section += "|---|------------|-------------|-------|-------------|\n"

    # Top repos (always visible) - truncate for better readability
    top_repos = repos[:show_top]
    for idx, repo in enumerate(top_repos, 1):
        section += create_repo_table_row(repo, idx, truncate=True) + "\n"

    # Remaining repos in collapsible section - show full descriptions
    remaining_repos = repos[show_top:]
    if remaining_repos:
        section += "\n<details>\n"
        section += f"<summary>Show {len(remaining_repos)} more {category} repositories...</summary>\n\n"
        section += "| # | Repository | Description | Stars | Last Update |\n"
        section += "|---|------------|-------------|-------|-------------|\n"

        for idx, repo in enumerate(remaining_repos, show_top + 1):
            # Don't truncate descriptions in collapsible sections
            section += create_repo_table_row(repo, idx, truncate=False) + "\n"

        section += "\n</details>\n"

    return section

def generate_toc(categorized: Dict[str, List[Dict]]) -> str:
    """Generate table of contents"""
    toc = "\n## 📚 Table of Contents\n\n"

    for category in sorted(categorized.keys()):
        count = len(categorized[category])
        # Convert category name to anchor link
        anchor = category.lower().replace(' & ', '-').replace(' ', '-')
        toc += f"- [{category}](#{anchor}) ({count} repositories)\n"

    return toc

def generate_readme(categorized_file: str = 'repos_categorized.json', output_file: str = 'README.md'):
    """Generate the complete README"""

    # Load categorized data
    with open(categorized_file, 'r', encoding='utf-8') as f:
        categorized = json.load(f)

    # Sort categories by number of repos (descending)
    categorized = dict(sorted(categorized.items(), key=lambda x: len(x[1]), reverse=True))

    # Calculate total UNIQUE repos (avoid double counting)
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

    readme += "> 🚀 The most comprehensive and immersive collection of Python projects on GitHub.\n"
    readme += "> Curated with ❤️ for developers, by developers.\n\n"

    # Statistics
    readme += "## 📊 Collection Statistics\n\n"
    readme += f"- **Total Projects**: {format_number(total_repos)}\n"
    readme += f"- **Total Stars**: ⭐ {format_number(total_stars)}\n"
    readme += f"- **Categories**: {len(categorized)}\n"
    readme += f"- **Last Updated**: {datetime.now().strftime('%Y-%m-%d')}\n"

    # Description
    readme += "\n## 🎯 About This Collection\n\n"
    readme += "This repository contains a carefully curated list of the most popular and influential Python projects on GitHub. "
    readme += "Each project is categorized by its primary purpose and sorted by popularity (star count).\n\n"
    readme += "**Features:**\n"
    readme += "- ✨ Top 10 projects displayed for each category\n"
    readme += "- 📦 Additional projects available in collapsible sections\n"
    readme += "- ⭐ Sorted by GitHub stars (highest to lowest)\n"
    readme += "- 📅 Last update date for each project\n"
    readme += "- 🔗 Direct links to all repositories\n"

    # Table of Contents
    readme += generate_toc(categorized)

    # Add horizontal rule
    readme += "\n---\n"

    # Generate category sections
    for category, repos in categorized.items():
        readme += generate_category_section(category, repos, show_top=10)
        readme += "\n"

    # Footer
    readme += "\n---\n\n"
    readme += "## 🤝 Contributing\n\n"
    readme += "Found an amazing Python project that should be here? Feel free to open an issue or submit a pull request!\n\n"
    readme += "## 📝 License\n\n"
    readme += "This collection is available under the MIT License. Individual projects have their own licenses.\n\n"
    readme += "## 🌟 Show Your Support\n\n"
    readme += "If you find this collection helpful, please consider giving it a ⭐ star on GitHub!\n\n"
    readme += "---\n\n"
    readme += f"*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC*\n"
    readme += "\n*Made with ❤️ by the Python community*\n"

    # Write to file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(readme)

    print(f"README generated successfully: {output_file}")
    print(f"Total repositories: {total_repos}")
    print(f"Total categories: {len(categorized)}")

if __name__ == '__main__':
    generate_readme()
