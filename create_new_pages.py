#!/usr/bin/env python3
"""
Create new wiki pages for unmatched wineries
"""

import csv
import re
from pathlib import Path

def normalize_name(name):
    """Normalize winery name"""
    name = name.upper()
    name = re.sub(r'\s+(INC|LLC|CORP|CORPORATION|L-PSHIP|LP)\s*$', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def name_to_filename(name):
    """Convert business name to wiki filename format"""
    name = name.upper()
    name = re.sub(r'\s+(INC|LLC|CORP|CORPORATION|L-PSHIP|LP)\s*$', '', name)
    name = re.sub(r'[^\w\s\-&\']', '', name)
    name = name.strip().replace(' ', '-')
    return name

def name_to_title(name):
    """Convert business name to page title"""
    name = re.sub(r'\s+(INC|LLC|CORP|CORPORATION|L-PSHIP|LP)\s*$', '', name, flags=re.IGNORECASE)
    return name.strip()

def parse_address(address):
    """Parse address to extract components"""
    # Address format: "STREET,CITY, STATE  ZIP"
    parts = address.split(',')
    if len(parts) >= 2:
        street = parts[0].strip()
        city_state_zip = ','.join(parts[1:]).strip()
        return f"{street}, {city_state_zip}"
    return address

def create_winery_page(business_name, info):
    """Create a new winery page from template"""
    title = name_to_title(business_name)
    address = parse_address(info['address'])
    owner = info['owner']

    # Try to geocode from address for map link
    # For now, use a placeholder
    map_link = "http://maps.google.com"

    content = f"""# {title}

| Field | Details |
| --- | --- |
| Owners | {owner} |
| Winemaker | |
| Address | {address} |
| Phone | |
| Web Site | |
| Email | |
| First Vintage | {info['orig_date'][:4] if info['orig_date'] else ''} |
| Current Production | |
| CA ABC License | {info['license']} (Active) |

## History

## Wines
"""

    return content

def parse_csv_files():
    """Parse all CSV files"""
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
                            wineries[business_name] = {
                                'name': business_name,
                                'owner': row['Primary Owner'],
                                'address': row['Premises Addr.'].split('Census')[0].strip(),
                                'license': row['License Number'],
                                'orig_date': row['Orig. Iss. Date']
                            }
        except FileNotFoundError:
            pass

    return wineries

def get_existing_pages():
    """Get list of existing wiki pages"""
    wiki_dir = Path('wiki_markdown')
    if not wiki_dir.exists():
        return set()
    return {f.stem for f in wiki_dir.glob('*.md')}

def find_matching_page(business_name, existing_pages):
    """Find matching page"""
    filename = name_to_filename(business_name)
    if filename in existing_pages:
        return filename

    normalized = normalize_name(business_name)
    for page in existing_pages:
        page_normalized = normalize_name(page.replace('-', ' '))
        if page_normalized == normalized or normalized in page_normalized or page_normalized in normalized:
            return page
    return None

def main():
    print("Processing wineries...")
    active_wineries = parse_csv_files()
    existing_pages = get_existing_pages()

    # Find unmatched wineries
    unmatched = []
    for business_name, info in sorted(active_wineries.items()):
        if not find_matching_page(business_name, existing_pages):
            unmatched.append((business_name, info))

    print(f"Creating {len(unmatched)} new pages...")

    wiki_dir = Path('wiki_markdown')
    wiki_dir.mkdir(exist_ok=True)

    created = 0
    for business_name, info in unmatched:
        filename = name_to_filename(business_name) + '.md'
        filepath = wiki_dir / filename

        # Don't overwrite existing files
        if filepath.exists():
            print(f"Skipping {filename} - already exists")
            continue

        content = create_winery_page(business_name, info)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        created += 1
        if created <= 10:
            print(f"Created: {filename}")

    if created > 10:
        print(f"... and {created - 10} more")

    print(f"\nTotal created: {created} new pages")

if __name__ == '__main__':
    main()
