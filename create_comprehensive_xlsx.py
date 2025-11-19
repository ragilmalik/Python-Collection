#!/usr/bin/env python3
"""
Create Comprehensive XLSX File with All Repository Data
- One sheet with all projects sorted by stars
- Separate sheets for each category
"""

import json
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from typing import List, Dict

def format_header(ws, headers: List[str]):
    """Format the header row with styling"""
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

def add_repos_to_sheet(ws, repos: List[Dict], sheet_name: str):
    """Add repository data to a worksheet"""
    print(f"  📝 Creating sheet: {sheet_name} ({len(repos)} repos)")

    # Define headers
    headers = [
        'Rank', 'Repository Name', 'Full Name', 'Description',
        'Stars', 'Forks', 'Language', 'Topics',
        'Homepage', 'License', 'Created Date', 'Last Updated', 'URL'
    ]

    format_header(ws, headers)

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
        topics = ', '.join(repo.get('topics', []))
        description = repo.get('description', 'No description')

        # Parse dates
        try:
            created = datetime.strptime(repo['created_at'], '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d')
        except:
            created = repo.get('created_at', 'N/A')

        try:
            updated = datetime.strptime(repo['last_updated'], '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d')
        except:
            updated = repo.get('last_updated', 'N/A')

        license_name = repo.get('license', 'N/A')

        row_data = [
            idx,
            repo['name'],
            repo['full_name'],
            description,
            repo['stars'],
            repo.get('forks', 0),
            repo.get('language', 'Python'),
            topics,
            repo.get('homepage', ''),
            license_name,
            created,
            updated,
            repo['html_url']
        ]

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

        if idx % 500 == 0:
            print(f"    ✍️  Written {idx}/{len(repos)} rows...")

    # Adjust column widths
    column_widths = {
        'A': 8,   # Rank
        'B': 30,  # Repository Name
        'C': 40,  # Full Name
        'D': 80,  # Description (wider for full descriptions)
        'E': 12,  # Stars
        'F': 12,  # Forks
        'G': 15,  # Language
        'H': 50,  # Topics (wider for more topics)
        'I': 30,  # Homepage
        'J': 25,  # License
        'K': 15,  # Created Date
        'L': 15,  # Last Updated
        'M': 50,  # URL
    }

    for col, width in column_widths.items():
        ws.column_dimensions[col].width = width

    ws.freeze_panes = 'A2'  # Freeze header row

