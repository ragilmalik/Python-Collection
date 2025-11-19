#!/usr/bin/env python3
"""
GitHub Repository to Excel Exporter
====================================
One-click solution to collect GitHub repositories and export to Excel with README content.

Author: Python Collection Project
License: MIT
"""

import requests
import json
import time
import os
import sys
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
import base64

class GitHubCollector:
    """Collects repository data from GitHub API"""

    def __init__(self, token: Optional[str] = None):
        self.base_url = "https://api.github.com"
        self.token = token or os.environ.get('GITHUB_TOKEN', '')
        self.headers = {
            'Accept': 'application/vnd.github.v3+json',
        }
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'

        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def check_rate_limit(self):
        """Check and display current rate limit status"""
        try:
            response = self.session.get(f"{self.base_url}/rate_limit")
            if response.status_code == 200:
                data = response.json()
                core = data['resources']['core']
                remaining = core['remaining']
                reset_time = datetime.fromtimestamp(core['reset'])

                print(f"Rate Limit: {remaining}/{core['limit']} remaining")
                print(f"Resets at: {reset_time.strftime('%Y-%m-%d %H:%M:%S')}")

                return remaining
        except Exception as e:
            print(f"Warning: Could not check rate limit: {e}")
        return None

    def wait_for_rate_limit(self):
        """Wait if rate limit is exhausted"""
        try:
            response = self.session.get(f"{self.base_url}/rate_limit")
            if response.status_code == 200:
                data = response.json()
                core = data['resources']['core']

                if core['remaining'] < 10:
                    reset_time = datetime.fromtimestamp(core['reset'])
                    wait_seconds = (reset_time - datetime.now()).total_seconds() + 5

                    if wait_seconds > 0:
                        print(f"\n⏳ Rate limit low. Waiting {int(wait_seconds)} seconds...")
                        time.sleep(wait_seconds)
        except Exception as e:
            print(f"Warning: Could not check rate limit: {e}")
            time.sleep(60)

    def search_repositories(self, query: str, sort: str = 'stars', max_results: int = None) -> List[Dict]:
        """
        Search repositories with pagination to get ALL results
        GitHub API returns max 1000 results per query, so we need multiple queries
        """
        all_repos = []
        page = 1
        per_page = 100

        while True:
            if max_results and len(all_repos) >= max_results:
                break

            params = {
                'q': query,
                'sort': sort,
                'order': 'desc',
                'per_page': per_page,
                'page': page
            }

            try:
                self.wait_for_rate_limit()

                response = self.session.get(
                    f"{self.base_url}/search/repositories",
                    params=params,
                    timeout=30
                )

                if response.status_code == 403:
                    print("⏳ Rate limit exceeded. Waiting 60 seconds...")
                    time.sleep(60)
                    continue

                if response.status_code != 200:
                    print(f"Error {response.status_code}: {response.text}")
                    break

                data = response.json()
                items = data.get('items', [])

                if not items:
                    break

                all_repos.extend(items)
                total_count = min(data.get('total_count', 0), 1000)  # GitHub limits to 1000

                print(f"📥 Fetched {len(all_repos)}/{total_count} repositories (Page {page})")

                if len(items) < per_page or len(all_repos) >= total_count:
                    break

                page += 1
                time.sleep(1)  # Be nice to the API

            except requests.exceptions.RequestException as e:
                print(f"❌ Error fetching page {page}: {e}")
                time.sleep(5)
                continue
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                break

        return all_repos

    def fetch_readme(self, owner: str, repo: str) -> Optional[str]:
        """Fetch README content for a repository"""
        try:
            self.wait_for_rate_limit()

            response = self.session.get(
                f"{self.base_url}/repos/{owner}/{repo}/readme",
                timeout=15
            )

            if response.status_code == 200:
                data = response.json()
                content = base64.b64decode(data['content']).decode('utf-8')
                return content

        except Exception as e:
            print(f"  ⚠️  Could not fetch README for {owner}/{repo}: {e}")

        return None

    def collect_repos_comprehensive(self, language: str = 'python', min_stars: int = 0,
                                   max_repos: int = None, include_readme: bool = True) -> List[Dict]:
        """
        Comprehensive collection using multiple search strategies to get MORE than 1000 repos
        """
        print(f"\n{'='*70}")
        print(f"🚀 Starting Comprehensive GitHub Collection")
        print(f"{'='*70}")
        print(f"Language: {language}")
        print(f"Minimum Stars: {min_stars}")
        print(f"Include README: {include_readme}")
        print(f"{'='*70}\n")

        self.check_rate_limit()

        all_repos_dict = {}  # Use dict to avoid duplicates

        # Strategy 1: Top repos by stars
        print("\n📊 Strategy 1: Collecting top repositories by stars...")
        query = f"language:{language} stars:>={min_stars}"
        repos = self.search_repositories(query, sort='stars', max_results=max_repos)

        for repo in repos:
            all_repos_dict[repo['id']] = repo

        print(f"✅ Collected {len(all_repos_dict)} unique repositories so far\n")

        # Strategy 2: Recently updated repos (if we want more)
        if not max_repos or len(all_repos_dict) < max_repos:
            print("\n📊 Strategy 2: Collecting recently updated repositories...")
            query = f"language:{language} stars:>={min_stars}"
            repos = self.search_repositories(query, sort='updated', max_results=max_repos)

            for repo in repos:
                all_repos_dict[repo['id']] = repo

            print(f"✅ Total unique repositories: {len(all_repos_dict)}\n")

        # Strategy 3: Collect by star ranges (to get more than 1000)
        if not max_repos or len(all_repos_dict) < max_repos:
            star_ranges = [
                (10000, None),
                (5000, 9999),
                (1000, 4999),
                (500, 999),
                (100, 499),
                (50, 99),
                (10, 49),
                (min_stars, 9)
            ]

            print("\n📊 Strategy 3: Collecting by star ranges to get complete coverage...")

            for min_s, max_s in star_ranges:
                if min_s < min_stars:
                    continue

                if max_s:
                    query = f"language:{language} stars:{min_s}..{max_s}"
                    range_str = f"{min_s}-{max_s}"
                else:
                    query = f"language:{language} stars:>={min_s}"
                    range_str = f"{min_s}+"

                print(f"  🔍 Star range: {range_str}")
                repos = self.search_repositories(query, sort='stars', max_results=1000)

                new_repos = 0
                for repo in repos:
                    if repo['id'] not in all_repos_dict:
                        all_repos_dict[repo['id']] = repo
                        new_repos += 1

                print(f"  ✅ Added {new_repos} new repositories (Total: {len(all_repos_dict)})")

                if max_repos and len(all_repos_dict) >= max_repos:
                    break

                time.sleep(2)

        # Convert dict back to list and sort by stars
        all_repos = list(all_repos_dict.values())
        all_repos.sort(key=lambda x: x['stargazers_count'], reverse=True)

        # Limit to max_repos if specified
        if max_repos:
            all_repos = all_repos[:max_repos]

        print(f"\n{'='*70}")
        print(f"✅ Collection Complete: {len(all_repos)} repositories")
        print(f"{'='*70}\n")

        # Fetch README content if requested
        if include_readme:
            print(f"\n📖 Fetching README files for {len(all_repos)} repositories...")
            print("This may take a while...\n")

            for idx, repo in enumerate(all_repos, 1):
                owner = repo['owner']['login']
                name = repo['name']

                print(f"[{idx}/{len(all_repos)}] Fetching README for {owner}/{name}...")

                readme = self.fetch_readme(owner, name)
                repo['readme_content'] = readme if readme else "README not available"

                # Progress indicator every 10 repos
                if idx % 10 == 0:
                    remaining = self.check_rate_limit()
                    if remaining and remaining < 100:
                        print("⏳ Rate limit getting low, slowing down...")
                        time.sleep(3)

                time.sleep(0.5)  # Be respectful to the API

        return all_repos


