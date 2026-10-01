# -*- coding: utf-8 -*-
"""
VEA reporting — data assembler.
Stitches the native Google Sheet tabs (GA4, MetaOrganic, MetaOrganicBranches,
GoogleAds) + Windsor LinkedIn organic + Meta/LinkedIn ads into pipeline/data.py
(the BRANDS dict the build_* scripts read).

The Sheet CSVs and Windsor pulls are captured as blobs below (refreshed each run
from live sources). Follower totals from Windsor are a live snapshot, so prior-
month followers are derived as current - (current-month organic gain), matching
the established report method. Run: python3 build_data.py  ->  writes data.py

Internal slot keys stay "jul" (=current month) / "jun" (=prior month) so the
build_* scripts are month-agnostic; only the month constants + blobs change.
"""
import csv, io, json

PERIOD = "September 2026"; PRIOR = "August 2026"
MCUR = "2026-09"; MPRIOR = "2026-08"

# ---- Windsor account_name -> report brand key ----
LI_NAME_TO_BRAND = {
    "Titan Secure": "Titan Secure SA",
    "Titan Technologies": "Titan Technologies",
    "Titan Secure USA": "Titan Secure USA",
    "RENEXH": "Renexh",
    "VEA Legacy Aviation": "VEA Legacy Aviation",
    "VEA Road Maintenance and Civils": "VEA Road Maintenance & Civils",
    "VEA Water": "VEA Water",
    "VEA Telecoms": "VEA Telecoms",
    "Vea Highways": "VEA Highways",
    "VEA Energy": "VEA Energy",
    "VEA Facilities Management": "VEA Facilities Management",
    "VEA Connect": "VEA Connect",
    "VCom": "VCom",
    "Vea Group Limited": "VEA Group UK",
    "VEA Stud Breeders": "VEA Stud Breeders",
    "VEA Foods": "VEA Foods",
    "London Bridge Finance": "London Bridge Finance",
    "Apex Underwriters": "Apex Underwriters",
    "VEA Copper Empire": "VEA Copper Empire",
    "Indlela Road Construction SA": "Indlela Road Construction SA",
    "VEA Capital Partners": "VEA Capital Partners",
    "Kwindlela Construction": "Kwindlela Construction",
    "Goats Window Fortune 500 Legacy Lines": "Fortune 500 Legacy Lines",
    "VEA Destinations": "VEA Destinations",
    "VEA Group": "VEA Group",  # holding-company (overall) — its OWN group-level report; distinct from "VEA Group UK" (Vea Group Limited)
}
EXCLUDE_LI = set()  # "VEA Group" (overall holding co) is now reported as its own group-level brand

