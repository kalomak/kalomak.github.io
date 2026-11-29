# AGENTS.md

Static site. All content in `./content.json` (`bio`, `items`). Rendered by `./script.js`.

## Updating content

1. Pull GitHub contributions: `python3 scripts/contributions.py`.
2. Add or edit other items in `./content.json` by hand.
    - Fields: `title`, `url`, `subtitle`, `date`, `priority`, `description`, `tags`, `thumbnail`, `links`.
    - Order: higher `priority` first, then newer `date`.
3. Put thumbnails (`.png` or `.mp4`) in `./thumbnails/` and reference them as `thumbnails/<name>`.
4. Preview: `npm run dev`.
