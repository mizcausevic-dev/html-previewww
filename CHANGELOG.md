# Changelog

## 1.0.1 (2026-12-24)
Security release.
- Fixed: with page scripts on, a hostile page could send data out over WebRTC
- Fixed: a page could pull any file type from the chosen folder into its preview
- Fixed: crafted CSS could freeze the gallery or use up memory
- Changed: remembering the folder and stars is now opt-in, and unavailable on github.io
- Changed: early-connection hints and nested frames are stripped from previews
- Added: the app refuses to run inside another site's frame
- Fixed: the View menu could open off-screen in narrow windows
- Added: link preview card for the hosted page
- Added: automatic code scanning of the app on every push

## 1.0.0 (2026-12-24)
First public version.
- Folder thumbnails for HTML files, grid and list views
- Sorting, filtering, collapsible folder tree and stars
- Stackable quick filters
- Size cards for large files, so sorting by Largest stays responsive
- Remembered folder, rescan on refresh or tab return
- **Open any folder** route for Downloads, Documents and Desktop
- Large preview with device widths and keyboard navigation
- Sandboxed previews, scripts off by default
