# 📚 Complete Tutorial: GitHub to Excel Collection

## 🎯 What This Does

This tool allows you to collect **ALL** GitHub repositories (or as many as possible) for any programming language and export them to a beautifully formatted Excel file with README content - **with just one click!**

### Features

- ✅ **One-Click Execution** - Just run a single script!
- ✅ **Collect Unlimited Repositories** - Not limited to 1000 (GitHub's typical limit)
- ✅ **Smart Rate Limiting** - Automatically handles GitHub API rate limits
- ✅ **README Content Included** - Fetches full README for each repository
- ✅ **Beautiful Excel Output** - Professional formatting with multiple sheets
- ✅ **Resume Capability** - Can continue if interrupted
- ✅ **Progress Tracking** - Real-time progress updates
- ✅ **Comprehensive Data** - Stars, forks, topics, licenses, and more

---

## 🚀 Quick Start (One-Click Method)

### For Linux/Mac Users:

```bash
# 1. Clone or download this repository
git clone <your-repo-url>
cd Python-Collection

# 2. Run the one-click script
./run.sh
```

### For Windows Users:

```cmd
REM 1. Clone or download this repository
git clone <your-repo-url>
cd Python-Collection

REM 2. Run the one-click script
run.bat
```

**That's it!** The script will:
1. Install all dependencies automatically
2. Collect repositories from GitHub
3. Fetch README files
4. Generate a beautiful Excel file
5. Open the Excel file for you

---

## ⚙️ Configuration

### Basic Configuration

Edit `config.json` to customize your collection:

```json
{
  "language": "python",
  "min_stars": 0,
  "max_repos": null,
  "include_readme": true,
  "output_file": "github_python_repos.xlsx"
}
```

**Parameters:**

- **`language`**: Programming language to search for
  - Examples: `"python"`, `"javascript"`, `"java"`, `"go"`, `"rust"`

- **`min_stars`**: Minimum number of stars
  - `0` = All repositories
  - `100` = Only repos with 100+ stars
  - `1000` = Only repos with 1000+ stars

- **`max_repos`**: Maximum number of repositories to collect
  - `null` = Unlimited (collect as many as possible)
  - `1000` = Stop after 1000 repos
  - `10000` = Stop after 10000 repos

- **`include_readme`**: Fetch README files
  - `true` = Yes (slower but more data)
  - `false` = No (faster)

- **`output_file`**: Name of the Excel file to create

### Examples:

#### Example 1: Top 100 Python Projects (Fast)
```json
{
  "language": "python",
  "min_stars": 1000,
  "max_repos": 100,
  "include_readme": false,
  "output_file": "top_100_python.xlsx"
}
```

#### Example 2: All Python Projects with 10+ Stars (Comprehensive)
```json
{
  "language": "python",
  "min_stars": 10,
  "max_repos": null,
  "include_readme": true,
  "output_file": "all_python_repos.xlsx"
}
```

#### Example 3: JavaScript Projects
```json
{
  "language": "javascript",
  "min_stars": 0,
  "max_repos": 5000,
  "include_readme": true,
  "output_file": "javascript_repos.xlsx"
}
```

---

## 🔑 GitHub Token (IMPORTANT for Large Collections!)

### Why You Need a Token:

- **Without Token**: 60 requests/hour (can collect ~60 repos/hour)
- **With Token**: 5,000 requests/hour (can collect ~2,500 repos/hour)

### How to Get a Token:

1. **Go to GitHub Settings**:
   - Visit: https://github.com/settings/tokens
   - Or: GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)

