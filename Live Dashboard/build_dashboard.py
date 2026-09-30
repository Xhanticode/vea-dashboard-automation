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
import sys, os, json, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
PIPELINE = os.path.join(os.path.dirname(HERE), "pipeline")
sys.path.insert(0, PIPELINE)
import data as D  # noqa: E402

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
    "VCom": "Xhanti",
    "Titan Secure USA": "Kashiefah", "Fortune 500 Legacy Lines": "Kashiefah",
    "Goats Window Cape Lob Ears": "Kashiefah", "Rivers End Farm": "Kashiefah",
    "London Bridge Finance": "Kashiefah", "Apex Underwriters": "Kashiefah",
    "VEA Capital Partners": "Kashiefah", "VEA Copper Empire": "Kashiefah",
    "VEA Stud Breeders": "Kashiefah", "VEA Destinations": "Kashiefah",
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

def num(x, d=0):
    return x if isinstance(x, (int, float)) else d

def build():
    brands = [build_brand(name, b) for name, b in sorted(D.BRANDS.items())]

    totals = {"spend_cur": 0.0, "spend_prior": 0.0, "results_cur": 0.0, "results_prior": 0.0,
              "li_impr_cur": 0, "li_impr_prior": 0, "li_foll_cur": 0, "li_gain_cur": 0,
              "li_gain_prior": 0, "ga4_sess_cur": 0, "ga4_sess_prior": 0, "ga4_users_cur": 0,
              "n_google": 0, "n_meta_ads": 0, "n_li_ads": 0, "n_li": 0, "n_ga4": 0, "n_mo": 0}

    spend_leaders, growth_leaders = [], []

    for br in brands:
        g, m, li, la, ga, mo = br["google"], br["meta"], br["li"], br["li_ads"], br["ga4"], br["mo"]
        sp_cur = sp_prior = res_cur = res_prior = 0.0
        if g:
            totals["n_google"] += 1
            sp_cur += num(g["cur"] and g["cur"]["cost"]); sp_prior += num(g["prior"] and g["prior"]["cost"])
            res_cur += num(g["cur"] and g["cur"]["allconv"]); res_prior += num(g["prior"] and g["prior"]["allconv"])
        if m:
            totals["n_meta_ads"] += 1
            sp_cur += num(m["cur"] and m["cur"]["spend"]); sp_prior += num(m["prior"] and m["prior"]["spend"])
            res_cur += num(m["cur"] and m["cur"]["leads"]); res_prior += num(m["prior"] and m["prior"]["leads"])
        if la:
            totals["n_li_ads"] += 1
            sp_cur += num(la["cur"] and la["cur"]["spend"]); sp_prior += num(la["prior"] and la["prior"]["spend"])
            res_cur += num(la["cur"] and la["cur"]["conv"]); res_prior += num(la["prior"] and la["prior"]["conv"])
        if li:
            totals["n_li"] += 1
            totals["li_impr_cur"] += num(li["cur"] and li["cur"]["imp"])
            totals["li_impr_prior"] += num(li["prior"] and li["prior"]["imp"])
            totals["li_foll_cur"] += num(li["cur"] and li["cur"]["foll"])
            totals["li_gain_cur"] += num(li["cur"] and li["cur"]["gain"])
            totals["li_gain_prior"] += num(li["prior"] and li["prior"]["gain"])
            growth_leaders.append((br["key"], num(li["cur"] and li["cur"]["gain"])))
        if ga:
            totals["n_ga4"] += 1
            totals["ga4_sess_cur"] += num(ga["cur"] and ga["cur"]["sess"])
            totals["ga4_sess_prior"] += num(ga["prior"] and ga["prior"]["sess"])
            totals["ga4_users_cur"] += num(ga["cur"] and ga["cur"]["users"])
        if mo:
            totals["n_mo"] += 1

        totals["spend_cur"] += sp_cur; totals["spend_prior"] += sp_prior
        totals["results_cur"] += res_cur; totals["results_prior"] += res_prior
        if sp_cur > 0:
            spend_leaders.append((br["key"], sp_cur))

    spend_leaders.sort(key=lambda t: -t[1]); growth_leaders.sort(key=lambda t: -t[1])

    return {
        "period": D.PERIOD, "prior": D.PRIOR,
        "generated_at": datetime.datetime.now().strftime("%-d %b %Y, %H:%M"),
        "brands": brands, "totals": totals,
        "spend_leaders": spend_leaders[:8], "growth_leaders": growth_leaders[:8],
    }

if __name__ == "__main__":
    payload = build()
    tpl_path = os.path.join(HERE, "template.html")
    out_path = os.path.join(HERE, "index.html")
    with open(tpl_path, "r", encoding="utf-8") as f:
        tpl = f.read()
    out = tpl.replace("/*__DASHBOARD_DATA__*/", json.dumps(payload, ensure_ascii=False))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"index.html written — {len(payload['brands'])} brands, period {payload['period']}")
