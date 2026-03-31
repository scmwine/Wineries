#!/usr/bin/env python3
"""
Rebuild Wineries.md with all wineries and checkmarks for active licenses
"""

import csv
import re
from pathlib import Path
from collections import defaultdict

def normalize_name(name):
    """Normalize winery name for comparison"""
    name = name.upper()
    name = re.sub(r'\s+(INC|LLC|CORP|CORPORATION|L-PSHIP|LP|WINERY|VINEYARDS?|WINES?|CELLARS?|THE)\s*$', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def parse_csv_files():
    """Parse all CSV files and get active wineries"""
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

def is_active(page_name, active_names):
    """Check if winery has active license"""
    normalized = normalize_name(page_name.replace('-', ' '))

    if normalized in active_names:
        return True

    for active in active_names:
        if normalized in active or active in normalized:
            if abs(len(normalized) - len(active)) < 10:
                return True

    return False

def get_all_winery_pages():
    """Get all winery pages"""
    wiki_dir = Path('wiki_markdown')
    if not wiki_dir.exists():
        return []

    # Pages to exclude (not wineries)
    exclude = {
        'Wineries', 'Vineyards', 'People', 'historical-wineries', 'Home',
        'Maps', 'Vintages', 'Mission', 'Templates', 'Other-sources',
        'Retailers', 'Podcasts', 'Custom-Crush', 'Almond-Champagne',
        'California-Champagne', 'Pinot-Noir', 'Petite-Sirah',
        'home', 'Wineries-using-local-fruit', 'space.menu',
        'space.template.Vineyards', 'space.template.Wineries'
    }

    wineries = []
    for md_file in wiki_dir.glob('*.md'):
        page_name = md_file.stem

        if page_name in exclude:
            continue

        # Skip vineyard pages
        if ('-Vineyard' in page_name or '-Ranch' in page_name or '-Family' in page_name or '-Estate' in page_name) and not any(x in page_name.upper() for x in ['WINERY', 'WINE', 'CELLAR']):
            continue

        # Skip people pages
        if any(name in page_name for name in ['Duane-Cronin', 'Eleanor-Ray', 'Emmet-Rixford', 'Nancy-Freire',
                                                'Rusty-Ray', 'Matt-Oetinger', 'Bill-Murphy', 'Barry-Jackson',
                                                'Anthony-Craig', 'Dave-Tong', 'Paul-Romero', 'Kenny-Likitprakong']):
            continue

        wineries.append(page_name)

    return wineries

def main():
    print("Getting active wineries from CSV files...")
    active_names = parse_csv_files()
    print(f"Found {len(active_names)} active licensed wineries")

    print("\nGetting all winery pages...")
    all_wineries = get_all_winery_pages()
    print(f"Found {len(all_wineries)} winery pages")

    # Group by first letter
    by_letter = defaultdict(list)
    for winery in all_wineries:
        first_char = winery[0].upper()
        if first_char.isdigit():
            first_char = '0-9'

        # Check if active
        active = is_active(winery, active_names)

        display_name = winery.replace('-', ' ')
        by_letter[first_char].append((winery, display_name, active))

    # Sort each group
    for letter in by_letter:
        by_letter[letter].sort(key=lambda x: x[0].upper())

    # Build the new Wineries.md
    content = """# Active Wineries in the Santa Cruz Mountains and Santa Clara Valley

This list includes all known wineries registered in the San Benito, San Francisco, San Mateo, Santa Cruz and Santa Clara counties.

Wineries marked with ✅ have active CA ABC licenses as of 2026.

The list of closed, "status unknown" and other wineries with connections to the AVAs can be found [here](historical-wineries).

## Tasting Room Key

- **Tasting room hours**: Opening hours may be subject to change, particularly in winter months. Call ahead
- **Appointment**: Call to schedule an appointment
- **Passport**: Wineries that are typically closed except by appointment or invitation, but participate in the [SCMWA Passport days event](http://www.scmwa.com/passport/index.htm)
- **3rd Saturday**: Several small wineries, particularly in the Santa Clara Valley, only open one weekend a month
- **Invitation**: Wineries that are not open to the general public. The winery may host events such as release parties for mailing list members

**Note**: Some smaller wineries do not pour at the address listed, so always check the location before visiting.

I have created a number of [Google maps](http://maps.google.com/maps/ms?hl=en&msa=0&msid=104973984184650558457.0004487cb796953dd023d&z=10) featuring many of the wineries here.

Any errors, omissions or updates: Please email [scmwine@sbcglobal.net](mailto:scmwine@sbcglobal.net)

---

## Winery Directory

"""

    # Add each section
    for letter in sorted(by_letter.keys()):
        content += f"### {letter}\n\n"
        for page_name, display_name, active in by_letter[letter]:
            check = ' ✅' if active else ''
            content += f"- [{display_name}]({page_name}){check}\n"
        content += "\n"

    content += "---\n\n*For information about vineyards, see the [Vineyards](Vineyards) directory.*\n"

    # Write to file
    output_file = Path('wiki_markdown/Wineries.md')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)

    # Count active wineries
    active_count = sum(1 for letter in by_letter.values() for _, _, active in letter if active)
    print(f"\nRebuilt Wineries.md with:")
    print(f"  - {len(all_wineries)} total wineries")
    print(f"  - {active_count} with active licenses (marked with ✅)")
    print(f"  - Organized into {len(by_letter)} sections")

if __name__ == '__main__':
    main()
