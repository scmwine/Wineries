#!/usr/bin/env python3
"""
Process CA ABC license reports and update wiki
"""

import csv
import re
from pathlib import Path
from collections import defaultdict

def normalize_name(name):
    """Normalize winery name for comparison"""
    # Remove common suffixes and clean up
    name = name.upper()
    name = re.sub(r'\s+(INC|LLC|CORP|CORPORATION|L-PSHIP|LP|WINERY|VINEYARDS?|WINES?|CELLARS?|THE)\s*$', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def name_to_filename(name):
    """Convert business name to wiki filename format"""
    # Clean up the name
    name = name.upper()
    name = re.sub(r'\s+(INC|LLC|CORP|CORPORATION|L-PSHIP|LP)\s*$', '', name)
    name = re.sub(r'[^\w\s\-&\']', '', name)
    name = name.strip().replace(' ', '-')
    return name

def parse_csv_files():
    """Parse both CSV files and return list of active wineries"""
    wineries = {}

    csv_files = [
        'CA-ABC-LicenseReport.csv',
        'CA-ABC-LicenseReport(1).csv'
    ]

    for csv_file in csv_files:
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['Status'] == 'ACTIVE':
                        business_name = row['Business Name'].strip()
                        if business_name:  # Some rows may have empty business names
                            # Store full information
                            wineries[business_name] = {
                                'name': business_name,
                                'owner': row['Primary Owner'],
                                'address': row['Premises Addr.'].split('Census')[0].strip(),
                                'license': row['License Number'],
                                'orig_date': row['Orig. Iss. Date']
                            }
        except FileNotFoundError:
            print(f"Warning: {csv_file} not found")

    return wineries

def get_existing_pages():
    """Get list of existing wiki page filenames"""
    wiki_dir = Path('wiki_markdown')
    if not wiki_dir.exists():
        return set()

    pages = set()
    for md_file in wiki_dir.glob('*.md'):
        # Remove .md extension
        pages.add(md_file.stem)

    return pages

def find_matching_page(business_name, existing_pages):
    """Try to find an existing page that matches the business name"""
    # Try exact match first
    filename = name_to_filename(business_name)
    if filename in existing_pages:
        return filename

    # Try without common suffixes
    normalized = normalize_name(business_name)

    # Look for partial matches
    for page in existing_pages:
        page_normalized = normalize_name(page.replace('-', ' '))
        if page_normalized == normalized:
            return page
        # Check if normalized name is contained in page name or vice versa
        if normalized in page_normalized or page_normalized in normalized:
            return page

    return None

def main():
    print("Parsing license CSV files...")
    active_wineries = parse_csv_files()
    print(f"Found {len(active_wineries)} active licensed wineries")

    print("\nGetting existing wiki pages...")
    existing_pages = get_existing_pages()
    print(f"Found {len(existing_pages)} existing pages")

    # Match wineries to pages
    matched = []
    unmatched = []

    for business_name, info in sorted(active_wineries.items()):
        match = find_matching_page(business_name, existing_pages)
        if match:
            matched.append((business_name, match, info))
        else:
            unmatched.append((business_name, info))

    print(f"\nMatched: {len(matched)} wineries")
    print(f"Unmatched: {len(unmatched)} wineries need new pages")

    # Show unmatched wineries
    print("\nWineries needing new pages:")
    for business_name, info in unmatched[:20]:  # Show first 20
        print(f"  - {business_name}")
        print(f"    Address: {info['address']}")
        print(f"    License: {info['license']}")

    if len(unmatched) > 20:
        print(f"  ... and {len(unmatched) - 20} more")

    # Save results to files for review
    with open('matched_wineries.txt', 'w') as f:
        f.write("MATCHED WINERIES\n")
        f.write("=" * 80 + "\n\n")
        for business_name, page_name, info in matched:
            f.write(f"{business_name}\n")
            f.write(f"  Wiki page: {page_name}.md\n")
            f.write(f"  Address: {info['address']}\n")
            f.write(f"  License: {info['license']}\n\n")

    with open('unmatched_wineries.txt', 'w') as f:
        f.write("UNMATCHED WINERIES - NEED NEW PAGES\n")
        f.write("=" * 80 + "\n\n")
        for business_name, info in unmatched:
            f.write(f"{business_name}\n")
            f.write(f"  Owner: {info['owner']}\n")
            f.write(f"  Address: {info['address']}\n")
            f.write(f"  License: {info['license']}\n")
            f.write(f"  Original Issue: {info['orig_date']}\n\n")

    print("\nResults saved to:")
    print("  - matched_wineries.txt")
    print("  - unmatched_wineries.txt")

    return matched, unmatched

if __name__ == '__main__':
    main()
