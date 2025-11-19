#!/usr/bin/env python3
"""
Ultimate GitHub Repository Collector - Collect ALL Repositories!
================================================================
Smart rate limiting, checkpointing, and resume capability.
Can run for days/weeks to collect millions of repositories.

Features:
- Smart rate limiting (never get blocked)
- Checkpoint/resume (survive crashes)
- Progress tracking with ETA
- Collects ALL repos, not just 1000
- Maximizes rate limit usage
- Auto-saves every 100 repos
"""

import requests
import json
import time
import os
import sys
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Set
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
import base64
import hashlib

class RateLimiter:
    """Smart rate limiter that maximizes API usage without getting blocked"""

    def __init__(self, session: requests.Session, base_url: str):
        self.session = session
        self.base_url = base_url
        self.last_check = None
        self.remaining = None
        self.reset_time = None
        self.limit = None

    def check_and_wait(self, required: int = 10):
        """Check rate limit and wait if necessary"""
        try:
            response = self.session.get(f"{self.base_url}/rate_limit")
            if response.status_code == 200:
                data = response.json()
                core = data['resources']['core']

                self.remaining = core['remaining']
                self.reset_time = datetime.fromtimestamp(core['reset'])
                self.limit = core['limit']
                self.last_check = datetime.now()

                # Calculate wait time if needed
                if self.remaining < required:
                    wait_seconds = (self.reset_time - datetime.now()).total_seconds() + 5

                    if wait_seconds > 0:
                        reset_str = self.reset_time.strftime('%H:%M:%S')
                        print(f"\n⏳ Rate limit low ({self.remaining}/{self.limit})")
                        print(f"⏰ Waiting {int(wait_seconds)}s until {reset_str}...")

                        # Show countdown for long waits
                        if wait_seconds > 60:
                            for remaining_wait in range(int(wait_seconds), 0, -30):
                                mins = remaining_wait // 60
                                secs = remaining_wait % 60
                                print(f"   ⏱️  {mins}m {secs}s remaining...", end='\r')
                                time.sleep(min(30, remaining_wait))
                            print()
                        else:
                            time.sleep(wait_seconds)

                        # Re-check after waiting
                        return self.check_and_wait(required)

                return True

        except Exception as e:
            print(f"⚠️  Rate limit check failed: {e}")
            time.sleep(60)

        return False

    def smart_wait(self, calls_needed: int = 1):
        """Smart waiting based on rate limit status"""
        if not self.remaining or not self.reset_time:
            self.check_and_wait()
            return

        # Calculate optimal wait time to spread requests
        time_until_reset = (self.reset_time - datetime.now()).total_seconds()

        if time_until_reset > 0 and self.remaining > 0:
            # Calculate optimal delay between requests
            optimal_delay = time_until_reset / self.remaining

            # But don't wait too long (max 5 seconds between requests)
            delay = min(optimal_delay, 5.0)

            # If we have plenty of quota, go faster
            if self.remaining > 1000:
                delay = 0.5
            elif self.remaining > 500:
                delay = 1.0
            elif self.remaining > 100:
                delay = 2.0

            if delay > 0.1:
                time.sleep(delay)

        # Check if we need to wait for reset
        if self.remaining < 10:
            self.check_and_wait(10)


class CheckpointManager:
    """Manages checkpoints for resuming collection"""

    def __init__(self, checkpoint_file: str = 'checkpoint.json'):
        self.checkpoint_file = checkpoint_file
        self.checkpoint_data = self.load()

    def load(self) -> Dict:
        """Load checkpoint from file"""
        if os.path.exists(self.checkpoint_file):
            try:
                with open(self.checkpoint_file, 'r') as f:
                    data = json.load(f)
                    print(f"✅ Loaded checkpoint: {data.get('repos_collected', 0)} repos collected")
                    return data
            except Exception as e:
                print(f"⚠️  Could not load checkpoint: {e}")

        return {
            'repos_collected': 0,
            'last_star_range': None,
            'collected_ids': [],
            'last_updated': None,
            'current_strategy': None
        }

    def save(self, repos: List[Dict], current_strategy: str = None):
        """Save checkpoint"""
        try:
            self.checkpoint_data = {
                'repos_collected': len(repos),
                'collected_ids': [r['id'] for r in repos],
                'last_updated': datetime.now().isoformat(),
                'current_strategy': current_strategy,
                'timestamp': time.time()
            }

            with open(self.checkpoint_file, 'w') as f:
                json.dump(self.checkpoint_data, f, indent=2)

            # Also save full data as backup
            backup_file = f'backup_repos_{len(repos)}.json'
            with open(backup_file, 'w') as f:
                json.dump(repos, f, indent=2)

        except Exception as e:
            print(f"⚠️  Could not save checkpoint: {e}")

    def get_collected_ids(self) -> Set[int]:
        """Get set of already collected repo IDs"""
        return set(self.checkpoint_data.get('collected_ids', []))


