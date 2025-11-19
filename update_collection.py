#!/usr/bin/env python3
"""
Update existing collection with more repos and create XLSX dump
"""

import json
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from datetime import datetime
import requests
import time
import os

# Load existing data
print("📥 Loading existing data...")
with open('repos_data.json', 'r') as f:
    existing_repos = json.load(f)

with open('repos_categorized.json', 'r') as f:
    categorized = json.load(f)

print(f"✅ Loaded {len(existing_repos)} existing repos")

# Get existing full_names to avoid duplicates
existing_names = {repo['full_name'] for repo in existing_repos}

print(f"\n🔍 Fetching 1000 more repositories...")

# Fetch more repos
token = os.environ.get('GITHUB_TOKEN', '')
headers = {'Accept': 'application/vnd.github.v3+json'}
if token:
    headers['Authorization'] = f'token {token}'

session = requests.Session()
session.headers.update(headers)

new_repos = []
page = len(existing_repos) // 100 + 1  # Start from next page

while len(new_repos) < 1000:
    params = {
        'q': 'language:python stars:>=1',
        'sort': 'stars',
        'order': 'desc',
        'per_page': 100,
        'page': page
    }

    try:
        response = session.get(
            'https://api.github.com/search/repositories',
            params=params,
            timeout=30
        )

        if response.status_code == 403:
            print("⏳ Rate limit, waiting 60s...")
            time.sleep(60)
            continue

        if response.status_code != 200:
            print(f"❌ Error {response.status_code}")
            break

        data = response.json()
        items = data.get('items', [])

        if not items:
            break

        for repo in items:
            if repo['full_name'] not in existing_names and len(new_repos) < 1000:
                # Convert to our format
                repo_data = {
                    'name': repo['name'],
                    'full_name': repo['full_name'],
                    'description': repo['description'] or 'No description provided',
                    'html_url': repo['html_url'],
                    'stars': repo['stargazers_count'],
                    'last_updated': repo['updated_at'],
                    'language': repo['language'],
                    'topics': repo.get('topics', []),
                    'homepage': repo.get('homepage', ''),
                    'license': repo.get('license', {}).get('name', 'N/A') if repo.get('license') else 'N/A',
                    'created_at': repo['created_at'],
                    'updated_at': repo['updated_at'],
                    'forks_count': repo['forks_count'],
                    'stargazers_count': repo['stargazers_count']
                }
                new_repos.append(repo_data)
                existing_names.add(repo['full_name'])

        print(f"  Page {page}: {len(new_repos)}/1000 new repos")
        page += 1
        time.sleep(1)

    except Exception as e:
        print(f"❌ Error: {e}")
        break

# Combine and sort
all_repos = existing_repos + new_repos
all_repos.sort(key=lambda x: x.get('stargazers_count', x.get('stars', 0)), reverse=True)

print(f"\n✅ Total repos: {len(all_repos)}")
print(f"📊 New repos added: {len(new_repos)}")

# Save updated data
print(f"\n💾 Saving updated data...")
with open('repos_data.json', 'w') as f:
    json.dump(all_repos, f, indent=2)

print(f"✅ Saved repos_data.json")

# Re-categorize
print(f"\n🏷️  Categorizing repositories...")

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

def categorize_repo(repo):
    categories = []
    repo_topics = [t.lower() for t in repo.get('topics', [])]
    repo_desc = (repo.get('description') or '').lower()
    repo_name = repo['name'].lower()

    for category, keywords in CATEGORIES.items():
        for keyword in keywords:
            if keyword in repo_topics or keyword in repo_desc or keyword in repo_name:
                categories.append(category)
                break

    if not categories:
        categories.append('Utilities & Tools')

    return categories

categorized_new = {cat: [] for cat in CATEGORIES.keys()}

for repo in all_repos:
    cats = categorize_repo(repo)
    for cat in cats:
        if cat in categorized_new:
            categorized_new[cat].append(repo)

# Sort each category by stars
for category in categorized_new:
    categorized_new[category].sort(key=lambda x: x.get('stargazers_count', x.get('stars', 0)), reverse=True)

# Save categorized
with open('repos_categorized.json', 'w') as f:
    json.dump(categorized_new, f, indent=2)

print(f"✅ Saved repos_categorized.json")

# Create XLSX dump
print(f"\n📊 Creating comprehensive XLSX dump...")

wb = openpyxl.Workbook()
wb.remove(wb.active)