# ================= RAW SOURCE BLOBS (refresh each run) =================
# LinkedIn organic — CURRENT month (September 2026), live Windsor pull.
LI_JUL = r'''{"result":[{"account_name":"VEA Road Maintenance and Civils","account_analytics_impression_count":9580,"account_analytics_click_count":793,"account_analytics_total_engagements":1039,"account_analytics_like_count":235,"followers_gain_organic":239},{"account_name":"Apex Underwriters","account_analytics_impression_count":5092,"account_analytics_click_count":205,"account_analytics_total_engagements":541,"account_analytics_like_count":334,"followers_gain_organic":19},{"account_name":"VEA Stud Breeders","account_analytics_impression_count":71,"account_analytics_click_count":0,"account_analytics_total_engagements":11,"account_analytics_like_count":11,"followers_gain_organic":0},{"account_name":"Indlela Road Construction SA","account_analytics_impression_count":3348,"account_analytics_click_count":116,"account_analytics_total_engagements":267,"account_analytics_like_count":151,"followers_gain_organic":104},{"account_name":"VEA Connect","account_analytics_impression_count":788,"account_analytics_click_count":18,"account_analytics_total_engagements":67,"account_analytics_like_count":48,"followers_gain_organic":15},{"account_name":"Titan Secure USA","account_analytics_impression_count":1276,"account_analytics_click_count":24,"account_analytics_total_engagements":116,"account_analytics_like_count":88,"followers_gain_organic":11},{"account_name":"VEA Energy","account_analytics_impression_count":78,"account_analytics_click_count":12,"account_analytics_total_engagements":12,"account_analytics_like_count":0,"followers_gain_organic":3},{"account_name":"Vea Group Limited","account_analytics_impression_count":1787,"account_analytics_click_count":54,"account_analytics_total_engagements":65,"account_analytics_like_count":9,"followers_gain_organic":20},{"account_name":"VEA Foods","account_analytics_impression_count":1294,"account_analytics_click_count":205,"account_analytics_total_engagements":310,"account_analytics_like_count":105,"followers_gain_organic":27},{"account_name":"RENEXH","account_analytics_impression_count":1050,"account_analytics_click_count":36,"account_analytics_total_engagements":102,"account_analytics_like_count":65,"followers_gain_organic":10},{"account_name":"Vea Highways","account_analytics_impression_count":13,"account_analytics_click_count":0,"account_analytics_total_engagements":0,"account_analytics_like_count":0,"followers_gain_organic":0},{"account_name":"VEA Telecoms","account_analytics_impression_count":3234,"account_analytics_click_count":106,"account_analytics_total_engagements":121,"account_analytics_like_count":12,"followers_gain_organic":50},{"account_name":"London Bridge Finance","account_analytics_impression_count":599,"account_analytics_click_count":74,"account_analytics_total_engagements":157,"account_analytics_like_count":83,"followers_gain_organic":2},{"account_name":"Goats Window Fortune 500 Legacy Lines","account_analytics_impression_count":1114,"account_analytics_click_count":29,"account_analytics_total_engagements":93,"account_analytics_like_count":63,"followers_gain_organic":3},{"account_name":"VEA Copper Empire","account_analytics_impression_count":1100,"account_analytics_click_count":623,"account_analytics_total_engagements":664,"account_analytics_like_count":41,"followers_gain_organic":59},{"account_name":"VEA Water","account_analytics_impression_count":1120,"account_analytics_click_count":24,"account_analytics_total_engagements":30,"account_analytics_like_count":4,"followers_gain_organic":14},{"account_name":"Titan Technologies","account_analytics_impression_count":574,"account_analytics_click_count":90,"account_analytics_total_engagements":154,"account_analytics_like_count":64,"followers_gain_organic":6},{"account_name":"Titan Secure","account_analytics_impression_count":2869,"account_analytics_click_count":762,"account_analytics_total_engagements":917,"account_analytics_like_count":156,"followers_gain_organic":22},{"account_name":"VCom","account_analytics_impression_count":1806,"account_analytics_click_count":266,"account_analytics_total_engagements":359,"account_analytics_like_count":92,"followers_gain_organic":13},{"account_name":"VEA Destinations","account_analytics_impression_count":0,"account_analytics_click_count":0,"account_analytics_total_engagements":0,"account_analytics_like_count":0,"followers_gain_organic":1},{"account_name":"Kwindlela Construction","account_analytics_impression_count":1831,"account_analytics_click_count":44,"account_analytics_total_engagements":104,"account_analytics_like_count":59,"followers_gain_organic":108},{"account_name":"VEA Facilities Management","account_analytics_impression_count":73,"account_analytics_click_count":0,"account_analytics_total_engagements":0,"account_analytics_like_count":0,"followers_gain_organic":0},{"account_name":"VEA Legacy Aviation","account_analytics_impression_count":1810,"account_analytics_click_count":35,"account_analytics_total_engagements":242,"account_analytics_like_count":207,"followers_gain_organic":10},{"account_name":"VEA Capital Partners","account_analytics_impression_count":9310,"account_analytics_click_count":616,"account_analytics_total_engagements":964,"account_analytics_like_count":343,"followers_gain_organic":134},{"account_name":"VEA Group","account_analytics_impression_count":18808,"account_analytics_click_count":736,"account_analytics_total_engagements":1639,"account_analytics_like_count":898,"followers_gain_organic":204}]}'''
# LinkedIn organic — PRIOR month (August 2026).
LI_JUN = r'''{"result":[{"account_name":"VEA Road Maintenance and Civils","account_analytics_impression_count":10748,"account_analytics_click_count":2956,"account_analytics_total_engagements":3533,"account_analytics_like_count":572,"followers_gain_organic":513},{"account_name":"Apex Underwriters","account_analytics_impression_count":3678,"account_analytics_click_count":184,"account_analytics_total_engagements":428,"account_analytics_like_count":236,"followers_gain_organic":25},{"account_name":"VEA Foods","account_analytics_impression_count":1292,"account_analytics_click_count":25,"account_analytics_total_engagements":235,"account_analytics_like_count":210,"followers_gain_organic":22},{"account_name":"London Bridge Finance","account_analytics_impression_count":1223,"account_analytics_click_count":60,"account_analytics_total_engagements":188,"account_analytics_like_count":128,"followers_gain_organic":5},{"account_name":"Goats Window Fortune 500 Legacy Lines","account_analytics_impression_count":729,"account_analytics_click_count":15,"account_analytics_total_engagements":77,"account_analytics_like_count":62,"followers_gain_organic":9},{"account_name":"Indlela Road Construction SA","account_analytics_impression_count":3191,"account_analytics_click_count":131,"account_analytics_total_engagements":327,"account_analytics_like_count":195,"followers_gain_organic":66},{"account_name":"VEA Telecoms","account_analytics_impression_count":1876,"account_analytics_click_count":65,"account_analytics_total_engagements":114,"account_analytics_like_count":47,"followers_gain_organic":70},{"account_name":"RENEXH","account_analytics_impression_count":2051,"account_analytics_click_count":65,"account_analytics_total_engagements":332,"account_analytics_like_count":266,"followers_gain_organic":5},{"account_name":"VEA Stud Breeders","account_analytics_impression_count":429,"account_analytics_click_count":5,"account_analytics_total_engagements":29,"account_analytics_like_count":24,"followers_gain_organic":11},{"account_name":"Titan Secure USA","account_analytics_impression_count":1111,"account_analytics_click_count":25,"account_analytics_total_engagements":117,"account_analytics_like_count":92,"followers_gain_organic":5},{"account_name":"VEA Connect","account_analytics_impression_count":2307,"account_analytics_click_count":72,"account_analytics_total_engagements":191,"account_analytics_like_count":117,"followers_gain_organic":21},{"account_name":"VEA Energy","account_analytics_impression_count":786,"account_analytics_click_count":46,"account_analytics_total_engagements":64,"account_analytics_like_count":18,"followers_gain_organic":13},{"account_name":"Vea Highways","account_analytics_impression_count":440,"account_analytics_click_count":10,"account_analytics_total_engagements":26,"account_analytics_like_count":16,"followers_gain_organic":4},{"account_name":"Vea Group Limited","account_analytics_impression_count":531,"account_analytics_click_count":18,"account_analytics_total_engagements":28,"account_analytics_like_count":9,"followers_gain_organic":8},{"account_name":"Titan Technologies","account_analytics_impression_count":455,"account_analytics_click_count":11,"account_analytics_total_engagements":71,"account_analytics_like_count":60,"followers_gain_organic":5},{"account_name":"VEA Copper Empire","account_analytics_impression_count":753,"account_analytics_click_count":23,"account_analytics_total_engagements":122,"account_analytics_like_count":99,"followers_gain_organic":14},{"account_name":"VCom","account_analytics_impression_count":1749,"account_analytics_click_count":53,"account_analytics_total_engagements":209,"account_analytics_like_count":156,"followers_gain_organic":15},{"account_name":"VEA Water","account_analytics_impression_count":308,"account_analytics_click_count":21,"account_analytics_total_engagements":26,"account_analytics_like_count":5,"followers_gain_organic":1},{"account_name":"Titan Secure","account_analytics_impression_count":2713,"account_analytics_click_count":85,"account_analytics_total_engagements":235,"account_analytics_like_count":149,"followers_gain_organic":19},{"account_name":"VEA Facilities Management","account_analytics_impression_count":307,"account_analytics_click_count":12,"account_analytics_total_engagements":20,"account_analytics_like_count":7,"followers_gain_organic":6},{"account_name":"VEA Destinations","account_analytics_impression_count":0,"account_analytics_click_count":0,"account_analytics_total_engagements":0,"account_analytics_like_count":0,"followers_gain_organic":5},{"account_name":"VEA Legacy Aviation","account_analytics_impression_count":1537,"account_analytics_click_count":89,"account_analytics_total_engagements":239,"account_analytics_like_count":148,"followers_gain_organic":25},{"account_name":"Kwindlela Construction","account_analytics_impression_count":1573,"account_analytics_click_count":39,"account_analytics_total_engagements":113,"account_analytics_like_count":71,"followers_gain_organic":28},{"account_name":"VEA Group","account_analytics_impression_count":21445,"account_analytics_click_count":2684,"account_analytics_total_engagements":3887,"account_analytics_like_count":1203,"followers_gain_organic":688},{"account_name":"VEA Capital Partners","account_analytics_impression_count":4696,"account_analytics_click_count":759,"account_analytics_total_engagements":1110,"account_analytics_like_count":347,"followers_gain_organic":41}]}'''
# LinkedIn followers — CURRENT (September) live snapshot.
LI_FOLL = r'''{"result":[{"account_name":"VEA Road Maintenance and Civils","organization_follower_count":4525},{"account_name":"Goats Window Fortune 500 Legacy Lines","organization_follower_count":91},{"account_name":"Vea Group Limited","organization_follower_count":152},{"account_name":"VEA Stud Breeders","organization_follower_count":39},{"account_name":"Indlela Road Construction SA","organization_follower_count":2113},{"account_name":"VEA Connect","organization_follower_count":661},{"account_name":"Apex Underwriters","organization_follower_count":144},{"account_name":"VEA Telecoms","organization_follower_count":5038},{"account_name":"VEA Destinations","organization_follower_count":16},{"account_name":"VCom","organization_follower_count":244},{"account_name":"London Bridge Finance","organization_follower_count":73},{"account_name":"Titan Secure USA","organization_follower_count":142},{"account_name":"VEA Foods","organization_follower_count":424},{"account_name":"RENEXH","organization_follower_count":1413},{"account_name":"Vea Highways","organization_follower_count":32},{"account_name":"VEA Energy","organization_follower_count":22},{"account_name":"VEA Facilities Management","organization_follower_count":159},{"account_name":"VEA Group","organization_follower_count":18671},{"account_name":"VEA Legacy Aviation","organization_follower_count":403},{"account_name":"Titan Technologies","organization_follower_count":19},{"account_name":"VEA Water","organization_follower_count":87},{"account_name":"Titan Secure","organization_follower_count":3208},{"account_name":"Kwindlela Construction","organization_follower_count":1573},{"account_name":"VEA Copper Empire","organization_follower_count":97},{"account_name":"VEA Capital Partners","organization_follower_count":1502}]}'''

