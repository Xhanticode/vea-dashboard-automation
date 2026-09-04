# Reporting data sources — source of truth per platform

_Last updated: 4 Aug 2026_

| Platform | Source (current) | How | Notes |
|---|---|---|---|
| **Meta Ads** | **Native Meta Ads MCP** ✅ | `ads_get_ad_entities`, level=account, time_range, parse ZAR/%/commas | Migrated off Windsor 4 Aug 2026. Free, first-party, covers the whole portfolio. Returns formatted strings — parse them. Only id+name back = not active that month. |
| **Meta ORGANIC (FB + IG)** | **Native → Google Sheet** ✅ | `MetaOrganic_MonthlyExport.gs` (Graph API, page tokens, 30-day IG chunks) writes the "MetaOrganic" tab; Claude reads via gviz CSV | Added 28 Aug 2026 — NO Windsor. FB = followers, follower growth, post engagements (page reach/impressions deprecated in Graph v21). IG = followers, reach, profile views, interactions. Pages: Titan 101992676292845, Renexh 113595458310512, VLA 714752108398733, VEA Civils 126624873871800, VEA Connect 128669090127596 (assign to the system user). |
| **Google Ads** | **Native → Google Sheet** ✅ | Google Ads Scripts (one per live account) write to the "GoogleAds" tab; Claude reads via gviz CSV | Migrated 4 Aug 2026, validated vs Windsor to the number for all 3 brands. Live IDs: Titan 5552755474, Renexh 2095643472, VEA Legacy 3391826360. Ignore dead 1491627233. |
| **GA4** | **Native → Google Sheet** ✅ | GA4 Apps Script (Analytics Data API) writes the "GA4" tab; Claude reads via gviz CSV | Migrated 4 Aug 2026, matched Windsor exactly. |
| **LinkedIn organic** | Windsor.ai (kept) | `get_data` linkedin_organic | Native path (Apps Script) is built + validated but PARKED pending LinkedIn Community Management API approval. Switch when approved. |
| **LinkedIn ads** | Windsor.ai (kept) | `get_data` (LinkedIn ads connector) | Only 2 brands run LinkedIn ads. Windsor is the source for now. |

**Decision (4 Aug 2026):** Windsor is retained ONLY for LinkedIn (organic + ads). Everything else is native (Meta MCP, Google Ads Scripts, GA4 Apps Script). 11 brands connected to LinkedIn in Windsor; 2 run LinkedIn ads. LinkedIn native Apps Script (`LinkedIn_MonthlyExport.gs`) is ready for when CMA access is approved.

**Reporting Sheet:** `1ZuYs4zcqRFbJF3Gb4N-AQ0kbW0-6eigaXzWc2i7loDI` (link-shared, Viewer). Read tabs via `.../gviz/tq?tqx=out:csv&sheet=GoogleAds&cb=<ts>` and `&sheet=GA4`. Tab names must be space-free (spaces break the CSV read). Google scripts run 07:00 on the 1st; the report task runs 08:00 so the Sheet is fresh.

## Meta Ads MCP — account IDs
Titan Secure ZA `772402251300985` · Renexh `972270608400907` · VEA Legacy Aviation `1002512315411647`
(Also available in the same connector: Goats Window, VEA Roads, Spress, veastudbreeders, Comfy Foods estate, etc.)

## Why Google "native API" can't run inside Claude's environment
- The sandbox has **no network egress to Google** (DNS fails for googleads.googleapis.com, analyticsdata.googleapis.com, oauth2.googleapis.com).
- Google publishes **no first-party Ads/GA4 MCP** (Meta does — that's why Meta works natively).
- So Google data must come via either an **aggregator MCP** (Supermetrics / Coupler.io / Windsor) or a **native pull that runs on Google's side** (Apps Script / Cloud Function / Looker export) writing to a Google Sheet that Claude then reads.

## Google migration options (decide, then implement)
1. **Native via Google Apps Script → Google Sheet (most faithful to "native API", free, automated).** An Apps Script in the VEA Google account uses the GA4 Data API (built-in Analytics advanced service) and the Google Ads API (developer token + refresh token) to write monthly totals into a Sheet. Claude reads the Sheet via the Google Drive MCP. Needs: Google Cloud project, GA4 property viewer access, Google Ads API developer token (approval can take days).
2. **Supermetrics MCP (fastest, MCP-mediated, paid).** Connect + authorise; drop-in for Google Ads + GA4. Not "native" but reliable inside Claude.
3. **Stay on Windsor for Google** until one of the above is ready.
