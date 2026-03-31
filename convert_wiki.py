#!/usr/bin/env python3
"""
Convert HTML wiki pages to GitHub-flavored Markdown
"""

import os
import re
from pathlib import Path
from html.parser import HTMLParser
import html

class WikiHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.markdown = []
        self.current_tag = None
        self.in_table = False
        self.table_rows = []
        self.current_row = []
        self.skip_content = False
        self.list_level = 0

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)

        if tag == 'h1':
            self.current_tag = 'h1'
        elif tag == 'h2':
            self.current_tag = 'h2'
        elif tag == 'h3':
            self.current_tag = 'h3'
        elif tag == 'p':
            self.current_tag = 'p'
        elif tag == 'br':
            if not self.in_table:
                self.markdown.append('\n')
        elif tag == 'img':
            src = attrs_dict.get('src', '')
            alt = attrs_dict.get('alt', '')
            # Convert image paths
            if src.startswith('/mainSpace/files/'):
                img_name = src.split('/')[-1]
                self.markdown.append(f'![{alt}](images/{img_name})')
            elif src.startswith('http'):
                self.markdown.append(f'![{alt}]({src})')
        elif tag == 'a':
            href = attrs_dict.get('href', '')
            self.current_tag = ('link', href)
        elif tag == 'table':
            self.in_table = True
            self.table_rows = []
        elif tag == 'tr':
            self.current_row = []
        elif tag == 'td' or tag == 'th':
            self.current_tag = 'td'
        elif tag == 'ul':
            self.list_level += 1
            self.current_tag = 'ul'
        elif tag == 'li':
            indent = '  ' * (self.list_level - 1)
            self.markdown.append(f'\n{indent}- ')
            self.current_tag = 'li'
        elif tag in ['head', 'style', 'script']:
            self.skip_content = True

    def handle_endtag(self, tag):
        if tag in ['head', 'style', 'script']:
            self.skip_content = False
        elif tag == 'h1' or tag == 'h2' or tag == 'h3':
            self.markdown.append('\n\n')
            self.current_tag = None
        elif tag == 'p':
            self.markdown.append('\n\n')
            self.current_tag = None
        elif tag == 'a':
            self.current_tag = None
        elif tag == 'table':
            if self.table_rows:
                # Create markdown table
                self.markdown.append('\n')
                for i, row in enumerate(self.table_rows):
                    self.markdown.append('| ' + ' | '.join(row) + ' |\n')
                    if i == 0:  # Add header separator
                        self.markdown.append('| ' + ' | '.join(['---'] * len(row)) + ' |\n')
                self.markdown.append('\n')
            self.in_table = False
            self.table_rows = []
        elif tag == 'tr':
            if self.current_row:
                self.table_rows.append(self.current_row)
            self.current_row = []
        elif tag == 'td' or tag == 'th':
            self.current_tag = None
        elif tag == 'ul':
            self.list_level -= 1
            if self.list_level == 0:
                self.markdown.append('\n')
            self.current_tag = None

    def handle_data(self, data):
        if self.skip_content:
            return

        data = data.strip()
        if not data:
            return

        # Unescape HTML entities
        data = html.unescape(data)

        if self.current_tag == 'h1':
            self.markdown.append(f'# {data}')
        elif self.current_tag == 'h2':
            self.markdown.append(f'## {data}')
        elif self.current_tag == 'h3':
            self.markdown.append(f'### {data}')
        elif isinstance(self.current_tag, tuple) and self.current_tag[0] == 'link':
            href = self.current_tag[1]
            # Convert wiki links
            if href.endswith('.html'):
                # Remove .html and decode URL encoding
                link_name = href.replace('.html', '').replace('%20', ' ')
                self.markdown.append(f'[{data}]({link_name})')
            else:
                self.markdown.append(f'[{data}]({href})')
        elif self.current_tag == 'td':
            self.current_row.append(data)
        elif self.current_tag in ['li', 'p', None]:
            self.markdown.append(data)
        else:
            self.markdown.append(data)

    def get_markdown(self):
        result = ''.join(self.markdown)
        # Clean up excessive newlines
        result = re.sub(r'\n{3,}', '\n\n', result)
        return result.strip()

def convert_html_to_markdown(html_content):
    """Convert HTML content to Markdown"""
    parser = WikiHTMLParser()
    parser.feed(html_content)
    return parser.get_markdown()

def main():
    # Paths
    source_dir = Path('wiki_extract/scmwine/mainSpace')
    output_dir = Path('wiki_markdown')
    output_dir.mkdir(exist_ok=True)

    # Process all HTML files
    html_files = list(source_dir.glob('*.html'))
    print(f"Found {len(html_files)} HTML files to convert")

    converted = 0
    for html_file in html_files:
        try:
            # Read HTML
            with open(html_file, 'r', encoding='utf-8', errors='ignore') as f:
                html_content = f.read()

            # Convert to Markdown
            markdown_content = convert_html_to_markdown(html_content)

            # Create output filename (replace spaces with dashes for GitHub Wiki)
            output_name = html_file.stem.replace(' ', '-') + '.md'
            output_path = output_dir / output_name

            # Write Markdown
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)

            converted += 1
            if converted % 50 == 0:
                print(f"Converted {converted}/{len(html_files)} files...")

        except Exception as e:
            print(f"Error converting {html_file.name}: {e}")

    print(f"\nConversion complete! {converted}/{len(html_files)} files converted")
    print(f"Markdown files saved to: {output_dir}")

if __name__ == '__main__':
    main()
