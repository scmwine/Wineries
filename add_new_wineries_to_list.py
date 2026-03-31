#!/usr/bin/env python3
"""
Add newly created wineries to Wineries.md
"""

import csv
import re
from pathlib import Path
from collections import defaultdict

def normalize_name(name):
    """Normalize winery name"""
    name = name.upper()
    name = re.sub(r'\s+(INC|LLC|CORP|CORPORATION|L-PSHIP|LP)\s*$', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def name_to_filename(name):
    """Convert business name to wiki filename"""
    name = name.upper()
    name = re.sub(r'\s+(INC|LLC|CORP|CORPORATION|L-PSHIP|LP)\s*$', '', name)
    name = re.sub(r'[^\w\s\-&\']', '', name)
    return name.strip().replace(' ', '-')

def parse_csv_files():
    """Parse all CSV files and get all active wineries"""
    wineries = {}
    csv_files = [
        'CA-ABC-LicenseReport.csv',
        'CA-ABC-LicenseReport(1).csv',
        'CA-ABC-LicenseReport(2).csv',
        'CA-ABC-LicenseReport(3).csv',
        'CA-ABC-LicenseReport(4).csv'
    ]

    for csv_file in csv_files:
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['Status'] == 'ACTIVE':
                        business_name = row['Business Name'].strip()
                        if business_name:
                            filename = name_to_filename(business_name)
                            wineries[filename] = business_name
        except FileNotFoundError:
            pass

    return wineries

def extract_existing_wineries(content):
    """Extract winery links from current Wineries.md"""
    existing = set()
    # Find all [NAME](page-name) links
    for match in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', content):
        page_name = match.group(2)
        existing.add(page_name)
    return existing

def main():
    print("Reading current Wineries.md...")
    wineries_file = Path('wiki_markdown/Wineries.md')

    if not wineries_file.exists():
        print("Error: Wineries.md not found")
        return

    with open(wineries_file, 'r', encoding='utf-8') as f:
        content = f.read()

    existing_in_list = extract_existing_wineries(content)
    print(f"Found {len(existing_in_list)} wineries in current list")

    # Get all winery pages
    wiki_dir = Path('wiki_markdown')
    all_pages = {f.stem for f in wiki_dir.glob('*.md') if not f.stem.startswith('space.')}

    # Get active wineries from CSV
    active_wineries = parse_csv_files()

    # Find pages that exist but aren't in the list
    missing_from_list = []
    for page in sorted(all_pages):
        if page not in existing_in_list:
            # Skip non-winery pages
            if page in ['Wineries', 'Vineyards', 'People', 'historical-wineries', 'Home',
                       'Maps', 'Vintages', 'Mission', 'Templates', 'Other-sources',
                       'Retailers', 'Podcasts', 'Custom-Crush', 'Almond-Champagne',
                       'California-Champagne', 'Pinot-Noir', 'Petite-Sirah',
                       'home', 'Wineries-using-local-fruit']:
                continue

            # Skip vineyard pages (heuristic: contains "Vineyard" or "Ranch" and not "Winery/Wines/Cellars")
            if ('-Vineyard' in page or '-Ranch' in page) and not any(x in page for x in ['WINERY', 'WINE', 'CELLAR']):
                continue

            # Check if it's an active winery
            is_active = page in active_wineries
            missing_from_list.append((page, is_active))

    print(f"\nFound {len(missing_from_list)} wineries to add to the list")

    # Group by first letter
    by_letter = defaultdict(list)
    for page, is_active in missing_from_list:
        first_char = page[0].upper()
        if first_char.isdigit():
            first_char = '0-9'
        by_letter[first_char].append((page, is_active))

    # Sort each group
    for letter in by_letter:
        by_letter[letter].sort()

    # Now update Wineries.md
    lines = content.split('\n')
    new_lines = []
    current_section = None

    for line in lines:
        # Check if this is a section header
        section_match = re.match(r'^### ([0-9A-Z\-]+)$', line)
        if section_match:
            current_section = section_match.group(1)

        new_lines.append(line)

        # After a section header, check if we have wineries to add
        if current_section and current_section in by_letter:
            # Find the end of this section (next ### or end of content)
            # We'll add them right after the header for now
            # Better: we should insert them in alphabetical order
            # For simplicity, let's append them at the end of each section

            pass  # We'll handle this differently

    # Simpler approach: rebuild the winery sections with all wineries
    # Read through and collect all existing wineries by section
    existing_by_section = defaultdict(list)
    for line in lines:
        if line.strip().startswith('- ['):
            # Extract section from context (we need to track current section)
            pass

    # Actually, let's just append new wineries to the appropriate sections
    # Find each section and add missing wineries

    print("\nNew wineries to add:")
    for letter in sorted(by_letter.keys()):
        print(f"\n{letter}:")
        for page, is_active in by_letter[letter][:5]:
            display_name = page.replace('-', ' ')
            check = ' ✅' if is_active else ''
            print(f"  - [{display_name}]({page}){check}")
        if len(by_letter[letter]) > 5:
            print(f"  ... and {len(by_letter[letter]) - 5} more")

    # For now, save the list to a file for manual addition
    with open('new_wineries_to_add.txt', 'w') as f:
        f.write("NEW WINERIES TO ADD TO WINERIES.MD\n")
        f.write("=" * 80 + "\n\n")
        for letter in sorted(by_letter.keys()):
            f.write(f"### {letter}\n\n")
            for page, is_active in by_letter[letter]:
                display_name = page.replace('-', ' ')
                check = ' ✅' if is_active else ''
                f.write(f"- [{display_name}]({page}){check}\n")
            f.write("\n")

    print(f"\nList saved to new_wineries_to_add.txt")
    print("You can copy these entries into Wineries.md")

if __name__ == '__main__':
    main()
