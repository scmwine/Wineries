#!/usr/bin/env python3
"""
Fix single-column tables to be proper two-column Field | Details tables
"""

import re
from pathlib import Path

def fix_single_column_table(content):
    """Convert single-column tables to two-column tables"""
    lines = content.split('\n')
    new_lines = []
    in_table = False
    table_start = -1

    i = 0
    while i < len(lines):
        line = lines[i]

        # Check if this is a single-column table header
        if line.strip().startswith('| Owners |') or line.strip().startswith('| Winemaker |'):
            # Check if it's followed by a single-column separator
            if i + 1 < len(lines) and lines[i+1].strip() == '| --- |':
                # This is a malformed single-column table, fix it
                table_start = i

                # Collect all table rows
                table_rows = []
                j = i
                while j < len(lines):
                    if lines[j].strip().startswith('|'):
                        # Skip the separator line
                        if lines[j].strip() != '| --- |':
                            table_rows.append(lines[j])
                        j += 1
                    else:
                        break

                # Convert to two-column format
                new_lines.append('| Field | Details |')
                new_lines.append('| --- | --- |')

                for row in table_rows:
                    # Parse the row
                    parts = [p.strip() for p in row.split('|')]
                    parts = [p for p in parts if p]  # Remove empty

                    if len(parts) == 1:
                        # Single column - field name with no data
                        new_lines.append(f'| {parts[0]} | |')
                    elif len(parts) >= 2:
                        # Already has two columns
                        new_lines.append(row)

                # Skip past the original table
                i = j
                continue

        new_lines.append(line)
        i += 1

    return '\n'.join(new_lines)

def add_heading_if_missing(content):
    """Add # heading if file starts with image or text without heading"""
    lines = content.split('\n')

    # If first line is an image and second is text without #
    if len(lines) >= 2:
        if lines[0].strip().startswith('![') and lines[1].strip() and not lines[1].strip().startswith('#'):
            # Extract the winery name from line 1
            name = lines[1].strip()
            lines[1] = f'# {name}'
            return '\n'.join(lines)

    # If first line is text without # (not an image, not empty)
    if lines and lines[0].strip() and not lines[0].strip().startswith('#') and not lines[0].strip().startswith('!['):
        name = lines[0].strip()
        lines[0] = f'# {name}'
        return '\n'.join(lines)

    return content

def fix_file(file_path):
    """Fix a markdown file"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    original = content

    content = add_heading_if_missing(content)
    content = fix_single_column_table(content)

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
    print(f"Checking {len(md_files)} files for single-column tables...")

    fixed_count = 0
    for md_file in md_files:
        if fix_file(md_file):
            fixed_count += 1
            if fixed_count <= 30:
                print(f"Fixed: {md_file.name}")

    if fixed_count > 30:
        print(f"... and {fixed_count - 30} more")

    print(f"\nFixed {fixed_count} files")

if __name__ == '__main__':
    main()
