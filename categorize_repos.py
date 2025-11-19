#!/usr/bin/env python3
"""
Categorize existing repositories
"""
import json
from typing import List, Dict

# Categories based on common topics/keywords
CATEGORIES = {
    'Web Frameworks': ['django', 'flask', 'fastapi', 'tornado', 'pyramid', 'bottle', 'web-framework', 'aiohttp', 'sanic'],
    'Machine Learning & AI': ['machine-learning', 'deep-learning', 'neural-network', 'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'ai', 'artificial-intelligence'],
    'Data Science & Analytics': ['data-science', 'data-analysis', 'pandas', 'numpy', 'jupyter', 'analytics', 'data-visualization', 'matplotlib'],
    'DevOps & Automation': ['devops', 'automation', 'ansible', 'docker', 'kubernetes', 'ci-cd', 'deployment', 'infrastructure'],
    'Testing': ['testing', 'pytest', 'unittest', 'test-automation', 'selenium', 'testing-tools'],
    'Web Scraping': ['web-scraping', 'scraping', 'crawler', 'beautifulsoup', 'scrapy', 'selenium'],
    'CLI Tools': ['cli', 'command-line', 'terminal', 'console', 'cli-app'],
    'API Development': ['api', 'rest-api', 'graphql', 'api-wrapper', 'api-client'],
    'Security & Cryptography': ['security', 'cryptography', 'penetration-testing', 'cybersecurity', 'encryption'],
    'Computer Vision': ['computer-vision', 'image-processing', 'opencv', 'image-recognition'],
    'Natural Language Processing': ['nlp', 'natural-language-processing', 'text-processing', 'language-model'],
    'Game Development': ['game', 'pygame', 'game-development', 'game-engine'],
    'Networking': ['networking', 'network', 'socket', 'http', 'tcp', 'udp'],
    'Database': ['database', 'sql', 'orm', 'sqlalchemy', 'mongodb', 'redis', 'postgresql'],
    'GUI Applications': ['gui', 'desktop', 'tkinter', 'pyqt', 'wxpython', 'kivy'],
    'Scientific Computing': ['scientific-computing', 'scipy', 'simulation', 'mathematics', 'physics'],
    'Audio & Video': ['audio', 'video', 'multimedia', 'music', 'sound'],
    'Utilities & Tools': ['utility', 'tools', 'helper', 'library'],
}

def categorize_repo(repo: Dict) -> List[str]:
    """Categorize a repository based on its topics and description"""
    categories = []
    repo_topics = [t.lower() for t in repo.get('topics', [])]
    repo_desc = repo.get('description', '').lower()
    repo_name = repo.get('name', '').lower()

    for category, keywords in CATEGORIES.items():
        for keyword in keywords:
            if (keyword in repo_topics or
                keyword in repo_desc or
                keyword in repo_name):
                categories.append(category)
                break

    # If no category found, put in "Utilities & Tools"
    if not categories:
        categories.append('Utilities & Tools')

    return categories

def organize_by_category(repos: List[Dict]) -> Dict[str, List[Dict]]:
    """Organize repositories by category"""
    categorized = {cat: [] for cat in CATEGORIES.keys()}

    for repo in repos:
        categories = categorize_repo(repo)
        for category in categories:
            if category in categorized:
                categorized[category].append(repo)

    # Sort each category by stars
    for category in categorized:
        categorized[category].sort(key=lambda x: x['stars'], reverse=True)

    # Remove empty categories
    categorized = {k: v for k, v in categorized.items() if v}

    return categorized

def main():
    print("Loading repositories...")
    with open('repos_data.json', 'r', encoding='utf-8') as f:
        repos = json.load(f)

    print(f"Total repositories: {len(repos)}")

    print("Categorizing repositories...")
    categorized = organize_by_category(repos)

    print("Saving categorized data...")
    with open('repos_categorized.json', 'w', encoding='utf-8') as f:
        json.dump(categorized, f, indent=2, ensure_ascii=False)

    print("\nCategory Summary:")
    print("=" * 60)
    for category, cat_repos in sorted(categorized.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"{category}: {len(cat_repos)} repositories")

    print("\n✅ Done!")

if __name__ == '__main__':
    main()
