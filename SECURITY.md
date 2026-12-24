# Security

## Report a problem
Use **Report a vulnerability** on this repository's Security tab. Please do not open a public issue. Only the latest version is supported.

## What the app defends against
The files being previewed are treated as hostile.

- Previews are sandboxed without same-origin access. They cannot read the gallery, its storage or its folder access, open tabs, or navigate the page.
- Page scripts are off by default.
- Previews cannot load anything from the web.
- With scripts on, each script and click handler written in the page is listed by hash and starts by deleting WebRTC. Nested frames inherit the same rule.
- Only web file types under a size limit can be inlined from the chosen folder.
- File and folder names are always shown as text.

## What it cannot promise
- **Scripts on is for folders you trust.** A script can hang the tab. It can read web files (scripts, images, fonts, styles) in the chosen folder if it knows their names. It may be able to trigger an early connection or DNS lookup, which browser policy does not reliably block.
- It relies on the browser's own sandbox. Keep the browser up to date.
- The hosted copy is only as safe as the GitHub account that publishes it. Download `index.html` for the strictest setup.
- If you turn on **Remember folder and stars** in a local copy, other HTML files you open directly on that computer may be able to read the saved folder access.