class ExcelExporter:
    """Exports repository data to beautifully formatted Excel file"""

    def __init__(self, filename: str = 'github_repos.xlsx'):
        self.filename = filename
        self.workbook = openpyxl.Workbook()

    def format_header(self, ws, headers: List[str]):
        """Format the header row"""
        header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        header_font = Font(bold=True, color='FFFFFF', size=12)
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = border

        ws.row_dimensions[1].height = 30

    def export(self, repos: List[Dict], include_readme: bool = True):
        """Export repositories to Excel with beautiful formatting"""
        print(f"\n{'='*70}")
        print(f"📊 Exporting to Excel: {self.filename}")
        print(f"{'='*70}\n")

        # Main sheet with repository data
        ws = self.workbook.active
        ws.title = "Repositories"

        # Define headers
        if include_readme:
            headers = [
                'Rank', 'Repository Name', 'Full Name', 'Description',
                'Stars', 'Forks', 'Language', 'Topics',
                'Homepage', 'License', 'Created Date', 'Last Updated',
                'URL', 'README Preview'
            ]
        else:
            headers = [
                'Rank', 'Repository Name', 'Full Name', 'Description',
                'Stars', 'Forks', 'Language', 'Topics',
                'Homepage', 'License', 'Created Date', 'Last Updated', 'URL'
            ]

        self.format_header(ws, headers)

        # Add data
        border = Border(
            left=Side(style='thin', color='CCCCCC'),
            right=Side(style='thin', color='CCCCCC'),
            top=Side(style='thin', color='CCCCCC'),
            bottom=Side(style='thin', color='CCCCCC')
        )

        for idx, repo in enumerate(repos, 1):
            row_num = idx + 1

            # Alternate row colors
            if idx % 2 == 0:
                fill = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')
            else:
                fill = PatternFill(start_color='FFFFFF', end_color='FFFFFF', fill_type='solid')

            # Prepare data
            topics = ', '.join(repo.get('topics', [])[:10])  # Limit topics
            description = repo.get('description', 'No description')[:500]  # Limit length
            created = datetime.strptime(repo['created_at'], '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d')
            updated = datetime.strptime(repo['updated_at'], '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d')
            license_name = repo.get('license', {}).get('name', 'N/A') if repo.get('license') else 'N/A'

            row_data = [
                idx,
                repo['name'],
                repo['full_name'],
                description,
                repo['stargazers_count'],
                repo['forks_count'],
                repo.get('language', 'N/A'),
                topics,
                repo.get('homepage', ''),
                license_name,
                created,
                updated,
                repo['html_url']
            ]

            if include_readme:
                readme_preview = repo.get('readme_content', 'Not available')
                if readme_preview and len(readme_preview) > 1000:
                    readme_preview = readme_preview[:1000] + '\n\n... (truncated, see README sheet for full content)'
                row_data.append(readme_preview)

            # Write row
            for col_num, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_num, column=col_num)
                cell.value = value
                cell.fill = fill
                cell.border = border
                cell.alignment = Alignment(vertical='top', wrap_text=True)

                # Special formatting for numbers
                if col_num in [5, 6]:  # Stars and Forks
                    cell.number_format = '#,##0'
                    cell.alignment = Alignment(horizontal='right', vertical='top')

            if idx % 100 == 0:
                print(f"  ✍️  Written {idx}/{len(repos)} rows...")

        # Adjust column widths
        column_widths = {
            'A': 8,   # Rank
            'B': 30,  # Repository Name
            'C': 40,  # Full Name
            'D': 60,  # Description
            'E': 12,  # Stars
            'F': 12,  # Forks
            'G': 15,  # Language
            'H': 30,  # Topics
            'I': 30,  # Homepage
            'J': 20,  # License
            'K': 15,  # Created Date
            'L': 15,  # Last Updated
            'M': 50,  # URL
        }

        if include_readme:
            column_widths['N'] = 80  # README Preview

        for col, width in column_widths.items():
            ws.column_dimensions[col].width = width

        ws.freeze_panes = 'A2'  # Freeze header row

        # Create separate README sheet if included
        if include_readme:
            print("\n  📝 Creating detailed README sheet...")
            readme_ws = self.workbook.create_sheet("README Details")

            readme_headers = ['Rank', 'Repository', 'URL', 'Full README Content']
            self.format_header(readme_ws, readme_headers)

            for idx, repo in enumerate(repos, 1):
                row_num = idx + 1

                readme_content = repo.get('readme_content', 'README not available')

                readme_ws.cell(row=row_num, column=1).value = idx
                readme_ws.cell(row=row_num, column=2).value = repo['full_name']
                readme_ws.cell(row=row_num, column=3).value = repo['html_url']
                readme_ws.cell(row=row_num, column=4).value = readme_content

                # Format cells
                for col_num in range(1, 5):
                    cell = readme_ws.cell(row=row_num, column=col_num)
                    cell.alignment = Alignment(vertical='top', wrap_text=True)
                    cell.border = border

            # Set column widths for README sheet
            readme_ws.column_dimensions['A'].width = 8
            readme_ws.column_dimensions['B'].width = 40
            readme_ws.column_dimensions['C'].width = 50
            readme_ws.column_dimensions['D'].width = 100

            readme_ws.freeze_panes = 'A2'

        # Create summary sheet
        print("  📊 Creating summary sheet...")
        summary_ws = self.workbook.create_sheet("Summary", 0)

        # Summary statistics
        total_repos = len(repos)
        total_stars = sum(r['stargazers_count'] for r in repos)
        total_forks = sum(r['forks_count'] for r in repos)
        languages = {}
        licenses = {}

        for repo in repos:
            lang = repo.get('language', 'Unknown')
            languages[lang] = languages.get(lang, 0) + 1

            lic = repo.get('license', {}).get('name', 'No License') if repo.get('license') else 'No License'
            licenses[lic] = licenses.get(lic, 0) + 1

        # Write summary
        summary_ws['A1'] = 'GitHub Repository Collection Summary'
        summary_ws['A1'].font = Font(bold=True, size=16, color='366092')

        row = 3
        summary_data = [
            ('Total Repositories:', total_repos),
            ('Total Stars:', f'{total_stars:,}'),
            ('Total Forks:', f'{total_forks:,}'),
            ('Average Stars per Repo:', f'{total_stars/total_repos:,.0f}' if total_repos > 0 else 'N/A'),
            ('Generated Date:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
        ]

        for label, value in summary_data:
            summary_ws[f'A{row}'] = label
            summary_ws[f'A{row}'].font = Font(bold=True)
            summary_ws[f'B{row}'] = value
            row += 1

        # Top languages
        row += 2
        summary_ws[f'A{row}'] = 'Top Languages'
        summary_ws[f'A{row}'].font = Font(bold=True, size=12)
        row += 1

        for lang, count in sorted(languages.items(), key=lambda x: x[1], reverse=True)[:10]:
            summary_ws[f'A{row}'] = lang
            summary_ws[f'B{row}'] = count
            row += 1

        # Top licenses
        row += 2
        summary_ws[f'A{row}'] = 'Top Licenses'
        summary_ws[f'A{row}'].font = Font(bold=True, size=12)
        row += 1

        for lic, count in sorted(licenses.items(), key=lambda x: x[1], reverse=True)[:10]:
            summary_ws[f'A{row}'] = lic
            summary_ws[f'B{row}'] = count
            row += 1

        summary_ws.column_dimensions['A'].width = 30
        summary_ws.column_dimensions['B'].width = 20

        # Save workbook
        print(f"\n  💾 Saving workbook...")
        self.workbook.save(self.filename)

        print(f"\n{'='*70}")
        print(f"✅ Excel file created successfully: {self.filename}")
        print(f"{'='*70}\n")
        print(f"📊 Sheets created:")
        print(f"  1. Summary - Collection statistics")
        print(f"  2. Repositories - Main data with {len(repos)} repositories")
        if include_readme:
            print(f"  3. README Details - Full README content for all repositories")
        print(f"\nTotal file size: {os.path.getsize(self.filename) / 1024 / 1024:.2f} MB")


def main():
    """Main execution function"""
    print("\n" + "="*70)
    print("  🐍 GitHub Repository to Excel Exporter")
    print("="*70)

    # Configuration (can be loaded from config file)
    config = {
        'language': 'python',
        'min_stars': 1,
        'max_repos': 1000,  # Set to None for unlimited (will try to get as many as possible)
        'include_readme': True,
        'output_file': f'github_python_repos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    }

    # Check for config file
    if os.path.exists('config.json'):
        print("\n📄 Loading configuration from config.json...")
        with open('config.json', 'r') as f:
            user_config = json.load(f)
            config.update(user_config)

    print(f"\n⚙️  Configuration:")
    for key, value in config.items():
        print(f"  {key}: {value}")

    # Initialize collector
    collector = GitHubCollector()

    # Collect repositories
    repos = collector.collect_repos_comprehensive(
        language=config['language'],
        min_stars=config['min_stars'],
        max_repos=config['max_repos'],
        include_readme=config['include_readme']
    )

    if not repos:
        print("\n❌ No repositories collected. Exiting.")
        return

    # Export to Excel
    exporter = ExcelExporter(config['output_file'])
    exporter.export(repos, include_readme=config['include_readme'])

    print("\n" + "="*70)
    print("  ✅ ALL DONE!")
    print("="*70)
    print(f"\n📂 Your Excel file is ready: {config['output_file']}")
    print(f"📊 Contains {len(repos)} repositories with full details")
    if config['include_readme']:
        print(f"📖 README files included!")
    print("\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Process interrupted by user. Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
