#!/usr/bin/env python3
"""
Fix tables where data appears before/outside the table structure
Specifically handles cases where links appear on a line before the table
"""

import re
from pathlib import Path

def extract_data_from_line(line):
    """Extract URLs and email from a line containing multiple links"""
    data = {}

    # Extract web site
    website_match = re.search(r'\[(https?://[^\]]+)\]\(https?://[^)]+\)', line)
    if website_match:
        data['Web Site'] = website_match.group(0)

    # Extract email
    email_match = re.search(r'\[([^\]]+@[^\]]+)\]\(mailto:[^)]+\)', line)
    if email_match:
        data['Email'] = email_match.group(0)

    # Extract map links
    map_match = re.search(r'\[Map[^\]]*\]\(http://maps\.google[^)]+\)', line)
    if map_match:
        data['Maps'] = map_match.group(0)
        data['Map'] = map_match.group(0)

    return data

def fix_table_in_content(content):
    """Fix tables where data appears outside table structure"""
    lines = content.split('\n')
    new_lines = []
    extracted_data = {}
    skip_next = False

    i = 0
    while i < len(lines):
        line = lines[i]

        # Skip lines we've marked to skip
        if skip_next:
            skip_next = False
            i += 1
            continue

        # Check if line contains links before a table
        if i + 1 < len(lines) and '](http' in line and '](mailto' in line:
            # Check if next line starts a table
            if lines[i+1].strip().startswith('|'):
                # Extract data from this line
                extracted_data = extract_data_from_line(line)
                # Skip this line, we'll put data in table
                i += 1
                continue

        # If we're in a table and have extracted data, fill in empty cells
        if line.strip().startswith('|') and extracted_data:
            parts = line.split('|')

            # Check if this row has a field name that matches our extracted data
            if len(parts) >= 2:
                field_name = parts[1].strip()

                # If this field is in our extracted data and the value cell is empty
                if field_name in extracted_data:
                    # Check if value column is empty
                    if len(parts) >= 3 and not parts[2].strip():
                        # Fill in the data
                        parts[2] = ' ' + extracted_data[field_name] + ' '
                        line = '|'.join(parts)

        new_lines.append(line)
        i += 1

    return '\n'.join(new_lines)

def fix_file(file_path):
    """Fix a markdown file"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    original = content
    content = fix_table_in_content(content)

    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

def main():
    wiki_dir = Path('wiki_markdown')

    if not wiki_dir.exists():
        print(f"Error: {wiki_dir} not found")
        return

    md_files = list(wiki_dir.glob('*.md'))
    print(f"Checking {len(md_files)} files for table data issues...")

    fixed_count = 0
    for md_file in md_files:
        if fix_file(md_file):
            fixed_count += 1
            print(f"Fixed: {md_file.name}")

    print(f"\nFixed {fixed_count} files")

if __name__ == '__main__':
    main()