def create_summary_sheet(wb, all_repos: List[Dict], categorized: Dict[str, List[Dict]]):
    """Create summary statistics sheet"""
    print(f"  📊 Creating Summary sheet...")

    ws = wb.create_sheet("Summary", 0)

    # Summary statistics
    total_repos = len(all_repos)
    total_stars = sum(r['stars'] for r in all_repos)
    total_forks = sum(r.get('forks', 0) for r in all_repos)
    languages = {}
    licenses = {}

    for repo in all_repos:
        lang = repo.get('language', 'Unknown')
        languages[lang] = languages.get(lang, 0) + 1

        lic = repo.get('license', 'No License')
        licenses[lic] = licenses.get(lic, 0) + 1

    # Write summary
    ws['A1'] = '🐍 Python Repository Collection - Full Data Dump'
    ws['A1'].font = Font(bold=True, size=18, color='366092')
    ws.merge_cells('A1:B1')

    row = 3
    ws[f'A{row}'] = 'Collection Statistics'
    ws[f'A{row}'].font = Font(bold=True, size=14, color='366092')
    row += 2

    summary_data = [
        ('Total Repositories:', f'{total_repos:,}'),
        ('Total Stars:', f'{total_stars:,}'),
        ('Total Forks:', f'{total_forks:,}'),
        ('Average Stars per Repo:', f'{total_stars/total_repos:,.0f}' if total_repos > 0 else 'N/A'),
        ('Average Forks per Repo:', f'{total_forks/total_repos:,.0f}' if total_repos > 0 else 'N/A'),
        ('Highest Stars:', f"{all_repos[0]['name']} ({all_repos[0]['stars']:,})"),
        ('Lowest Stars:', f"{all_repos[-1]['name']} ({all_repos[-1]['stars']:,})"),
        ('Generated Date:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
    ]

    for label, value in summary_data:
        ws[f'A{row}'] = label
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'] = value
        row += 1

    # Categories breakdown
    row += 2
    ws[f'A{row}'] = 'Categories Breakdown'
    ws[f'A{row}'].font = Font(bold=True, size=14, color='366092')
    row += 2

    ws[f'A{row}'] = 'Category'
    ws[f'B{row}'] = 'Count'
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'].font = Font(bold=True)
    row += 1

    for category, repos in sorted(categorized.items(), key=lambda x: len(x[1]), reverse=True):
        ws[f'A{row}'] = category
        ws[f'B{row}'] = len(repos)
        row += 1

    # Top languages
    row += 2
    ws[f'A{row}'] = 'Top 15 Languages'
    ws[f'A{row}'].font = Font(bold=True, size=14, color='366092')
    row += 2

    ws[f'A{row}'] = 'Language'
    ws[f'B{row}'] = 'Count'
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'].font = Font(bold=True)
    row += 1

    for lang, count in sorted(languages.items(), key=lambda x: x[1], reverse=True)[:15]:
        ws[f'A{row}'] = lang
        ws[f'B{row}'] = count
        row += 1

    # Top licenses
    row += 2
    ws[f'A{row}'] = 'Top 15 Licenses'
    ws[f'A{row}'].font = Font(bold=True, size=14, color='366092')
    row += 2

    ws[f'A{row}'] = 'License'
    ws[f'B{row}'] = 'Count'
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'].font = Font(bold=True)
    row += 1

    for lic, count in sorted(licenses.items(), key=lambda x: x[1], reverse=True)[:15]:
        ws[f'A{row}'] = lic
        ws[f'B{row}'] = count
        row += 1

    ws.column_dimensions['A'].width = 40
    ws.column_dimensions['B'].width = 25

def main():
    print(f"\n{'='*70}")
    print(f"📊 Creating Comprehensive XLSX File")
    print(f"{'='*70}\n")

    # Load data
    print("📥 Loading data...")
    with open('repos_data.json', 'r', encoding='utf-8') as f:
        all_repos = json.load(f)

    with open('repos_categorized.json', 'r', encoding='utf-8') as f:
        categorized = json.load(f)

    print(f"✅ Loaded {len(all_repos)} repositories")
    print(f"✅ Loaded {len(categorized)} categories\n")

    # Create workbook
    wb = openpyxl.Workbook()
    wb.remove(wb.active)  # Remove default sheet

    # Create summary sheet
    create_summary_sheet(wb, all_repos, categorized)

    # Create main sheet with ALL repositories sorted by stars
    print(f"  📝 Creating 'All Projects (Sorted by Stars)' sheet...")
    all_repos_ws = wb.create_sheet("All Projects (Sorted by Stars)")
    add_repos_to_sheet(all_repos_ws, all_repos, "All Projects")

    # Create sheets for each category
    print(f"\n  📚 Creating category sheets...")
    for category, repos in sorted(categorized.items(), key=lambda x: len(x[1]), reverse=True):
        # Sort repos by stars within each category
        repos_sorted = sorted(repos, key=lambda x: x['stars'], reverse=True)

        # Sheet name limitations (max 31 chars)
        sheet_name = category[:31] if len(category) > 31 else category

        category_ws = wb.create_sheet(sheet_name)
        add_repos_to_sheet(category_ws, repos_sorted, category)

    # Save workbook
    output_file = 'Python_Collection_Full_Data.xlsx'
    print(f"\n  💾 Saving workbook to {output_file}...")
    wb.save(output_file)

    import os
    file_size = os.path.getsize(output_file) / 1024 / 1024

    print(f"\n{'='*70}")
    print(f"✅ XLSX File Created Successfully!")
    print(f"{'='*70}")
    print(f"📂 File: {output_file}")
    print(f"💾 Size: {file_size:.2f} MB")
    print(f"\n📊 Sheets created:")
    print(f"  1. Summary - Collection statistics")
    print(f"  2. All Projects (Sorted by Stars) - {len(all_repos)} repositories")
    for idx, (category, repos) in enumerate(sorted(categorized.items(), key=lambda x: len(x[1]), reverse=True), 3):
        print(f"  {idx}. {category} - {len(repos)} repositories")
    print(f"\n{'='*70}\n")

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
