# -*- coding: utf-8 -*-
"""
VEA Group — Live Dashboard builder.

Reads the reporting pipeline's data.py (pipeline/data.py — same source the monthly
client PDFs are built from) and regenerates index.html here with the latest numbers
embedded. Run this every month right after `python3 build_data.py` in pipeline/.

Usage (from this folder):
    python3 build_dashboard.py

It does not touch pipeline/ — read-only import.
"""
import sys, os, json, base64, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
PIPELINE = os.path.join(os.path.dirname(HERE), "pipeline")
sys.path.insert(0, PIPELINE)
import data as D  # noqa: E402

LOGO_PATH = os.path.join(HERE, "assets", "vea-logo.png")

# ---- brand -> category (for filtering/grouping in the dashboard) ----
CATEGORY = {
    "VEA Group": "Group HQ",
    "Titan Secure SA": "Security & Tech",
    "Titan Secure USA": "Security & Tech",
    "Titan Technologies": "Security & Tech",
    "Renexh": "Industrial Equipment",
    "VEA Legacy Aviation": "Aviation",
    "VEA Road Maintenance & Civils": "Infrastructure (UK)",
    "VEA Water": "Infrastructure (UK)",
    "VEA Telecoms": "Infrastructure (UK)",
    "VEA Highways": "Infrastructure (UK)",
    "VEA Energy": "Infrastructure (UK)",
    "VEA Facilities Management": "Infrastructure (UK)",
    "VEA Connect": "Infrastructure (UK)",
    "VCom": "Infrastructure (UK)",
    "VEA Group UK": "Infrastructure (UK)",
    "London Bridge Finance": "Finance & Investment",
    "Apex Underwriters": "Finance & Investment",
    "VEA Copper Empire": "Finance & Investment",
    "VEA Capital Partners": "Finance & Investment",
    "Indlela Road Construction SA": "Construction (SA)",
    "Kwindlela Construction": "Construction (SA)",
    "Comfy Foods": "Food & Agriculture",
    "Food Stack": "Food & Agriculture",
    "VEA Foods": "Food & Agriculture",
    "Rivers End Farm": "Food & Agriculture",
    "VEA Stud Breeders": "Food & Agriculture",
    "Goats Window Cape Lob Ears": "Food & Agriculture",
    "Fortune 500 Legacy Lines": "Food & Agriculture",
    "VEA Destinations": "Travel & Leisure",
}

# ---- brand -> account/campaign manager owner (per Xhanti, confirmed 2 Sep 2026) ----
MANAGER = {
    "Comfy Foods": "Craig", "Food Stack": "Craig", "VEA Foods": "Craig",
    "Indlela Road Construction SA": "Craig", "Kwindlela Construction": "Craig",
    "VEA Road Maintenance & Civils": "Craig",
    "Titan Secure SA": "Xhanti", "Titan Technologies": "Xhanti", "Renexh": "Xhanti",
    "VEA Legacy Aviation": "Xhanti", "VEA Connect": "Xhanti", "VEA Group": "Xhanti",
    "VEA Group UK": "Xhanti", "VEA Telecoms": "Xhanti", "VEA Highways": "Xhanti",
    "VEA Water": "Xhanti", "VEA Energy": "Xhanti", "VEA Facilities Management": "Xhanti",
    "Titan Secure USA": "Kashiefah", "Fortune 500 Legacy Lines": "Kashiefah",
    "Goats Window Cape Lob Ears": "Kashiefah", "Rivers End Farm": "Kashiefah",
    "London Bridge Finance": "Kashiefah", "Apex Underwriters": "Kashiefah",
    "VEA Capital Partners": "Kashiefah", "VEA Copper Empire": "Kashiefah",
    "VEA Stud Breeders": "Kashiefah", "VEA Destinations": "Kashiefah",
    "VCom": "Kashiefah",  # reassigned from Xhanti 30 Sep 2026
}

