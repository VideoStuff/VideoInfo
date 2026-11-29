# VideoInfo

Live AV product-announcements site, published from `main`:
- `index.html` — the latest weekly report
- `reports/YYYY-MM-DD.html` — every report ever published (the archive)
- `reports/index.json` — search index for the archive (generated, do not hand-edit)
- `history.html` — "Past reports" page with search (reads `reports/index.json`)
- `tools/build_index.py` — rebuilds the index and adds the "Past reports" links

## Publishing a new weekly report (standing permission from the repo owner)
1. `git fetch origin main && git checkout -B main origin/main`
2. Write the new report to `index.html` (keep the existing style).
3. Copy it to the archive: `cp index.html reports/$(date +%F).html`
   (use the report's compile date; if a file for that date exists, overwrite it).
4. Run `python3 tools/build_index.py` (rebuilds `reports/index.json`, inserts the
   "Past reports & search" link). Never delete or edit older files in `reports/`.
5. Commit and push directly to `main`: `git push origin HEAD:main`.
   Do not leave the update on a `claude/*` branch and do not open a pull request.
   If the push is rejected: `git fetch origin main && git merge --no-edit origin/main`, then push again.