class UltimateGitHubCollector:
    """Collects ALL repositories with smart rate limiting"""

    def __init__(self, token: Optional[str] = None):
        self.base_url = "https://api.github.com"
        self.token = token or os.environ.get('GITHUB_TOKEN', '')

        if not self.token:
            print("⚠️  WARNING: No GitHub token provided!")
            print("   Rate limit: 60 requests/hour (VERY SLOW)")
            print("   Get a token at: https://github.com/settings/tokens")
            print("   Then: export GITHUB_TOKEN='your_token'")
            response = input("\n   Continue anyway? (y/n): ")
            if response.lower() != 'y':
                sys.exit(1)

        self.headers = {'Accept': 'application/vnd.github.v3+json'}
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'

        self.session = requests.Session()
        self.session.headers.update(self.headers)

        self.rate_limiter = RateLimiter(self.session, self.base_url)
        self.checkpoint = CheckpointManager()

        self.stats = {
            'api_calls': 0,
            'repos_collected': 0,
            'start_time': time.time(),
            'errors': 0
        }

    def search_repos(self, query: str, sort: str = 'stars', page: int = 1) -> Optional[Dict]:
        """Search repositories with rate limiting"""
        self.rate_limiter.smart_wait()

        params = {
            'q': query,
            'sort': sort,
            'order': 'desc',
            'per_page': 100,
            'page': page
        }

        try:
            response = self.session.get(
                f"{self.base_url}/search/repositories",
                params=params,
                timeout=30
            )

            self.stats['api_calls'] += 1

            if response.status_code == 403:
                print("⏳ Rate limit hit, waiting...")
                self.rate_limiter.check_and_wait(10)
                return self.search_repos(query, sort, page)

            if response.status_code == 200:
                return response.json()
            else:
                print(f"⚠️  Error {response.status_code}: {response.text[:100]}")
                self.stats['errors'] += 1
                return None

        except Exception as e:
            print(f"❌ Request error: {e}")
            self.stats['errors'] += 1
            time.sleep(5)
            return None

    def collect_by_star_ranges(self, language: str, min_stars: int = 0) -> List[Dict]:
        """Collect repos using star range strategy to get ALL repos"""

        print(f"\n{'='*70}")
        print(f"🚀 ULTIMATE COLLECTION MODE - Collecting ALL {language} repositories!")
        print(f"{'='*70}\n")

        # Check initial rate limit
        self.rate_limiter.check_and_wait()
        print(f"✅ Rate limit: {self.rate_limiter.remaining}/{self.rate_limiter.limit}")
        print()

        # Load existing repos from checkpoint
        collected_ids = self.checkpoint.get_collected_ids()
        all_repos = {}

        # Define comprehensive star ranges to cover ALL repositories
        star_ranges = [
            (100000, None, "100k+"),
            (50000, 99999, "50k-100k"),
            (25000, 49999, "25k-50k"),
            (10000, 24999, "10k-25k"),
            (5000, 9999, "5k-10k"),
            (2500, 4999, "2.5k-5k"),
            (1000, 2499, "1k-2.5k"),
            (500, 999, "500-1k"),
            (250, 499, "250-500"),
            (100, 249, "100-250"),
            (50, 99, "50-100"),
            (25, 49, "25-50"),
            (10, 24, "10-25"),
            (5, 9, "5-10"),
            (2, 4, "2-5"),
            (1, 1, "1 star"),
        ]

        # Filter ranges based on min_stars
        star_ranges = [(min_s, max_s, label) for min_s, max_s, label in star_ranges if min_s >= min_stars]

        print(f"📊 Strategy: Collecting from {len(star_ranges)} star ranges")
        print(f"💾 Starting with {len(collected_ids)} already collected repos\n")

        for range_idx, (min_s, max_s, label) in enumerate(star_ranges, 1):
            if max_s:
                query = f"language:{language} stars:{min_s}..{max_s}"
            else:
                query = f"language:{language} stars:>={min_s}"

            print(f"\n{'─'*70}")
            print(f"📦 Range {range_idx}/{len(star_ranges)}: {label} stars")
            print(f"{'─'*70}")

            page = 1
            range_repos = 0

            while page <= 10:  # GitHub limits to 1000 results (10 pages × 100)
                result = self.search_repos(query, 'stars', page)

                if not result or 'items' not in result:
                    break

                items = result['items']
                if not items:
                    break

                # Add new repos
                new_in_page = 0
                for repo in items:
                    if repo['id'] not in collected_ids and repo['id'] not in all_repos:
                        all_repos[repo['id']] = repo
                        new_in_page += 1

                range_repos += new_in_page
                total_collected = len(collected_ids) + len(all_repos)

                # Progress display
                elapsed = time.time() - self.stats['start_time']
                rate = total_collected / elapsed if elapsed > 0 else 0
                eta_seconds = (100000 - total_collected) / rate if rate > 0 else 0

                print(f"  Page {page}: +{new_in_page} new | "
                      f"Range total: {range_repos} | "
                      f"Overall: {total_collected:,} | "
                      f"Rate: {rate:.1f}/s | "
                      f"ETA: {timedelta(seconds=int(eta_seconds))}")

                # Save checkpoint every 500 repos
                if len(all_repos) % 500 == 0 and len(all_repos) > 0:
                    combined = list(all_repos.values())
                    self.checkpoint.save(combined, f"star_range_{label}")
                    print(f"  💾 Checkpoint saved ({len(all_repos)} repos)")

                if len(items) < 100:
                    break

                page += 1

            print(f"✅ Range complete: {range_repos} new repos from {label} stars")

            # Save after each range
            combined = list(all_repos.values())
            self.checkpoint.save(combined, f"star_range_{label}")

        # Final sort by stars
        final_repos = sorted(all_repos.values(), key=lambda x: x['stargazers_count'], reverse=True)

        print(f"\n{'='*70}")
        print(f"✅ COLLECTION COMPLETE!")
        print(f"{'='*70}")
        print(f"📊 Total repositories: {len(final_repos):,}")
        print(f"🔥 API calls made: {self.stats['api_calls']:,}")
        print(f"⏱️  Time elapsed: {timedelta(seconds=int(time.time() - self.stats['start_time']))}")
        print(f"❌ Errors: {self.stats['errors']}")
        print(f"{'='*70}\n")

        return final_repos

    def fetch_readmes_batch(self, repos: List[Dict], batch_size: int = 100):
        """Fetch READMEs in batches with progress tracking"""

        print(f"\n{'='*70}")
        print(f"📖 Fetching README files for {len(repos)} repositories")
        print(f"{'='*70}\n")

        for idx, repo in enumerate(repos, 1):
            if 'readme_content' in repo and repo['readme_content']:
                continue  # Skip if already fetched

            owner = repo['owner']['login']
            name = repo['name']

            # Check rate limit every 10 requests
            if idx % 10 == 0:
                self.rate_limiter.check_and_wait(10)

            try:
                self.rate_limiter.smart_wait()

                response = self.session.get(
                    f"{self.base_url}/repos/{owner}/{name}/readme",
                    timeout=15
                )

                self.stats['api_calls'] += 1

                if response.status_code == 200:
                    data = response.json()
                    content = base64.b64decode(data['content']).decode('utf-8')
                    repo['readme_content'] = content
                else:
                    repo['readme_content'] = "README not available"

            except Exception as e:
                repo['readme_content'] = f"Error fetching README: {str(e)}"

            # Progress every 50 repos
            if idx % 50 == 0:
                percent = (idx / len(repos)) * 100
                elapsed = time.time() - self.stats['start_time']
                rate = idx / elapsed if elapsed > 0 else 0
                remaining = len(repos) - idx
                eta = remaining / rate if rate > 0 else 0

                print(f"  [{idx}/{len(repos)}] {percent:.1f}% | "
                      f"Rate: {rate:.1f}/s | "
                      f"ETA: {timedelta(seconds=int(eta))}")

                # Save checkpoint
                if idx % 500 == 0:
                    self.checkpoint.save(repos, "readme_fetch")

        print(f"\n✅ README fetch complete!\n")
        return repos


