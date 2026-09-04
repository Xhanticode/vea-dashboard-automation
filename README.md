# VEA Dashboard Automation

This repo is the working set for the **VEA Group Live Dashboard**'s monthly cloud
refresh. It's a scoped mirror of two folders from the main reporting pipeline —
not the full pipeline (no client PDFs, no Windsor workbooks, no Canva build).

- `pipeline/` — `data.py` (the current month's numbers) + `build_data.py` (the
  script that refreshes those numbers from Google Sheets / Windsor / Meta and
  regenerates `data.py`), plus the two reference docs the refresh needs
  (`brands.md` — the brand × channel × account-ID matrix, `data-sources.md` —
  where each channel's numbers come from).
- `Live Dashboard/` — `build_dashboard.py` (reads `pipeline/data.py` and writes
  `index.html`), `template.html` (the editable source), `index.html` (the
  generated output — don't hand-edit).

A scheduled cloud routine runs monthly: refresh `pipeline/data.py`'s source
blobs from live data → `python3 build_data.py` → `python3 build_dashboard.py`
→ republish the dashboard artifact → commit the updated numbers back here.
