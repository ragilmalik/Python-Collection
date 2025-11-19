#!/usr/bin/env python3
"""
Fetch Additional GitHub Python Repositories
Adds more repositories while avoiding duplicates
"""

import requests
import json
import time
from datetime import datetime
from typing import List, Dict, Set
import os

# GitHub API configuration
GITHUB_API_URL = "https://api.github.com/search/repositories"
GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN', '')

def load_existing_repos(filename: str = 'repos_data.json') -> tuple[List[Dict], Set[int]]:
    """Load existing repos and return list + set of IDs"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            repos = json.load(f)
        existing_ids = {repo.get('id', hash(repo['html_url'])) for repo in repos}
        print(f"✅ Loaded {len(repos)} existing repositories")
        print(f"   Star range: {repos[0]['stars']:,} to {repos[-1]['stars']:,}")
        return repos, existing_ids
    except FileNotFoundError:
        print("⚠️  No existing repos file found, starting fresh")
        return [], set()

def fetch_repos_paginated(min_stars: int, max_stars: int = None,
                          existing_ids: Set[int] = None,
                          target_count: int = 1000) -> List[Dict]:
    """Fetch repos with pagination, avoiding duplicates"""
    headers = {
        'Accept': 'application/vnd.github.v3+json',
    }
    if GITHUB_TOKEN:
        headers['Authorization'] = f'token {GITHUB_TOKEN}'

    if existing_ids is None:
        existing_ids = set()

    all_repos = []
    page = 1
    per_page = 100

    # Build query
    if max_stars:
        query = f'language:python stars:{min_stars}..{max_stars}'
        range_str = f"{min_stars}-{max_stars}"
    else:
        query = f'language:python stars:>={min_stars}'
        range_str = f"{min_stars}+"

    print(f"\n🔍 Searching: {range_str} stars")

    while len(all_repos) < target_count:
        params = {
            'q': query,
            'sort': 'stars',
            'order': 'desc',
            'per_page': per_page,
            'page': page
        }

        try:
            response = requests.get(GITHUB_API_URL, headers=headers, params=params)

            # Handle rate limiting
            if response.status_code == 403:
                reset_time = int(response.headers.get('X-RateLimit-Reset', time.time() + 60))
                wait_time = max(reset_time - int(time.time()), 60)
                print(f"⏳ Rate limit hit. Waiting {wait_time} seconds...")
                time.sleep(wait_time + 5)
                continue

            if response.status_code != 200:
                print(f"❌ Error {response.status_code}: {response.text[:200]}")
                break

            data = response.json()
            items = data.get('items', [])

            if not items:
                print(f"   No more results at page {page}")
                break

            # Process items and filter duplicates
            new_count = 0
            for repo in items:
                repo_id = repo['id']
                if repo_id not in existing_ids:
                    repo_data = {
                        'id': repo_id,
                        'name': repo['name'],
                        'full_name': repo['full_name'],
                        'description': repo['description'] or 'No description provided',
                        'html_url': repo['html_url'],
                        'stars': repo['stargazers_count'],
                        'forks': repo['forks_count'],
                        'last_updated': repo['updated_at'],
                        'created_at': repo['created_at'],
                        'language': repo['language'],
                        'topics': repo.get('topics', []),
                        'homepage': repo.get('homepage', ''),
                        'license': repo.get('license', {}).get('name', 'N/A') if repo.get('license') else 'N/A',
                    }
                    all_repos.append(repo_data)
                    existing_ids.add(repo_id)
                    new_count += 1

            total_count = min(data.get('total_count', 0), 1000)
            print(f"   Page {page}: +{new_count} new repos (Total new: {len(all_repos)}/{target_count})")

            # Check if we have enough or reached the end
            if len(all_repos) >= target_count or len(items) < per_page:
                break

            page += 1
            time.sleep(1.2)  # Be nice to the API

        except requests.exceptions.RequestException as e:
            print(f"❌ Request error on page {page}: {e}")
            time.sleep(5)
            continue
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            break

    return all_repos

def fetch_additional_repos(existing_repos: List[Dict], existing_ids: Set[int],
                          target_new: int = 1000) -> List[Dict]:
    """Fetch additional repositories using multiple strategies"""

    print(f"\n{'='*70}")
    print(f"🚀 Fetching {target_new} Additional Repositories")
    print(f"{'='*70}")

    all_new_repos = []

    # Determine the star range to search
    if existing_repos:
        min_existing_stars = existing_repos[-1]['stars']
        max_existing_stars = existing_repos[0]['stars']
        print(f"📊 Existing repos: {len(existing_repos)} ({max_existing_stars:,} to {min_existing_stars:,} stars)")

        # Strategy: Search below the minimum stars of existing repos
        search_ranges = [
            (min_existing_stars - 1, 1, min_existing_stars),  # Just below existing
            (5000, 1, min_existing_stars - 1),  # High star repos we might have missed
            (2000, 1, 4999),
            (1000, 1, 1999),
            (500, 1, 999),
            (100, 1, 499),
            (50, 1, 99),
            (10, 1, 49),
            (1, 1, 9),
        ]
    else:
        # No existing repos, start from top
        search_ranges = [
            (10000, None, None),
            (5000, 1, 9999),
            (2000, 1, 4999),
            (1000, 1, 1999),
        ]

    for idx, range_params in enumerate(search_ranges):
        if len(all_new_repos) >= target_new:
            break

        min_stars = range_params[0]
        max_stars = range_params[2] if len(range_params) > 2 else None

        remaining = target_new - len(all_new_repos)
        print(f"\n📥 Strategy {idx+1}: Targeting {remaining} more repos...")

        new_repos = fetch_repos_paginated(
            min_stars=min_stars,
            max_stars=max_stars,
            existing_ids=existing_ids,
            target_count=remaining
        )

        all_new_repos.extend(new_repos)
        print(f"   ✅ Total new repos collected: {len(all_new_repos)}/{target_new}")

        if len(all_new_repos) >= target_new:
            break

        time.sleep(2)  # Cool down between strategies

    return all_new_repos

def main():
    print("\n" + "="*70)
    print("🐍 GitHub Python Repository Expansion")
    print("="*70)

    # Load existing repositories
    existing_repos, existing_ids = load_existing_repos('repos_data.json')

    # Fetch additional repos
    new_repos = fetch_additional_repos(existing_repos, existing_ids, target_new=1000)

    print(f"\n{'='*70}")
    print(f"✅ Collection Summary")
    print(f"{'='*70}")
    print(f"Existing repositories: {len(existing_repos)}")
    print(f"New repositories: {len(new_repos)}")
    print(f"Total repositories: {len(existing_repos) + len(new_repos)}")

    if new_repos:
        print(f"New repos star range: {new_repos[0]['stars']:,} to {new_repos[-1]['stars']:,}")

    # Merge and sort all repos
    all_repos = existing_repos + new_repos
    all_repos.sort(key=lambda x: x['stars'], reverse=True)

    # Save merged data
    print(f"\n💾 Saving merged data...")
    with open('repos_data.json', 'w', encoding='utf-8') as f:
        json.dump(all_repos, f, indent=2, ensure_ascii=False)

    print(f"✅ Saved {len(all_repos)} repositories to repos_data.json")
    print(f"   Star range: {all_repos[0]['stars']:,} to {all_repos[-1]['stars']:,}")

    print(f"\n{'='*70}")
    print("✅ Done!")
    print(f"{'='*70}\n")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
