# GitHub Wiki Setup Instructions

## What's Ready

✅ Converted 353 HTML pages to Markdown
✅ Extracted 47 images
✅ Created Home page
✅ Committed everything to Git

## Next Steps to Publish to GitHub Wiki

### 1. Enable Wiki on GitHub

1. Go to https://github.com/scmwine/Wineries
2. Click **Settings** tab
3. Scroll down to **Features** section
4. Check the **Wikis** checkbox to enable it

### 2. Initialize the Wiki

1. Click the **Wiki** tab in your repository
2. Click **Create the first page**
3. Add any temporary content (we'll replace it)
4. Click **Save Page**

This creates the wiki repository.

### 3. Clone and Replace Wiki Content

```bash
# Navigate to the wineries directory
cd /Users/dtong/Documents/Wineries

# Clone the wiki repository
git clone https://github.com/scmwine/Wineries.wiki.git wiki_temp

# Remove the temporary content
rm -rf wiki_temp/*

# Copy our converted content
cp -r wiki_markdown/* wiki_temp/

# Commit and push
cd wiki_temp
git add -A
git commit -m "Import SCM Wine wiki content from 2014 archive"
git push origin master

# Clean up
cd ..
rm -rf wiki_temp
```

### 4. View Your Wiki

Go to https://github.com/scmwine/Wineries/wiki

## Alternative: Manual Setup via Web Interface

If you prefer not to use the command line for the wiki:

1. Enable Wiki (step 1 above)
2. Create first page (step 2 above)
3. Manually create pages by clicking "New Page" and copying content from the `wiki_markdown` folder

**Note:** This would be tedious for 353 pages, so the Git method is strongly recommended!

## What's Included

- **353 winery/vineyard pages** with information about:
  - Owners and winemakers
  - Contact information
  - Wine varieties
  - Vineyard details

- **47 images** of wineries, vineyards, and wine labels

- **Index pages** for navigation:
  - Wineries list
  - Vineyards directory
  - People directory
  - Maps

## Folder Structure

```
wiki_markdown/
├── Home.md (main landing page)
├── AHLGREN.md
├── RIDGE-VINEYARDS.md
├── ... (350 more winery pages)
└── images/
    ├── Ahlgren1.jpg
    ├── Ridge.jpg
    └── ... (45 more images)
```

## Need Help?

If you encounter any issues:
1. Make sure Wikis are enabled in repository settings
2. Ensure you've created at least one page through the web interface first
3. Check that you're authenticated with GitHub (use your personal access token)