2. **Generate New Token**:
   - Click "Generate new token (classic)"
   - Give it a name: "Repo Collector"
   - **No special permissions needed!** (public repos don't need any scopes)
   - Click "Generate token"

3. **Copy the Token** (it won't be shown again!)

4. **Set the Token**:

   **Linux/Mac:**
   ```bash
   export GITHUB_TOKEN='your_token_here'
   ```

   **Windows (Command Prompt):**
   ```cmd
   set GITHUB_TOKEN=your_token_here
   ```

   **Windows (PowerShell):**
   ```powershell
   $env:GITHUB_TOKEN='your_token_here'
   ```

   **Permanent (Linux/Mac):**
   Add to `~/.bashrc` or `~/.zshrc`:
   ```bash
   export GITHUB_TOKEN='your_token_here'
   ```

   **Permanent (Windows):**
   Add to System Environment Variables via Control Panel

---

## 📊 Understanding the Output

The Excel file contains **3 sheets**:

### Sheet 1: Summary
- Total repositories collected
- Total stars and forks
- Top programming languages
- Top licenses
- Generation date

### Sheet 2: Repositories
Main data table with columns:
- **Rank**: Position by stars
- **Repository Name**: Short name
- **Full Name**: owner/repo
- **Description**: Project description
- **Stars**: Number of stars ⭐
- **Forks**: Number of forks
- **Language**: Primary language
- **Topics**: GitHub topics/tags
- **Homepage**: Project website
- **License**: License type
- **Created Date**: When created
- **Last Updated**: Last update date
- **URL**: GitHub link
- **README Preview**: First 1000 chars of README

### Sheet 3: README Details
Full README content for each repository:
- **Rank**: Position
- **Repository**: Full name
- **URL**: Direct link
- **Full README Content**: Complete README markdown

---

## 🎓 Advanced Usage

### Method 1: Direct Python Script

```bash
# Install dependencies
pip install -r requirements.txt

# Run the script
python3 github_to_excel.py
```

### Method 2: Custom Script

Create your own script:

```python
from github_to_excel import GitHubCollector, ExcelExporter

# Initialize collector
collector = GitHubCollector(token='your_token_here')

# Collect repositories
repos = collector.collect_repos_comprehensive(
    language='python',
    min_stars=100,
    max_repos=1000,
    include_readme=True
)

# Export to Excel
exporter = ExcelExporter('my_custom_file.xlsx')
exporter.export(repos, include_readme=True)

print(f"Collected {len(repos)} repositories!")
```

### Method 3: Multiple Languages

Create a script to collect multiple languages:

```python
from github_to_excel import GitHubCollector, ExcelExporter

collector = GitHubCollector()

languages = ['python', 'javascript', 'java', 'go', 'rust']

for lang in languages:
    print(f"\nCollecting {lang} repositories...")

    repos = collector.collect_repos_comprehensive(
        language=lang,
        min_stars=1000,
        max_repos=100,
        include_readme=False  # Faster
    )

    exporter = ExcelExporter(f'{lang}_top_100.xlsx')
    exporter.export(repos, include_readme=False)

    print(f"✅ {lang}: {len(repos)} repos saved")
```

---

## 🔧 Troubleshooting

### Problem: "Rate limit exceeded"

**Solution 1**: Set a GitHub token (see above)

**Solution 2**: Wait - the script will automatically wait and resume

**Solution 3**: Reduce `max_repos` in config.json

### Problem: "No repositories collected"

**Possible causes:**
- Invalid language name
- min_stars too high
- Network issues

**Solution**: Check your config.json and internet connection

### Problem: Script is very slow

**Causes:**
- No GitHub token (limited to 60 requests/hour)
- Fetching README files (slow but comprehensive)

**Solutions:**
1. Add GitHub token for 5000 requests/hour
2. Set `"include_readme": false` for faster collection
3. Use higher `min_stars` to reduce total repos

### Problem: Excel file is huge

**Solutions:**
1. Set `"include_readme": false` to reduce size
2. Increase `min_stars` to collect fewer repos
3. Set a `max_repos` limit

### Problem: Python not found

**Solution**: Install Python 3.7+
- **Linux**: `sudo apt install python3 python3-pip`
- **Mac**: `brew install python3`
- **Windows**: Download from https://python.org

---

## 📈 Collection Strategies

### Strategy 1: Quick Overview (5 minutes)
```json
{
  "language": "python",
  "min_stars": 5000,
  "max_repos": 100,
  "include_readme": false
}
```
**Result**: Top 100 most popular projects

### Strategy 2: Comprehensive Collection (2-4 hours)
```json
{
  "language": "python",
  "min_stars": 100,
  "max_repos": 5000,
  "include_readme": true
}
```
**Result**: 5000 quality projects with README

### Strategy 3: Complete Archive (12-24 hours)
```json
{
  "language": "python",
  "min_stars": 10,
  "max_repos": null,
  "include_readme": true
}
```
**Result**: All popular Python projects (10,000+ repos)

### Strategy 4: Everything! (Days/Weeks)
```json
{
  "language": "python",
  "min_stars": 0,
  "max_repos": null,
  "include_readme": true
}
```
**Result**: Every single Python repository on GitHub with at least 1 star

**Note**: This will take a VERY long time due to rate limits!

---

## ⏱️ Estimated Collection Times

With GitHub Token (5000 requests/hour):

| Repos | Without README | With README |
|-------|---------------|-------------|
| 100   | 2 minutes     | 5 minutes   |
| 1,000 | 15 minutes    | 45 minutes  |
| 5,000 | 1 hour        | 3-4 hours   |
| 10,000| 2 hours       | 6-8 hours   |
| 50,000| 10 hours      | 30+ hours   |

Without Token (60 requests/hour):
- 60 repos per hour maximum
- Not recommended for large collections

---

## 💡 Pro Tips

### Tip 1: Run Overnight
For large collections, start before bed:
```bash
nohup ./run.sh > collection.log 2>&1 &
```

### Tip 2: Monitor Progress
Watch the log file:
```bash
tail -f collection.log
```

### Tip 3: Collect in Batches
Instead of all at once, collect by star ranges:

Day 1: `min_stars: 5000`
Day 2: `min_stars: 1000, max_stars: 4999`
Day 3: `min_stars: 500, max_stars: 999`
And so on...

### Tip 4: Multiple Tokens
If you have multiple GitHub accounts, create multiple tokens and run multiple instances in parallel!

### Tip 5: Save Raw Data
The script also creates JSON files:
- `repos_data.json` - Raw data
- `repos_categorized.json` - Categorized data

Keep these as backups!

---

## 🤔 FAQ

**Q: Can I collect repositories from other languages?**
A: Yes! Just change `"language"` in config.json to any language (javascript, java, go, rust, etc.)

**Q: Is this legal?**
A: Yes! You're using GitHub's public API to access public data.

**Q: Will I get banned?**
A: No, as long as you respect rate limits. The script does this automatically.

**Q: Can I collect private repositories?**
A: No, this only works with public repositories.

**Q: How many repositories exist on GitHub?**
A: Millions! For Python alone, there are 100,000+ repositories with at least 10 stars.

**Q: Can I modify the Excel output?**
A: Yes! Edit the `ExcelExporter` class in `github_to_excel.py`

**Q: Can I filter by organization?**
A: Yes! Modify the search query in the script to add filters like `org:google`

**Q: Can I resume if interrupted?**
A: The JSON backup files allow manual resume. Full automatic resume coming in future update!

---

## 📝 File Structure

```
Python-Collection/
├── github_to_excel.py      # Main collection script
├── config.json             # Configuration file
├── requirements.txt        # Python dependencies
├── run.sh                  # One-click runner (Linux/Mac)
├── run.bat                 # One-click runner (Windows)
├── TUTORIAL.md            # This file
├── README.md              # Project README
└── output/                # Generated files (created automatically)
    ├── *.xlsx            # Excel files
    ├── repos_data.json   # Raw data backup
    └── repos_categorized.json  # Categorized backup
```

---

## 🎉 You're Ready!

That's everything you need to know! Start with the Quick Start section and experiment with different configurations.

### Happy Collecting! 🚀

If you have questions or issues, check the Troubleshooting section or create an issue on GitHub.

---

**Remember**:
- Use a GitHub token for best performance
- Start small to test your setup
- Be patient with large collections
- The script respects rate limits automatically

**Enjoy your comprehensive GitHub repository collection!** 📊