# NOTE (refresh of 1 Oct 2026 — September period). The reporting Sheet is only PARTLY
# refreshed this month, so the four Sheet-sourced blobs below are NOT all live:
#   * GADS_CSV  -> REFRESHED LIVE. The GoogleAds tab ran today (PulledAt 10/1/2026) and
#     carries 2026-09 + 2026-08. Note its August figures moved slightly vs last month's
#     blob (Titan conversions 539.28 -> 549.92, cost 90742.07 -> 90742.14, value
#     26964.01 -> 27496.08): normal Google Ads conversion backfill, not an error.
#   * GA4_CSV, META_CSV, BRANCH_CSV -> CARRIED FORWARD UNCHANGED (still 2026-08/2026-07).
#     Their upstream Apps Scripts did NOT run for September: the GA4 tab still reads
#     PulledAt 9/7/2026 and MetaOrganic/MetaOrganicBranches PulledAt 9/11/2026, and the
#     tabs contain no 2026-09 row at all (verified against the full tab contents, not a
#     sample). The Drive MCP connector itself worked fine — this is an upstream export
#     failure, not an access problem.
#     Because MCUR is now 2026-09 and these blobs hold 2026-08/2026-07, load_ga4(),
#     load_mo() and load_branches() match nothing and GA4 + Meta-organic render as
#     "not active" for September across the portfolio. That is deliberate: the blobs are
#     left untouched rather than relabelled, so August figures are never presented as
#     September ones. FIX = re-run GA4_MonthlyExport.gs and MetaOrganic_MonthlyExport.gs
#     (they should run 07:00 on the 1st), then re-run this refresh; GA4 and Meta organic
#     will repopulate with no other change needed.
#   * SESSIONS_2026 could not be extended with September for the same reason — Titan
#     Secure SA's monthly sessions come from the stale GA4 tab. It still ends at Aug.
# Still open from last run: the Sheet writes IGInteractions as a DATE (a Sheets serial,
# epoch 1899-12-30) in MetaOrganic/MetaOrganicBranches — worth fixing in the Apps Script
# so the column is a plain number. Also still true: direct HTTPS to docs.google.com is
# egress-blocked in this sandbox; the Google Drive MCP connector is the working path.
GA4_CSV = r'''Brand,PropertyId,Month,Sessions,ActiveUsers,PageViews,EngagedSessions,KeyEvents,AvgEngagementTime,PulledAt
Titan Secure SA,388037254,2026-08,8648,7033,11967,4987,137,37.36,9/4/2026
Titan Secure SA,388037254,2026-07,8991,7423,12410,5010,200,38.07,9/4/2026
Renexh,542631455,2026-08,1185,1074,1876,532,32,24.33,9/4/2026
Renexh,542631455,2026-07,2423,2273,3101,971,4,19.25,9/4/2026
VEA Legacy Aviation,507538637,2026-08,818,733,2000,479,0,39.89,9/4/2026
VEA Legacy Aviation,507538637,2026-07,1766,1599,4675,1055,0,40.35,9/4/2026
VEA Telecoms,467142834,2026-08,370,280,605,196,0,20.02,9/4/2026
VEA Telecoms,467142834,2026-07,395,313,684,218,0,21.8,9/4/2026
VEA Highways,548228527,2026-08,19,17,20,5,0,5,9/4/2026
VEA Highways,548228527,2026-07,0,0,0,0,0,0,9/4/2026
VEA Facilities Management,548233179,2026-08,0,0,0,0,0,0,9/4/2026
VEA Facilities Management,548233179,2026-07,0,0,0,0,0,0,9/4/2026
VCom,544646888,2026-08,187,159,275,70,0,18.58,9/4/2026
VCom,544646888,2026-07,96,63,175,46,0,18.44,9/4/2026
VEA Connect,387781134,2026-08,448,357,832,264,0,30.48,9/4/2026
VEA Connect,387781134,2026-07,319,255,580,173,0,23.86,9/4/2026
VEA Group UK,548456065,2026-08,213,170,250,91,0,15.26,9/4/2026
VEA Group UK,548456065,2026-07,0,0,0,0,0,0,9/4/2026
Titan Secure USA,486524443,2026-08,706,597,943,237,0,20.89,9/4/2026
Titan Secure USA,486524443,2026-07,734,627,1036,191,1,18.26,9/4/2026
VEA Road Maintenance & Civils,418639222,2026-08,2478,2060,3867,915,0,23.44,9/4/2026
VEA Road Maintenance & Civils,418639222,2026-07,5885,3952,11979,2545,0,75.88,9/4/2026
VEA Stud Breeders,488335801,2026-08,941,826,1307,254,0,24.14,9/4/2026
VEA Stud Breeders,488335801,2026-07,147,121,245,65,0,25.48,9/4/2026
VEA Foods,444988448,2026-08,379,295,900,251,87,59.03,9/4/2026
VEA Foods,444988448,2026-07,779,615,1962,532,140,59.16,9/4/2026
London Bridge Finance,489276955,2026-08,225,138,477,107,0,23.18,9/4/2026
London Bridge Finance,489276955,2026-07,254,180,483,117,0,28.92,9/4/2026
Apex Underwriters,534415492,2026-08,358,268,843,217,0,44.53,9/4/2026
Apex Underwriters,534415492,2026-07,416,317,741,241,0,43.69,9/4/2026
VEA Copper Empire,514527355,2026-08,65,48,71,39,0,16.4,9/4/2026
VEA Copper Empire,514527355,2026-07,43,36,49,20,0,16.81,9/4/2026
Indlela Road Construction SA,515661109,2026-08,185,136,338,88,0,28.06,9/4/2026
Indlela Road Construction SA,515661109,2026-07,3286,2576,4258,681,0,5.7,9/4/2026
VEA Capital Partners,495047217,2026-08,501,380,819,235,0,31.97,9/4/2026
VEA Capital Partners,495047217,2026-07,549,420,1062,310,0,45.83,9/4/2026
Comfy Foods,508265588,2026-08,1511,1226,4475,1071,0,80.19,9/4/2026
Comfy Foods,508265588,2026-07,749,601,843,364,0,23.89,9/4/2026
Fortune 500 Legacy Lines,501030410,2026-08,192,103,843,111,0,85.51,9/4/2026
Fortune 500 Legacy Lines,501030410,2026-07,105,69,351,61,0,50.16,9/4/2026
Rivers End Farm,538139408,2026-08,11652,10057,16381,5040,0,9.93,9/4/2026
Rivers End Farm,538139408,2026-07,10913,9984,14319,3184,0,9.07,9/4/2026'''
META_CSV = r'''Brand,PageId,Month,FBFollowers,FBFollowerGrowth,FBEngagements,IGFollowers,IGFollowerGrowth,IGReach,IGProfileViews,IGInteractions,PulledAt
Titan Technologies,101992676292845,2026-08,20428,142,32589,3290,,32804,405,883,9/4/2026
Titan Technologies,101992676292845,2026-07,20428,142,16312,3290,,56300,504,964,9/4/2026
Titan Secure USA,540916442444682,2026-08,30,3,28,92,,647,45,23,9/4/2026
Titan Secure USA,540916442444682,2026-07,30,1,19,92,,1543,53,23,9/4/2026
Renexh,113595458310512,2026-08,135,2,103,0,,0,0,0,9/4/2026
Renexh,113595458310512,2026-07,135,2,146,0,,0,0,0,9/4/2026
VEA Legacy Aviation,714752108398733,2026-08,381,3,41,727,,599,24,43,9/4/2026
VEA Legacy Aviation,714752108398733,2026-07,381,1,31,727,,540,35,48,9/4/2026
VEA Road Maintenance & Civils,126624873871800,2026-08,1090,38,20278,0,,0,0,0,9/4/2026
VEA Road Maintenance & Civils,126624873871800,2026-07,1090,49,22730,0,,0,0,0,9/4/2026
VEA Connect,128669090127596,2026-08,116,0,21,9,,317,4,0,9/4/2026
VEA Connect,128669090127596,2026-07,116,4,26,9,,576,3,2,9/4/2026
VEA Foods,216890831498318,2026-08,271,5,100,99,,486,18,9,9/4/2026
VEA Foods,216890831498318,2026-07,271,3,91,99,,349,11,13,9/4/2026
VEA Stud Breeders,278305552031375,2026-08,4522,121,12901,686,,3751,117,110,9/4/2026
VEA Stud Breeders,278305552031375,2026-07,4522,210,28195,686,,18895,272,287,9/4/2026
Kwindlela Construction,1130079923522366,2026-08,320,186,8516,0,,0,0,0,9/4/2026
Kwindlela Construction,1130079923522366,2026-07,320,88,8615,0,,0,0,0,9/4/2026
Food Stack,1144875595384433,2026-08,88,6,47,3,,13,15,1,9/4/2026
Food Stack,1144875595384433,2026-07,88,86,3032,3,,1483,23,30,9/4/2026
Fortune 500 Legacy Lines,682256514979632,2026-08,1874,20,362,1437,,1127,123,116,9/4/2026
Fortune 500 Legacy Lines,682256514979632,2026-07,1874,57,1709,1437,,2627,169,417,9/4/2026
Rivers End Farm,147638258430510,2026-08,6526,46,16678,6731,,30042,1567,343,9/4/2026
Rivers End Farm,147638258430510,2026-07,6526,23,21740,6731,,12402,785,211,9/4/2026
VEA Capital Partners,1251291048064225,2026-08,1,1,0,29,,687,24,107,9/4/2026
VEA Capital Partners,1251291048064225,2026-07,1,0,0,29,,130,10,11,9/4/2026
London Bridge Finance,906294589241331,2026-08,18,0,7,0,,0,0,0,9/4/2026
London Bridge Finance,906294589241331,2026-07,18,4,596,0,,0,0,0,9/4/2026
Indlela Road Construction SA,1114470771758939,2026-08,314,83,3451,0,,0,0,0,9/4/2026
Indlela Road Construction SA,1114470771758939,2026-07,314,175,9731,0,,0,0,0,9/4/2026
Goats Window Cape Lob Ears,1100919169782319,2026-08,1,0,0,0,,0,0,0,9/4/2026
Goats Window Cape Lob Ears,1100919169782319,2026-07,1,1,0,0,,0,0,0,9/4/2026
VEA Group,446262695861388,2026-08,1777,23,975,300,,1240,58,184,9/4/2026
VEA Group,446262695861388,2026-07,1777,40,483,300,,1311,110,225,9/4/2026
Comfy Foods,(9 branches),2026-08,3966,163,1036,633,,7077,112,96,9/4/2026
Comfy Foods,(9 branches),2026-07,3966,114,3339,633,,9778,122,196,9/4/2026'''
BRANCH_CSV = r'''Brand,Branch,PageId,Month,FBFollowers,FBFollowerGrowth,FBEngagements,IGFollowers,IGFollowerGrowth,IGReach,IGProfileViews,IGInteractions,PulledAt
Comfy Foods,Comfy Foods SA,855812450946946,2026-08,27,1,1,2,,640,1,1,9/4/2026
Comfy Foods,Comfy Foods SA,855812450946946,2026-07,27,0,1,2,,283,1,2,9/4/2026
Comfy Foods,Comfy Foods Polokwane,644634372074971,2026-08,987,53,458,95,,1008,21,15,9/4/2026
Comfy Foods,Comfy Foods Polokwane,644634372074971,2026-07,987,33,1195,95,,2033,42,33,9/4/2026
Comfy Foods,Comfy Foods Karen Park,667464429794905,2026-08,215,2,0,18,,196,2,2,9/4/2026
Comfy Foods,Comfy Foods Karen Park,667464429794905,2026-07,215,1,0,18,,0,0,0,9/4/2026
Comfy Foods,Comfy Foods Edenvale,686427264554837,2026-08,801,40,164,44,,879,17,23,9/4/2026
Comfy Foods,Comfy Foods Edenvale,686427264554837,2026-07,801,28,581,44,,2316,13,45,9/4/2026
Comfy Foods,Comfy Foods Menlyn,708008235724736,2026-08,359,29,125,92,,775,31,14,9/4/2026
Comfy Foods,Comfy Foods Menlyn,708008235724736,2026-07,359,26,513,92,,1735,23,44,9/4/2026
Comfy Foods,Comfy Foods Nelspruit,717209474813062,2026-08,1155,24,98,215,,985,14,9,9/4/2026
Comfy Foods,Comfy Foods Nelspruit,717209474813062,2026-07,1155,7,368,215,,1039,13,30,9/4/2026
Comfy Foods,Comfy Foods Silverton,764121516780067,2026-08,216,7,76,36,,900,4,9,9/4/2026
Comfy Foods,Comfy Foods Silverton,764121516780067,2026-07,216,2,432,36,,1364,3,26,9/4/2026
Comfy Foods,Comfy Foods Waterkloof Ridge,889013350956975,2026-08,168,3,14,120,,951,20,7,9/4/2026
Comfy Foods,Comfy Foods Waterkloof Ridge,889013350956975,2026-07,168,7,154,120,,660,15,6,9/4/2026
Comfy Foods,Comfy Food Cycad,1071271809412283,2026-08,38,4,100,11,,743,2,16,9/4/2026
Comfy Foods,Comfy Food Cycad,1071271809412283,2026-07,38,10,95,11,,348,12,10,9/4/2026'''
GADS_CSV = r'''Brand,CustomerId,Month,Impressions,Clicks,Cost,Conversions,AllConversions,PhoneCalls,ConversionValue,PulledAt
Titan Secure SA,5552755474,2026-09,506965,9145,101161.56,629.09,8925.98,146,31454.72,10/1/2026
Titan Secure SA,5552755474,2026-08,513256,8380,90742.14,549.92,7940.71,127,27496.08,10/1/2026
Renexh,2095643472,2026-09,6354,701,41770.38,59,59,39,59,10/1/2026
Renexh,2095643472,2026-08,8563,811,20471.08,33,35,7,33,10/1/2026
VEA Legacy Aviation,3391826360,2026-09,0,0,0,0,0,0,0,10/1/2026
VEA Legacy Aviation,3391826360,2026-08,15300,702,6478.34,8,8,0,129.95,10/1/2026'''
# Meta ads (active brands only — id+name-only/empty pull = no delivery = omit) and
# LinkedIn ads. "jul" slot = September, "jun" slot = August.
META_ADS = {
    "Titan Secure SA": {
        "jul": {"imp":782142,"reach":266503,"clk":26109,"spend":46071.59,"leads":605,"linkclk":17647,"freq":2.935},
        "jun": {"imp":1055990,"reach":297313,"clk":33521,"spend":50574.73,"leads":771,"linkclk":21868,"freq":3.552}},
    "VEA Stud Breeders": {  # Meta ads STOPPED in September — zero delivery (the 1 lead is late attribution on Aug spend).
        "jul": {"imp":0,"reach":0,"clk":0,"spend":0.0,"leads":1,"linkclk":0,"freq":0.0},
        "jun": {"imp":222990,"reach":123008,"clk":14092,"spend":5998.73,"leads":340,"linkclk":4410,"freq":1.813}},
    "Kwindlela Construction": {
        "jul": {"imp":53200,"reach":32586,"clk":5196,"spend":1170.86,"leads":4,"linkclk":248,"freq":1.633},
        "jun": {"imp":105483,"reach":61160,"clk":6214,"spend":1646.53,"leads":7,"linkclk":791,"freq":1.725}},
    "Indlela Road Construction SA": {  # Meta engagement/boost ads (leads "Not available" — mixed objectives)
        "jul": {"imp":87803,"reach":57544,"clk":3266,"spend":1398.44,"leads":0,"linkclk":149,"freq":1.526},
        "jun": {"imp":69693,"reach":35108,"clk":2184,"spend":1903.11,"leads":0,"linkclk":145,"freq":1.985}},
    "VEA Road Maintenance & Civils": {  # boosted posts via the "Craig Kimu" account (1360143712184972); ENGAGEMENT objective — leads ~0
        "jul": {"imp":568879,"reach":209038,"clk":11583,"spend":2204.79,"leads":0,"linkclk":3135,"freq":2.721},
        "jun": {"imp":556713,"reach":217994,"clk":18868,"spend":3129.14,"leads":0,"linkclk":2393,"freq":2.554}},
    "Rivers End Farm": {
        "jul": {"imp":644912,"reach":319332,"clk":38296,"spend":10918.93,"leads":54,"linkclk":33904,"freq":2.020},
        "jun": {"imp":431027,"reach":204074,"clk":18356,"spend":7923.77,"leads":341,"linkclk":11877,"freq":2.112}},
    # Comfy Foods paid = account 2345154559250132 "Comfy Foods South Africa" (the only Comfy account with
    # delivery; Menlyn/Cycad/Silverton returned empty both months). Spend ramped hard in September.
    "Comfy Foods": {
        "jul": {"imp":1204776,"reach":647083,"clk":16900,"spend":17454.39,"leads":2,"linkclk":2634,"freq":1.862},
        "jun": {"imp":7326,"reach":5498,"clk":135,"spend":237.01,"leads":0,"linkclk":10,"freq":1.332}},
}
LI_ADS = {
    "VEA Legacy Aviation": {  # all but wound down in September (R287 vs R10.4k in August)
        "jul": {"imp":1252,"clk":25,"spend":287.31,"conv":0,"likes":5},
        "jun": {"imp":169434,"clk":2062,"spend":10362.63,"conv":0,"likes":201}},
    "VEA Road Maintenance & Civils": {
        "jul": {"imp":283502,"clk":4003,"spend":10000.00,"conv":339,"likes":50},
        "jun": {"imp":537798,"clk":3685,"spend":9955.61,"conv":64,"likes":99}},
    "Indlela Road Construction SA": {
        "jul": {"imp":158012,"clk":3967,"spend":6000.00,"conv":0,"likes":130},
        "jun": {"imp":77673,"clk":1873,"spend":3999.96,"conv":0,"likes":83}},
    "Kwindlela Construction": {
        "jul": {"imp":170087,"clk":3272,"spend":6000.00,"conv":0,"likes":110},
        "jun": {"imp":159267,"clk":131,"spend":3999.06,"conv":0,"likes":0}},
    "Renexh": {  # BACK on LinkedIn ads in September (acct 516116258) — no August delivery, so the prior slot is zeroed.
        "jul": {"imp":25947,"clk":114,"spend":4946.92,"conv":0,"likes":8},
        "jun": {"imp":0,"clk":0,"spend":0.0,"conv":0,"likes":0}},
    # VEA Stud Breeders ran LinkedIn ads in August but had no September delivery -> not active this month.
}
# Titan Secure SA year-to-date sessions. APPEND each new month; never replace.
# September is absent because the GA4 tab did not refresh this run (see NOTE above).
SESSIONS_2026 = {
    "Titan Secure SA": [("Jan",7180),("Feb",6754),("Mar",4942),("Apr",24636),("May",6462),("Jun",8830),("Jul",8991),("Aug",8648)],
}
GADS_NAMEMAP = {"Titan Secure SA","VEA Legacy Aviation","Renexh"}