# Real brand hex (from build_pdf.py THEME) — used only as a small identity swatch
# next to the brand name in the table, never to encode a data value.
THEME = {
    "Titan Secure SA": "#00263E", "Renexh": "#034A78", "VEA Legacy Aviation": "#131211",
    "VEA Telecoms": "#050708", "VEA Road Maintenance & Civils": "#332D2E",
    "VEA Facilities Management": "#056B37", "VEA Energy": "#3F83C0", "VCom": "#1B1464",
    "VEA Connect": "#035081", "VEA Group UK": "#111111", "VEA Highways": "#800020",
    "VEA Stud Breeders": "#000000", "Rivers End Farm": "#0D6C4B",
    "Apex Underwriters": "#000000", "Fortune 500 Legacy Lines": "#172D43",
    "London Bridge Finance": "#33394B", "VEA Capital Partners": "#020304",
    "VEA Copper Empire": "#AE6F2F", "VEA Foods": "#332D2E", "Comfy Foods": "#322D2E",
    "Indlela Road Construction SA": "#FF6345", "Kwindlela Construction": "#96C650",
    "Food Stack": "#000000",
}

def slot(rec, cur_key, prior_key):
    """Reshape a {'jul':{...},'jun':{...}} pair into {'cur':{...},'prior':{...}} — jul/jun are the
    pipeline's internal (month-agnostic) slot names; jul=current period, jun=prior period."""
    if rec is None:
        return None
    return {"cur": rec.get(cur_key), "prior": rec.get(prior_key)}

def build_brand(name, b):
    return {
        "key": name,
        "category": CATEGORY.get(name, "Other"),
        "manager": MANAGER.get(name, "Unassigned"),
        "color": THEME.get(name),
        "google": slot(b.get("google"), "jul", "jun"),
        "meta": slot(b.get("meta"), "jul", "jun"),
        "li": slot(b.get("li"), "jul", "jun"),
        "li_ads": slot(b.get("li_ads"), "jul", "jun"),
        "ga4": slot(b.get("ga4"), "jul", "jun"),
        "mo": slot(b.get("mo"), "jul", "jun"),
        "mo_branches": b.get("mo_branches"),
        "sessions_2026": b.get("sessions_2026"),
    }

def build():
    # Totals, spend/growth leaders and channel coverage are computed client-side (dashboard
    # JS) from `brands` instead of here, so every stat tile and chart can recompute live as
    # the viewer filters by category/manager/brand — this payload just ships the raw per-brand
    # numbers once.
    brands = [build_brand(name, b) for name, b in sorted(D.BRANDS.items())]
    return {
        "period": D.PERIOD, "prior": D.PRIOR,
        "generated_at": datetime.datetime.now().strftime("%-d %b %Y, %H:%M"),
        "brands": brands,
    }

if __name__ == "__main__":
    payload = build()
    tpl_path = os.path.join(HERE, "template.html")
    out_path = os.path.join(HERE, "index.html")
    with open(tpl_path, "r", encoding="utf-8") as f:
        tpl = f.read()
    with open(LOGO_PATH, "rb") as f:
        logo_data_uri = "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")
    out = tpl.replace("/*__DASHBOARD_DATA__*/", json.dumps(payload, ensure_ascii=False))
    out = out.replace("__LOGO_DATA_URI__", logo_data_uri)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(out)
    # Second copy, public/index.html: what the Cloudflare Worker actually serves (see
    # ../wrangler.toml [assets] directory). Kept separate from the path above so the
    # existing monthly routine / Artifact-publish flow (which reads Live Dashboard/index.html)
    # is untouched — this folder holds nothing but what the live site should expose,
    # never template.html, build_dashboard.py or README.md.
    public_dir = os.path.join(HERE, "public")
    os.makedirs(public_dir, exist_ok=True)
    with open(os.path.join(public_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(out)
    print(f"index.html written — {len(payload['brands'])} brands, period {payload['period']}")