# Styles
header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
header_font = Font(bold=True, color='FFFFFF', size=12)
border = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

def create_sheet(wb, repos, sheet_name):
    ws = wb.create_sheet(sheet_name)

    headers = ['Rank', 'Name', 'Full Name', 'Description', 'Stars', 'Forks',
               'Language', 'Topics', 'License', 'Created', 'Updated', 'URL']

    # Header
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border

    # Data
    for idx, repo in enumerate(repos, 1):
        row = idx + 1

        fill = PatternFill(
            start_color='F2F2F2' if idx % 2 == 0 else 'FFFFFF',
            end_color='F2F2F2' if idx % 2 == 0 else 'FFFFFF',
            fill_type='solid'
        )

        topics = ', '.join(repo.get('topics', [])[:10])
        desc = (repo.get('description') or 'No description')[:300]

        # Handle both field naming conventions
        if isinstance(repo.get('license'), dict):
            license_name = repo.get('license', {}).get('name', 'N/A')
        else:
            license_name = repo.get('license', 'N/A')

        created_at = repo.get('created_at', repo.get('last_updated', ''))
        updated_at = repo.get('updated_at', repo.get('last_updated', ''))

        if 'T' in created_at:
            created = datetime.strptime(created_at, '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d')
            updated = datetime.strptime(updated_at, '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d')
        else:
            created = created_at
            updated = updated_at

        stars = repo.get('stargazers_count', repo.get('stars', 0))
        forks = repo.get('forks_count', 0)

        data = [idx, repo['name'], repo['full_name'], desc,
                stars, forks,
                repo.get('language', 'N/A'), topics, license_name,
                created, updated, repo['html_url']]

        for col_num, value in enumerate(data, 1):
            cell = ws.cell(row=row, column=col_num)
            cell.value = value
            cell.fill = fill
            cell.border = border
            cell.alignment = Alignment(vertical='top', wrap_text=True)

            if col_num in [5, 6]:
                cell.number_format = '#,##0'

    # Column widths
    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 40
    ws.column_dimensions['D'].width = 60
    ws.column_dimensions['E'].width = 12
    ws.column_dimensions['F'].width = 12
    ws.column_dimensions['G'].width = 15
    ws.column_dimensions['H'].width = 40
    ws.column_dimensions['I'].width = 20
    ws.column_dimensions['J'].width = 15
    ws.column_dimensions['K'].width = 15
    ws.column_dimensions['L'].width = 50

    ws.freeze_panes = 'A2'

# Create summary sheet
ws_summary = wb.create_sheet("Summary", 0)
ws_summary['A1'] = 'Python Repository Collection - Summary'
ws_summary['A1'].font = Font(bold=True, size=16)

total_stars = sum(r.get('stargazers_count', r.get('stars', 0)) for r in all_repos)
total_forks = sum(r.get('forks_count', 0) for r in all_repos)

stats = [
    ('Total Repositories:', f'{len(all_repos):,}'),
    ('Total Stars:', f'{total_stars:,}'),
    ('Total Forks:', f'{total_forks:,}'),
    ('Average Stars:', f'{total_stars/len(all_repos):,.0f}'),
    ('Last Updated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
]

for idx, (label, value) in enumerate(stats, 3):
    ws_summary[f'A{idx}'] = label
    ws_summary[f'A{idx}'].font = Font(bold=True)
    ws_summary[f'B{idx}'] = value

ws_summary.column_dimensions['A'].width = 25
ws_summary.column_dimensions['B'].width = 30

# Create "All Projects" sheet
print("  Creating 'All Projects' sheet...")
create_sheet(wb, all_repos, "All Projects")

# Create category sheets
for category, repos in sorted(categorized_new.items(), key=lambda x: len(x[1]), reverse=True):
    if repos:
        print(f"  Creating '{category}' sheet ({len(repos)} repos)...")
        create_sheet(wb, repos, category[:31])  # Excel sheet name limit

# Save
filename = f'python_collection_full_{datetime.now().strftime("%Y%m%d")}.xlsx'
wb.save(filename)

file_size = os.path.getsize(filename) / 1024 / 1024

print(f"\n✅ Excel file created: {filename}")
print(f"💾 File size: {file_size:.2f} MB")
print(f"📊 Total sheets: {len(wb.sheetnames)}")
print(f"\nSheets:")
for sheet in wb.sheetnames:
    print(f"  • {sheet}")

print(f"\n🎉 Update complete!")
print(f"📈 Collection now has {len(all_repos):,} repositories")