# ================= PARSERS =================
def _int(v):
    try: return int(round(float(v)))
    except: return 0
def _float(v):
    try: return float(v)
    except: return 0.0

def load_li():
    J = {r["account_name"]: r for r in json.loads(LI_JUL)["result"]}
    N = {r["account_name"]: r for r in json.loads(LI_JUN)["result"]}
    F = {r["account_name"]: r["organization_follower_count"] for r in json.loads(LI_FOLL)["result"]}
    out = {}
    for name in set(list(J)+list(N)):
        if name in EXCLUDE_LI: continue
        brand = LI_NAME_TO_BRAND.get(name)
        if not brand: continue
        j = J.get(name, {}); n = N.get(name, {})
        cur_foll = _int(F.get(name, 0))
        jgain = _int(j.get("followers_gain_organic", 0))
        ngain = _int(n.get("followers_gain_organic", 0))
        out[brand] = {
            "jul": {"imp":_int(j.get("account_analytics_impression_count")),"clk":_int(j.get("account_analytics_click_count")),
                    "eng":_int(j.get("account_analytics_total_engagements")),"likes":_int(j.get("account_analytics_like_count")),
                    "foll":cur_foll,"gain":jgain},
            "jun": {"imp":_int(n.get("account_analytics_impression_count")),"clk":_int(n.get("account_analytics_click_count")),
                    "eng":_int(n.get("account_analytics_total_engagements")),"likes":_int(n.get("account_analytics_like_count")),
                    "foll":max(cur_foll-jgain,0),"gain":ngain},
        }
    return out

