#!/usr/bin/env python3
"""
Fix formatting issues in wiki markdown files:
1. Add spaces around concatenated links
2. Fix malformed tables
3. Add proper heading markers
"""

import os
import re
from pathlib import Path

def fix_concatenated_links(content):
    """Add spaces between concatenated links"""
    # Pattern: ](link1)[text2](link2) -> ](link1) [text2](link2)
    content = re.sub(r'\]\(([^)]+)\)\[', r'](\1) [', content)
    return content

def fix_markdown_spacing(content):
    """Add spaces around words concatenated with links"""
    # Pattern: word[link] -> word [link]
    content = re.sub(r'([a-zA-Z])\[', r'\1 [', content)
    # Pattern: ]word -> ] word
    content = re.sub(r'\]([a-zA-Z])', r'] \1', content)
    return content

def fix_table_format(content):
    """Fix malformed tables where data appears before table structure"""
    lines = content.split('\n')
    new_lines = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # Check if this line contains links/data followed by a table structure
        if i + 1 < len(lines) and lines[i+1].strip().startswith('|'):
            # This might be data that should be in the table
            # Skip it for now and let it stay as is
            new_lines.append(line)
            i += 1
            continue

        # Check for malformed single-column tables
        if line.strip().startswith('|') and '|' in line:
            parts = [p.strip() for p in line.split('|')]
            parts = [p for p in parts if p]  # Remove empty parts

            # If it's a single value line (not a separator), it might need fixing
            if len(parts) == 1 and parts[0] not in ['---', '']:
                # Check if next line is separator
                if i + 1 < len(lines) and '---' in lines[i+1]:
                    # This is a header, keep it
                    new_lines.append(line)
                elif i > 0 and '---' in lines[i-1]:
                    # This is data after a separator, might need a second column
                    # Keep as is for now
                    new_lines.append(line)
                else:
                    new_lines.append(line)
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)

        i += 1

    return '\n'.join(new_lines)

def add_heading_hashes(content):
    """Ensure headings have proper # marks"""
    lines = content.split('\n')
    new_lines = []

    for i, line in enumerate(lines):
        stripped = line.strip()

        # Check if it looks like a heading (single word or short phrase, followed by blank line or new section)
        if stripped and not stripped.startswith('#') and not stripped.startswith('|') and not stripped.startswith('-') and not stripped.startswith('['):
            # Common heading words
            if stripped in ['History', 'Wines', 'Vineyard', 'Location', 'Notes', 'Grapes', 'Varietals']:
                new_lines.append(f'## {stripped}')
                continue

        new_lines.append(line)

    return '\n'.join(new_lines)

def fix_file(file_path):
    """Fix formatting issues in a markdown file"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    original = content

    # Apply fixes
    content = fix_concatenated_links(content)
    content = fix_markdown_spacing(content)
    content = fix_table_format(content)
    content = add_heading_hashes(content)

    # Clean up multiple spaces
    content = re.sub(r'  +', ' ', content)

    # Clean up space before periods
    content = re.sub(r' \.', '.', content)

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

    # Process all .md files
    md_files = list(wiki_dir.glob('*.md'))
    print(f"Found {len(md_files)} markdown files")

    fixed_count = 0
    for md_file in md_files:
        if fix_file(md_file):
            fixed_count += 1
            if fixed_count <= 20:  # Show first 20
                print(f"Fixed: {md_file.name}")

    if fixed_count > 20:
        print(f"... and {fixed_count - 20} more")

    print(f"\nFixed formatting in {fixed_count}/{len(md_files)} files")

if __name__ == '__main__':
    main()
