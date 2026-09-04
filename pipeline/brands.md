# VEA reporting — brand × channel × account-ID matrix (22 brands)

_Last updated: 28 Aug 2026. Scope expanded to ALL 22 Windsor `linkedin_organic` brands. Deadline: finalise by Mon 31 Aug._

Legend: **Sheet** = native Google Sheet (`1ZuYs4…`, tabs GoogleAds/GA4/MetaOrganic); **MCP** = native Meta Ads connector; **Windsor** = Windsor.ai. Blank = not run → "not active". `?` = confirm/pending.

| # | Brand | LinkedIn organic (Windsor) | LinkedIn ads | Google Ads | GA4 property | Meta ads / FB page |
|---|---|---|---|---|---|---|
| 1 | **Titan Secure** | 94843713 | — | 555-275-5474 | 388037254 | ads 772402251300985 · FB → reports under Titan Technologies (shared page) |
| 2 | **Titan Technologies** | 128174007 | — | — | _? (540598368 Titan Track?)_ | FB 101992676292845 (shared "Titan Technologies" page) |
| 3 | **Titan Secure USA** | 106595214 | — | — | 486524443 | — |
| 4 | **Renexh** | 90830706 | 516116258 | 209-564-3472 | 542631455 | FB 113595458310512 |
| 5 | **VEA Legacy Aviation** | 109126154 | 518548197 | 339-182-6360 | 507538637 | FB 714752108398733 |
| 6 | **VEA Road Maintenance & Civils** | 100060557 | 518533032 | — | 418639222 (Vea Road) | ads 1589022269009209 (no delivery) · FB 126624873871800 |
| 7 | **VEA Water** _(was labelled "VEA Civils" 109866971)_ | 109866971 | — | — | _? none found_ | — |
| 8 | **VEA Telecoms** | 73979780 | — | — | 467142834 | — |
| 9 | **VEA Highways** | 110076959 | — | — | 548228527 | — |
| 10 | **VEA Energy** | 136663899 | — | — | _none — LinkedIn-only_ | — |
| 11 | **VEA Facilities Management** | 110636083 | — | — | 548233179 | — |
| 12 | **VEA Connect** | 90769185 | — | — | 387781134 | FB 128669090127596 (assign to system user) |
| 13 | **VCom** | 106927190 | — | — | 544646888 | — |
| 14 | **VEA Group UK** (Vea Group Limited) | 110078961 | — | — | 548456065 (new — little data) | — |
| 15 | **VEA Stud Breeders** | 102368701 | — | — | 488335801 | ads 9892492897517639 · FB 278305552031375 |
| 16 | **VEA Foods** | 101401708 | — | — | 444988448 | FB 216890831498318 _(access pending — portfolio owner TBC by brand manager)_ |
| 17 | **London Bridge Finance** | 107364377 | — | — | 489276955 (London Bridge) | — |
| 18 | **Apex Underwriters** | 110347555 | — | — | 534415492 | — |
| 19 | **VEA Copper Empire** | 110333520 | — | — | 514527355 (VEA Copper) | — |
| 20 | **Indlela Road Construction SA** | 119504324 | — | — | 515661109 | — (LinkedIn-only) |
| 21 | **VEA Capital Partners** | 107922555 | — | — | 495047217 | — |
| 22 | **Kwindlela Construction** | 115990891 | — | — | _? none found_ | — (LinkedIn-only) |

### Additional reports (non-LinkedIn, Meta-led)
| # | Brand | Channel | Detail |
|---|---|---|---|
| 23 | **Comfy Foods** | Meta organic (branch group) + GA4 508265588 | 9 FB branch pages aggregated → one report; best/worst branches highlighted. Branches: SA 855812450946946 · Polokwane 644634372074971 · Karen Park 667464429794905 · Edenvale 686427264554837 · Menlyn 708008235724736 · Nelspruit 717209474813062 · Silverton 764121516780067 · Waterkloof Ridge 889013350956975 · Cycad 1071271809412283 |
| 24 | **Food Stack** | Meta organic only | FB 1144875595384433. New brand — little data yet. No LinkedIn, no GA4 — FB-only report. |
| 25 | **Fortune 500 Legacy Lines** | LinkedIn organic 108842331 + Meta organic + GA4 501030410 | Windsor account "Goats Window Fortune 500 Legacy Lines" 108842331 (visible in 90-day window). FB 682256514979632. Full tri-channel report. |
| 26 | **VEA Destinations** | LinkedIn organic 112234269 + Meta (pending) | No GA4. Has a Meta page — **access pending brand manager accepting the request**; add its FB page id to the Meta script once granted. LinkedIn-led until then. |

**Excluded from reports:** LinkedIn "VEA Group" mother page `11809859` (holding co., not a reporting brand — like GA4 mother `511752502`). The build must skip this account when iterating Windsor `linkedin_organic`.

_Extra Meta pages you have access to but not yet reported (parked): Goats Window (2 pages), Spress, Techno Grid, Liquid Waste Division, Rivers End Farm Stanford, Table Bay Luxury Car Rental, The Charter's Table, Xhvnti._

## Notes
- **All 22 have LinkedIn organic** (IDs above) — the common channel; every brand gets at least a LinkedIn-led report.
- **Google Ads = 3 only** (Titan, Renexh, VLA). **LinkedIn ads = 3** (Renexh, VLA, VEA Road/Civils 518533032).
- **GA4:** mapped from the Analytics property list for ~18 brands. Confirm/none: Titan Technologies, VEA Water, VEA Energy (LinkedIn-only), Kwindlela. Add these to `native-google/GA4_MonthlyExport.gs` PROPERTIES and re-run.
- **Meta:** ads/organic where connected (Titan, Renexh, VLA, VEA Road/Civils, VEA Connect, Stud Breeders). More coming as colleagues grant access — 0/empty = not connected yet, renders "not active".
- **Themes:** the original 11 have colours from the branded templates. The 11 NEW brands (Titan Technologies, Titan Secure USA, VEA Water, VEA Energy, VEA Group UK already done, Stud Breeders, Foods, London Bridge Finance, Apex Underwriters, VEA Copper Empire, Indlela, VEA Capital Partners, Kwindlela) need hex in `build_pdf.py` THEME — default VEA navy until supplied.
- **Org-ID hygiene:** `109866971` renamed VEA Civils → **VEA Water**; the live Civils/Roads org is now `100060557`. Earlier `brands.md` (11-brand) used the old mapping.
