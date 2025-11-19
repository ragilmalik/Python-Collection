# ⚡ Quick Start Guide

## 🎯 One-Click Collection (Easiest!)

### Linux/Mac:
```bash
./run.sh
```

### Windows:
```cmd
run.bat
```

---

## 🔧 Setup (First Time Only)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get GitHub Token (Optional but HIGHLY Recommended)
1. Go to: https://github.com/settings/tokens
2. Generate new token (no permissions needed)
3. Copy the token
4. Set it:
   ```bash
   export GITHUB_TOKEN='your_token_here'  # Linux/Mac
   set GITHUB_TOKEN=your_token_here       # Windows
   ```

**Why?**
- Without token: 60 requests/hour → ~30 repos/hour
- With token: 5,000 requests/hour → ~2,500 repos/hour

---

## 📝 Configuration Examples

Edit `config.json`:

### Top 100 Python Projects (Fast - 5 min)
```json
{
  "language": "python",
  "min_stars": 5000,
  "max_repos": 100,
  "include_readme": false,
  "output_file": "top_100_python.xlsx"
}
```

### All Python Projects with 100+ Stars (2-4 hours)
```json
{
  "language": "python",
  "min_stars": 100,
  "max_repos": null,
  "include_readme": true,
  "output_file": "python_100plus.xlsx"
}
```

### JavaScript Projects
```json
{
  "language": "javascript",
  "min_stars": 1000,
  "max_repos": 500,
  "include_readme": true,
  "output_file": "javascript_repos.xlsx"
}
```

---

## 🚀 Running

### Method 1: One-Click (Recommended)
```bash
./run.sh          # Linux/Mac
run.bat           # Windows
```

### Method 2: Direct Python
```bash
python3 github_to_excel.py
```

### Method 3: Custom Script
```python
from github_to_excel import GitHubCollector, ExcelExporter

collector = GitHubCollector()
repos = collector.collect_repos_comprehensive(
    language='python',
    min_stars=100,
    max_repos=1000,
    include_readme=True
)

exporter = ExcelExporter('my_repos.xlsx')
exporter.export(repos, include_readme=True)
```

---

## 📊 What You Get

Excel file with 3 sheets:

1. **Summary**: Statistics and overview
2. **Repositories**: All repos with full data
3. **README Details**: Complete README for each repo

---

## ⏱️ Time Estimates (with token)

| Repos | Without README | With README |
|-------|---------------|-------------|
| 100   | 2 min         | 5 min       |
| 1,000 | 15 min        | 45 min      |
| 5,000 | 1 hour        | 3-4 hours   |
| 10,000| 2 hours       | 6-8 hours   |

---

## 🎓 Examples

See `examples/` folder:
- `example_top_100.py` - Quick top 100
- `example_multiple_languages.py` - Multiple languages
- `example_comprehensive_with_readme.py` - Full collection

Run:
```bash
python3 examples/example_top_100.py
```

---

## 🔥 Pro Tips

1. **Start Small**: Test with 100 repos first
2. **Use Token**: 80x faster!
3. **Run Overnight**: For large collections
4. **No README**: Faster if you don't need it
5. **Higher min_stars**: Fewer, better repos

---

## ❓ Common Issues

### "Rate limit exceeded"
→ Add GitHub token (see Setup above)

### "Python not found"
→ Install Python 3.7+ from python.org

### "Module not found"
→ Run: `pip install -r requirements.txt`

### Script is slow
→ Add GitHub token or disable README

---

## 📚 Full Documentation

- **TUTORIAL.md** - Complete guide
- **README.md** - Project overview
- **USAGE.md** - Detailed usage

---

## 🎉 You're Ready!

1. Edit `config.json`
2. Run `./run.sh`
3. Wait for completion
4. Open the Excel file

**That's it!** 🚀

---

*For help: Read TUTORIAL.md or create an issue on GitHub*