def _rows(csv_text):
    return list(csv.DictReader(io.StringIO(csv_text.strip())))

def load_ga4():
    out = {}
    for row in _rows(GA4_CSV):
        key = "jul" if row["Month"]==MCUR else ("jun" if row["Month"]==MPRIOR else None)
        if not key: continue
        # "dur" now = avg engagement time per session (new AvgEngagementTime column); fall back to the
        # old AvgSessionDuration column for un-refreshed data.
        dur = row.get("AvgEngagementTime")
        if dur in (None, ""): dur = row.get("AvgSessionDuration", 0)
        out.setdefault(row["Brand"], {})[key] = {
            "sess":_int(row["Sessions"]),"users":_int(row["ActiveUsers"]),"pv":_int(row["PageViews"]),
            "eng":_int(row["EngagedSessions"]),"conv":_int(row["KeyEvents"]),"dur":_float(dur)}
    return out

def load_mo():
    out = {}
    for row in _rows(META_CSV):
        key = "jul" if row["Month"]==MCUR else ("jun" if row["Month"]==MPRIOR else None)
        if not key: continue
        rec = {
            "fb_foll":_int(row["FBFollowers"]),"fb_gain":_int(row["FBFollowerGrowth"]),"fb_eng":_int(row["FBEngagements"]),
            "ig_foll":_int(row["IGFollowers"]),"ig_reach":_int(row["IGReach"]),"ig_views":_int(row["IGProfileViews"]),
            "ig_int":_int(row["IGInteractions"])}
        # IGFollowerGrowth (from MetaOrganic snapshot differencing) — present + non-blank only from the
        # 2nd month of snapshots onward; blank/absent for the first month (no prior snapshot to diff).
        if row.get("IGFollowerGrowth") not in (None, ""): rec["ig_gain"]=_int(row["IGFollowerGrowth"])
        out.setdefault(row["Brand"], {})[key] = rec
    # Follower totals from Graph are a CURRENT snapshot written into BOTH months, so the raw prior
    # month equals current (0% MoM). Derive the prior-month total from the current total minus the
    # current month's net new followers (same method used for LinkedIn) so MoM movement shows.
    for brand, d in out.items():
        if "jul" in d and "jun" in d:
            d["jun"]["fb_foll"] = max(d["jul"]["fb_foll"] - d["jul"].get("fb_gain",0), 0)
            if d["jul"].get("ig_gain"):
                d["jun"]["ig_foll"] = max(d["jul"]["ig_foll"] - d["jul"]["ig_gain"], 0)
    return out

