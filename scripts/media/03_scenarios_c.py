#!/usr/bin/env python3
"""Scenario shots, part C: Batch 2 (latest-month-only file) and Batch 3 (broken mapping.yaml).
Run after 03_scenarios_b.py (needs the _q-before and _dup-* crops)."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import *
B2 = KIT / "Batch 2 - fixes"; B3 = KIT / "Batch 3 - broken YAML"
LOG = {}

with sync_playwright() as p:
    b, ctx = browser(p); page = ctx.new_page(); login(page)
    # Batch 2: latest month only for District Q1
    load_batch(B2)
    force_import(page, nochange=60, quiet=15)
    open_dash(page); tree_search(page, "District Q1"); page.get_by_text("District Q1", exact=True).first.click(); page.wait_for_timeout(6000)
    collapse_location(page); page.mouse.move(700, 8)
    clip_shot(page, "_q-after", cascade_card(page).bounding_box(), pad=6)
    side_by_side(out("_q-before"), out("_q-after"), "faq-last-month-only", "All months", "Latest month only")
    side_by_side(out("_dup-before"), out("_dup-after"), "mapping-duplicate-before-after", "Before the rule", "After the rule")
    LOG["batch2_runs"] = last_runs(10)
    # Batch 3: broken mapping.yaml
    load_batch(B3)
    for f in UPLOAD.glob("*.zip"):
        if f.name != "eligible_population_and_prevelance.zip":
            pass  # keep the other zips from batch 2: only the population zip and mapping.yaml change
    shutil.copy(B2 / "ehr_d.zip", UPLOAD / "ehr_d.zip")
    b.close()
    b, ctx = browser(p, size=(1440, 1700)); page = ctx.new_page(); login(page)
    force_import(page, nochange=60, quiet=15)
    LOG["batch3_runs"] = last_runs(12); LOG["batch3_rows"] = monitoring_rows()
    mon_page(page); page.set_viewport_size({"width": 1440, "height": 1700})
    top = page.get_by_role("button", name="Force import").bounding_box()
    t = page.locator("div.h3ds-table-wrap").first.bounding_box(); rr = row(page, "screening_s07a").bounding_box()
    clip_shot(page, "monitoring-broken-yaml", {"x": 12, "y": top["y"] - 6, "width": 1416, "height": rr["y"] + rr["height"] - top["y"] + 6})
    LOG["batch3_table"] = page.locator("table.h3ds-table").inner_text()
    b.close()
print(json.dumps(LOG, indent=1)); (TMP / "log-c.json").write_text(json.dumps(LOG, indent=1))
