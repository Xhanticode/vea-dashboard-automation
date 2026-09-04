# VEA Group — Live Dashboard

`index.html` is a single-page dashboard covering all 29 VEA Group brands: portfolio
stat tiles, ad-spend / follower-growth / channel-coverage charts, and a sortable,
filterable table with a per-channel drill-down for every brand (Google Ads, Meta
Ads, LinkedIn Ads, LinkedIn organic, GA4, Meta organic). Open it directly in a
browser — it's fully self-contained, no server needed.

## How it's built

- `pipeline/data.py` (one level up, in `Marketing Reports/pipeline/`) is the single
  source of truth — the same file the monthly client PDFs are generated from.
- `build_dashboard.py` reads that module, reshapes it, and writes the result into
  `template.html` (replacing the `/*__DASHBOARD_DATA__*/` placeholder) to produce
  `index.html`.
- **Never hand-edit `index.html`** — it's generated and will be overwritten. Edit
  `template.html` (layout/styling/logic) or `pipeline/data.py` (numbers) instead.

## Refreshing it each month

```
cd "../pipeline" && python3 build_data.py      # pulls the latest month into data.py
cd "../Live Dashboard" && python3 build_dashboard.py   # regenerates index.html
```

## What's next

This is Phase 1 — a live read of what already ran. The roadmap panel at the bottom
of the dashboard flags Phase 2: turning it into a turnkey control centre that also
*plans* and *schedules* campaigns across Meta, Google and LinkedIn, not just reports
on them.