def load_branches():
    out = {}
    for row in _rows(BRANCH_CSV):
        if row["Month"]!=MCUR: continue
        out.setdefault(row["Brand"], []).append(
            {"name":row["Branch"],"fb_foll":_int(row["FBFollowers"]),"fb_eng":_int(row["FBEngagements"])})
    return out

def load_google():
    out = {}
    for row in _rows(GADS_CSV):
        if row["Brand"] not in GADS_NAMEMAP: continue
        key = "jul" if row["Month"]==MCUR else ("jun" if row["Month"]==MPRIOR else None)
        if not key: continue
        out.setdefault(row["Brand"], {})[key] = {
            "imp":_int(row["Impressions"]),"clk":_int(row["Clicks"]),"cost":_float(row["Cost"]),
            "conv":_float(row["Conversions"]),"allconv":_float(row["AllConversions"]),
            "calls":_int(row["PhoneCalls"]),"cval":_float(row["ConversionValue"])}
    return out

# ================= ASSEMBLE =================
def assemble():
    li = load_li(); ga4 = load_ga4(); mo = load_mo(); br = load_branches(); goog = load_google()
    brands = set(li) | set(ga4) | set(mo) | set(goog) | set(META_ADS) | {"Comfy Foods","Food Stack","Rivers End Farm"}
    B = {}
    for name in sorted(brands):
        B[name] = {
            "google": goog.get(name),
            "meta":   META_ADS.get(name),
            "li":     li.get(name),
            "ga4":    ga4.get(name),
            "mo":     mo.get(name),
            "li_ads": LI_ADS.get(name),
            "mo_branches": br.get(name),
            "sessions_2026": SESSIONS_2026.get(name),
        }
    return B

def write_data_py(B, path="data.py"):
    with open(path, "w") as f:
        f.write("# -*- coding: utf-8 -*-\n")
        f.write("# AUTO-GENERATED by build_data.py — do not hand-edit.\n")
        f.write(f'PERIOD = "{PERIOD}"\nPRIOR = "{PRIOR}"\n\n')
        f.write("BRANDS = ")
        f.write(json.dumps(B, indent=1, ensure_ascii=False).replace("null","None"))
        f.write("\n\ndef pct(new, old):\n")
        f.write("    if old in (0, None) or new is None:\n        return None\n")
        f.write("    return (new - old) / old * 100.0\n")

if __name__ == "__main__":
    B = assemble()
    write_data_py(B)
    print(f"data.py written: {len(B)} brands -> {sorted(B)}")
