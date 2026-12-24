<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="brand/logo-on-dark.svg"><img src="brand/logo-on-light.svg" alt="HTML Previewww" width="420"></picture></p>

**See every HTML file in a folder at once.** One HTML file, no install, no account, works offline.

**[Try it live](https://mizcausevic-dev.github.io/html-previewww/)** (your files are read in your browser and are not uploaded)

![HTML Previewww showing a folder of pages](gifs/hero.gif)

## Use it
1. Download `index.html`.
2. Open it in Chrome or Edge.
3. Click **Open folder**, or drop a folder on the page.

**Downloads, Documents or Desktop?** Chrome will not hand these folders to a web page's folder picker. Use **Open any folder** instead. It reads the folder once and does not remember it. A subfolder of Downloads works with **Open folder**.

## What it does
- Thumbnails for `.html`, `.htm` and `.xhtml` files, up to 6 folders deep
- Grid or list, size slider, starred pages
- Collapsible folder tree with counts
- One-click filters: Duplicates, Over 10 MB, Has scripts, Starred
- Sort by date, name, size or folder; filter by name, title or page text
- Large preview with desktop, tablet and phone widths and arrow-key navigation
- Loads local CSS, images, scripts and video that sit inside the chosen folder
- Remembers your folder and rescans on **Refresh** or when you return to the tab

It skips `node_modules`, `.git`, `dist`, `build`, `out`, `vendor` and cache folders.

## Large files
- Files over 2 MB show a size card instead of a live thumbnail.
- Files over 10 MB ask before opening in the large preview.

## Privacy and safety
- No server, analytics or accounts.
- Previews run in sandboxed frames without same-origin access. Page scripts are **off** until you turn them on.
- A Content Security Policy blocks previews from loading web resources.
- Only turn scripts on for folders you trust. A script can still hang the tab, and this tool is not a malware scanner.

## Limits
- Tested in headless Chromium. Other browsers are untested.
- Web-hosted fonts, images and libraries do not load, by design.
- ES module imports and files fetched by scripts are not resolved.
- Duplicates means identical contents, checked for files under 8 MB.
- For files of 8 MB or more, scripts are detected from the first and last 1 MB only.

![Large preview](screenshots/02-inspector.png)
![List view](screenshots/03-list-sorted.png)

## Rebuild the assets
`source/` holds the editable originals. With Python (`playwright`, `pillow`, `numpy`, `opencv-python`, `fonttools`, `python-pptx`), ffmpeg and LibreOffice:

```
python source/demo.py Studio     # fictional demo pages
python source/shots.py           # screenshots
python source/social.py          # social graphics
python source/video.py           # videos and GIF
python source/docs.py            # one-pager and deck
python source/brand.py           # logo and icons
```

## Licence
MIT. Manrope font under the SIL Open Font License.
