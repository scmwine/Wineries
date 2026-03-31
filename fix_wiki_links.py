#!/usr/bin/env python3
"""
Fix wiki links by replacing spaces with hyphens
"""

import os
import re
from pathlib import Path

def fix_links_in_file(file_path):
    """Fix wiki links in a markdown file"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    original_content = content

    # Pattern to match wiki links: [text](link with spaces)
    # We want to replace spaces with hyphens in the link part only
    def replace_link(match):
        text = match.group(1)
        link = match.group(2)

        # Skip external URLs (http://, https://, mailto:)
        if link.startswith(('http://', 'https://', 'mailto:')):
            return match.group(0)

        # Skip anchors (#)
        if link.startswith('#'):
            return match.group(0)

        # Replace spaces with hyphens in the link
        fixed_link = link.replace(' ', '-')

        return f'[{text}]({fixed_link})'

    # Replace links
    content = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', replace_link, content)

    # Only write if content changed
    if content != original_content:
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
        if fix_links_in_file(md_file):
            fixed_count += 1
            print(f"Fixed: {md_file.name}")

    print(f"\nFixed links in {fixed_count}/{len(md_files)} files")

if __name__ == '__main__':
    main()
