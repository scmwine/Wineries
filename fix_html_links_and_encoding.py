#!/usr/bin/env python3
"""
Fix .html links and URL-encoded characters in markdown files
"""

import re
import urllib.parse
from pathlib import Path

def fix_html_links(content):
    """Remove .html extensions from wiki links"""
    # Pattern: [text](link.html) or [text](link.html#anchor)
    content = re.sub(r'\]\(([^)]+)\.html(#[^)]+)?\)', r'](\1\2)', content)
    return content

def decode_url_in_links(content):
    """Decode URL-encoded characters in markdown links"""
    def decode_link(match):
        text = match.group(1)
        link = match.group(2)

        # Skip external URLs
        if link.startswith(('http://', 'https://', 'mailto:')):
            return match.group(0)

        # Decode the link
        decoded_link = urllib.parse.unquote(link)

        # Replace spaces with hyphens (GitHub Wiki format)
        decoded_link = decoded_link.replace(' ', '-')

        return f'[{text}]({decoded_link})'

    # Match [text](link) pattern
    content = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', decode_link, content)

    return content

def fix_file(file_path):
    """Fix a markdown file"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    original = content

    # Apply fixes
    content = fix_html_links(content)
    content = decode_url_in_links(content)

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
    print(f"Checking {len(md_files)} files for .html links and URL encoding...")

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
