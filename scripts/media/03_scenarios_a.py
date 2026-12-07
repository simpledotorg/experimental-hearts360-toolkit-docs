#!/usr/bin/env python3
"""Scenario shots, part A: starts from the neutral kit Batch 1 loaded on a fresh node (built by 03_setup below).
Failed rows, restricted-indicator warning, mapping conflict, no-data cascade, prevalence fraction, ministry names, duplicate tree 'before'."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import *

def setup():
    reset_node(KIT / "Batch 1 - start here/mapping.yaml")
    load_batch(KIT / "Batch 1 - start here")
    with sync_playwright() as p:
        b, ctx = browser(p); page = ctx.new_page(); login(page)
        print("batch 1 import:", force_import(page, nochange=60, quiet=15))
        b.close()

def shots():
    with sync_playwright() as p:
        b, ctx = browser(p); page = ctx.new_page(); login(page)
        mon_page(page, "Failed")
        table_clip(page, "monitoring-failed-rows", outline_col="Error")
        mon_page(page)
        table_clip(page, "restricted-warning-row", sources=["ehr_c"], outline_col="Error")
        mon_page(page)
        table_clip(page, "mapping-conflict-row", sources=["ehr_b"], outline_col="Error")
        # cascades for single places
        open_dash(page)
        for place, name, half in (("District M1", "cascade-no-data", None), ("District P1", "faq-prevalence-fraction", "right")):
            tree_search(page, place); page.get_by_text(place, exact=True).first.click(); page.wait_for_timeout(6000)
            collapse_location(page); page.mouse.move(700, 8); page.wait_for_timeout(500)
            c = cascade_card(page).bounding_box()
            if half == "right":
                mid = treatment_mid(page)
                clip_shot(page, name, {"x": mid, "y": c["y"], "width": c["x"] + c["width"] - mid, "height": c["height"]}, pad=6)
            else:
                clip_shot(page, name, c, pad=6)
        # tree + cascade for District C1 (ministry names)
        tree_search(page, "District C1")
        page.get_by_text("District C1", exact=True).first.click(); page.wait_for_timeout(6000)
        tree_search(page, "District C1"); page.mouse.move(700, 8)
        tb = tree_clip_box(page, 1408)
        c = cascade_card(page).bounding_box()
        clip_shot(page, "mapping-ministry-names", {"x": 12, "y": tb["y"], "width": 1416, "height": c["y"] + c["height"] - tb["y"]}, pad=8)
        # duplicate city, before the rule
        tree_search(page, "District E1"); page.mouse.move(700, 8)
        clip_shot(page, "_dup-before", tree_clip_box(page, 520), pad=6)
        b.close()

if __name__ == "__main__":
    for a in (sys.argv[1:] or ["shots"]):
        {"setup": setup, "shots": shots}[a]()