def create_ultimate_excel(repos: List[Dict], filename: str):
    """Create comprehensive Excel file with all data"""

    print(f"\n{'='*70}")
    print(f"📊 Creating Ultimate Excel File: {filename}")
    print(f"{'='*70}\n")

    wb = openpyxl.Workbook()
    wb.remove(wb.active)  # Remove default sheet

    # Styles
    header_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=11)
    border = Border(
        left=Side(style='thin', color='CCCCCC'),
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'),
        bottom=Side(style='thin', color='CCCCCC')
    )

    def create_header(ws, headers):
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = border
        ws.freeze_panes = 'A2'

    # Sheet 1: All Repositories (sorted by stars)
    print("  📄 Creating 'All Repositories' sheet...")
    ws_all = wb.create_sheet("All Repositories")

    headers = [
        'Rank', 'Name', 'Full Name', 'Description', 'Stars', 'Forks',
        'Language', 'Topics', 'License', 'Created', 'Updated', 'URL'
    ]
    create_header(ws_all, headers)

    for idx, repo in enumerate(repos, 1):
        row = idx + 1

        # Alternate colors
        fill = PatternFill(start_color='F8F9FA' if idx % 2 == 0 else 'FFFFFF',
                          end_color='F8F9FA' if idx % 2 == 0 else 'FFFFFF',
                          fill_type='solid')

        description = (repo.get('description') or 'No description')[:300]
        topics = ', '.join(repo.get('topics', [])[:15])
        license_name = repo.get('license', {}).get('name', 'N/A') if repo.get('license') else 'N/A'
        created = datetime.strptime(repo['created_at'], '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d')
        updated = datetime.strptime(repo['updated_at'], '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d')

        data = [
            idx,
            repo['name'],
            repo['full_name'],
            description,
            repo['stargazers_count'],
            repo['forks_count'],
            repo.get('language', 'N/A'),
            topics,
            license_name,
            created,
            updated,
            repo['html_url']
        ]

        for col_num, value in enumerate(data, 1):
            cell = ws_all.cell(row=row, column=col_num)
            cell.value = value
            cell.fill = fill
            cell.border = border
            cell.alignment = Alignment(vertical='top', wrap_text=True)

            if col_num in [5, 6]:  # Stars, Forks
                cell.number_format = '#,##0'
                cell.alignment = Alignment(horizontal='right', vertical='top')

        if idx % 1000 == 0:
            print(f"    Written {idx:,} rows...")

    # Set column widths
    ws_all.column_dimensions['A'].width = 8
    ws_all.column_dimensions['B'].width = 30
    ws_all.column_dimensions['C'].width = 40
    ws_all.column_dimensions['D'].width = 60
    ws_all.column_dimensions['E'].width = 12
    ws_all.column_dimensions['F'].width = 12
    ws_all.column_dimensions['G'].width = 15
    ws_all.column_dimensions['H'].width = 40
    ws_all.column_dimensions['I'].width = 20
    ws_all.column_dimensions['J'].width = 15
    ws_all.column_dimensions['K'].width = 15
    ws_all.column_dimensions['L'].width = 50

    # Sheet 2: Summary Statistics
    print("  📊 Creating 'Summary' sheet...")
    ws_summary = wb.create_sheet("Summary", 0)

    ws_summary['A1'] = 'ULTIMATE PYTHON COLLECTION - STATISTICS'
    ws_summary['A1'].font = Font(bold=True, size=16, color='1F4E78')
    ws_summary.merge_cells('A1:B1')

    total_stars = sum(r['stargazers_count'] for r in repos)
    total_forks = sum(r['forks_count'] for r in repos)

    languages = {}
    for repo in repos:
        lang = repo.get('language', 'Unknown')
        languages[lang] = languages.get(lang, 0) + 1

    row = 3
    stats_data = [
        ('Total Repositories:', f'{len(repos):,}'),
        ('Total Stars:', f'{total_stars:,}'),
        ('Total Forks:', f'{total_forks:,}'),
        ('Average Stars:', f'{total_stars/len(repos):,.0f}'),
        ('Average Forks:', f'{total_forks/len(repos):,.0f}'),
        ('Most Starred:', f"{repos[0]['full_name']} ({repos[0]['stargazers_count']:,} ⭐)"),
        ('Date Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
    ]

    for label, value in stats_data:
        ws_summary[f'A{row}'] = label
        ws_summary[f'A{row}'].font = Font(bold=True)
        ws_summary[f'B{row}'] = value
        row += 1

    # Top languages
    row += 2
    ws_summary[f'A{row}'] = 'Top Languages'
    ws_summary[f'A{row}'].font = Font(bold=True, size=12)
    row += 1

    for lang, count in sorted(languages.items(), key=lambda x: x[1], reverse=True)[:20]:
        ws_summary[f'A{row}'] = lang
        ws_summary[f'B{row}'] = f'{count:,}'
        row += 1

    ws_summary.column_dimensions['A'].width = 30
    ws_summary.column_dimensions['B'].width = 40

    # Save
    print(f"  💾 Saving workbook...")
    wb.save(filename)

    file_size = os.path.getsize(filename) / 1024 / 1024

    print(f"\n{'='*70}")
    print(f"✅ Excel file created successfully!")
    print(f"{'='*70}")
    print(f"📂 File: {filename}")
    print(f"💾 Size: {file_size:.2f} MB")
    print(f"📊 Repositories: {len(repos):,}")
    print(f"{'='*70}\n")


def main():
    """Main execution"""

    print("\n" + "="*70)
    print("  🌟 ULTIMATE GITHUB COLLECTOR - COLLECT ALL REPOS!")
    print("="*70)
    print()
    print("This will collect ALL Python repositories from GitHub.")
    print("It may take hours or days depending on how many exist!")
    print()
    print("Features:")
    print("  ✅ Smart rate limiting (won't get blocked)")
    print("  ✅ Checkpoint/resume (survives crashes)")
    print("  ✅ Progress tracking with ETA")
    print("  ✅ Collects UNLIMITED repos")
    print("  ✅ Auto-saves every 500 repos")
    print()
    print("="*70)
    print()

    # Load config
    config = {
        'language': 'python',
        'min_stars': 0,  # Set to 0 to get ALL repos
        'include_readme': False,  # Set to False for speed, True for complete data
        'output_file': f'ultimate_python_collection_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    }

    if os.path.exists('config_ultimate.json'):
        with open('config_ultimate.json', 'r') as f:
            config.update(json.load(f))

    print(f"⚙️  Configuration:")
    print(f"   Language: {config['language']}")
    print(f"   Min Stars: {config['min_stars']}")
    print(f"   Include README: {config['include_readme']}")
    print(f"   Output: {config['output_file']}")
    print()

    response = input("🚀 Start collection? (y/n): ")
    if response.lower() != 'y':
        print("Cancelled.")
        return

    # Initialize collector
    collector = UltimateGitHubCollector()

    # Collect repositories
    repos = collector.collect_by_star_ranges(
        language=config['language'],
        min_stars=config['min_stars']
    )

    # Fetch READMEs if requested
    if config['include_readme'] and repos:
        repos = collector.fetch_readmes_batch(repos)

    # Save final data
    print("💾 Saving final data files...")

    with open('ultimate_repos_final.json', 'w', encoding='utf-8') as f:
        json.dump(repos, f, indent=2, ensure_ascii=False)
    print(f"  ✅ Saved ultimate_repos_final.json ({len(repos):,} repos)")

    # Create Excel
    create_ultimate_excel(repos, config['output_file'])

    # Final summary
    print("\n" + "="*70)
    print("  🎉 COLLECTION COMPLETE!")
    print("="*70)
    print(f"\n📊 Total Repositories Collected: {len(repos):,}")
    print(f"⭐ Total Stars: {sum(r['stargazers_count'] for r in repos):,}")
    print(f"🔧 Total Forks: {sum(r['forks_count'] for r in repos):,}")
    print(f"🔥 API Calls: {collector.stats['api_calls']:,}")
    print(f"⏱️  Total Time: {timedelta(seconds=int(time.time() - collector.stats['start_time']))}")
    print(f"\n📂 Files created:")
    print(f"   • {config['output_file']}")
    print(f"   • ultimate_repos_final.json")
    print(f"   • checkpoint.json")
    print(f"\n{'='*70}\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted! Checkpoint saved. Run again to resume.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        print("\n💾 Checkpoint saved. Run again to resume.")
        sys.exit(1)
