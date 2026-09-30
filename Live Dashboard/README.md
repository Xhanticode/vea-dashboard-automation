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
- The build also writes an identical copy to `public/index.html` — that's the one
  folder the live Cloudflare Worker actually serves (see below). Kept separate from
  `index.html` so the existing monthly routine / Claude Artifact publish flow, which
  reads `Live Dashboard/index.html`, is unaffected by the live site existing.

## Refreshing it each month

```
cd "../pipeline" && python3 build_data.py      # pulls the latest month into data.py
cd "../Live Dashboard" && python3 build_dashboard.py   # regenerates index.html + public/index.html
```

## Live hosting (Cloudflare Workers)

The dashboard is also deployed as a live site at
**https://vea-group-dashboard.vea-group-dashboard-automation.workers.dev** —
this is Tier 2 (a real hosted app you can bookmark/share a stable link to),
separate from the Claude Artifact link used for Tier 1.

Config lives in `../wrangler.toml` and `../src/index.js` (repo root, not this
folder — it needs to sit next to `package.json`). The Worker just serves
`Live Dashboard/public/index.html` as a static asset for now; `src/index.js` is
where future live-data routes (e.g. `/api/data` calling the Google Ads/Meta/GA4
APIs directly instead of waiting for the monthly rebuild) will get added.

To redeploy after a rebuild, from the repo root:

```
python3 "Live Dashboard/build_dashboard.py"
npx wrangler deploy
```

Requires being logged in once via `npx wrangler login` (opens a browser to
authorize against the veagroup.co.za Cloudflare account).

**Still open:** the site isn't gated yet — anyone with the link can view it.
Cloudflare Access (email-OTP login restricted to @veagroup.co.za) and a custom
domain still need setting up before this is the primary way people view the
dashboard, rather than the Artifact link.

## What's next

This is Phase 1 — a live read of what already ran. The roadmap panel at the bottom
of the dashboard flags Phase 2: turning it into a turnkey control centre that also
*plans* and *schedules* campaigns across Meta, Google and LinkedIn, not just reports
on them.
