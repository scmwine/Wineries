#!/usr/bin/env python3
"""
Update Wineries.md to add green checkmarks for active licensed wineries
"""

import csv
import re
from pathlib import Path

def normalize_name(name):
    """Normalize winery name"""
    name = name.upper()
    name = re.sub(r'\s+(INC|LLC|CORP|CORPORATION|L-PSHIP|LP|WINERY|VINEYARDS?|WINES?|CELLARS?|THE)\s*$', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def parse_csv_files():
    """Parse all CSV files"""
    active_names = set()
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
                            active_names.add(normalize_name(business_name))
        except FileNotFoundError:
            pass

    return active_names

def is_active_match(winery_link, active_names):
    """Check if a winery link matches any active license"""
    # Extract the page name from markdown link [NAME](page-name)
    # Get the display name part
    match = re.search(r'\[([^\]]+)\]', winery_link)
    if not match:
        return False

    display_name = match.group(1)
    normalized = normalize_name(display_name)

    # Check for exact match
    if normalized in active_names:
        return True

    # Check for partial matches
    for active in active_names:
        if normalized in active or active in normalized:
            # Additional check: names should be similar length to avoid false positives
            if abs(len(normalized) - len(active)) < 10:
                return True

    return False

def update_wineries_page():
    """Update Wineries.md with green checkmarks"""
    wineries_file = Path('wiki_markdown/Wineries.md')

    if not wineries_file.exists():
        print("Error: Wineries.md not found")
        return

    with open(wineries_file, 'r', encoding='utf-8') as f:
        content = f.read()

    active_names = parse_csv_files()
    print(f"Found {len(active_names)} active licensed wineries")

    lines = content.split('\n')
    new_lines = []
    updated = 0

    for line in lines:
        # Check if line is a winery entry (starts with "- [")
        if line.strip().startswith('- ['):
            # Check if already has a checkmark
            if '✓' not in line and '✅' not in line:
                if is_active_match(line, active_names):
                    # Add green checkmark at the end
                    line = line.rstrip() + ' ✅'
                    updated += 1

        new_lines.append(line)

    # Write updated content
    with open(wineries_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(new_lines))

    print(f"Added checkmarks to {updated} wineries")

if __name__ == '__main__':
    update_wineries_page()
