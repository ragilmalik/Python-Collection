# Usage Guide

## How to Update the Collection

This repository uses Python scripts to fetch and organize Python repositories from GitHub.

### Prerequisites

```bash
pip install -r requirements.txt
```

### Step 1: Fetch Repository Data

Run the data collection script:

```bash
python3 fetch_repos.py
```

This will:
- Fetch the top 1000 Python repositories from GitHub
- Categorize them by topic
- Save data to `repos_data.json` and `repos_categorized.json`

**Optional:** Set a GitHub token to increase API rate limits:

```bash
export GITHUB_TOKEN="your_github_token_here"
python3 fetch_repos.py
```

### Step 2: Generate README

After fetching the data, generate the README:

```bash
python3 generate_readme.py
```

This will create a beautifully formatted `README.md` with:
- Statistics about the collection
- Table of contents
- Categorized repositories with top 10 visible
- Collapsible sections for additional repositories
- Proper markdown formatting for GitHub

### Customization

#### Modify Categories

Edit the `CATEGORIES` dictionary in `fetch_repos.py` to add or modify categories:

```python
CATEGORIES = {
    'Your Category': ['keyword1', 'keyword2', ...],
    ...
}
```

#### Change Display Count

Modify the `show_top` parameter in `generate_readme.py` to change how many repos are shown before the collapsible section:

```python
generate_category_section(category, repos, show_top=10)  # Change 10 to your preference
```

#### Fetch More Repositories

The GitHub API limits results to 1000 per query. To get more repositories, you'll need to modify the script to make multiple queries with different star ranges.

### Automation

You can set up a GitHub Action to automatically update the collection weekly or monthly. Example workflow:

```yaml
name: Update Collection

on:
  schedule:
    - cron: '0 0 * * 0'  # Weekly on Sunday
  workflow_dispatch:

jobs:
  update:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.x'
      - run: pip install -r requirements.txt
      - run: python3 fetch_repos.py
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      - run: python3 generate_readme.py
      - run: |
          git config user.name github-actions
          git config user.email github-actions@github.com
          git add README.md repos_data.json repos_categorized.json
          git commit -m "Update collection"
          git push
```

## File Structure

```
.
├── README.md                    # Generated collection (do not edit manually)
├── USAGE.md                     # This file
├── fetch_repos.py              # Script to fetch GitHub data
├── generate_readme.py          # Script to generate README
├── requirements.txt            # Python dependencies
├── repos_data.json            # Raw repository data
└── repos_categorized.json     # Categorized repository data
```

## Notes

- The collection is sorted by star count (highest to lowest)
- Each repository may appear in multiple categories if relevant
- The last update date is shown for each repository
- GitHub API has rate limits (60 requests/hour without auth, 5000 with token)
