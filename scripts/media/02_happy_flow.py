#!/usr/bin/env python3
"""Happy-flow shots: cascades, monitoring page, location tree, drill-down video, viewer access denied.
Starts from: node on the final build, happy-flow files imported. Run: python3 02_happy_flow.py"""
import sys, json, urllib.request, base64
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from lib import *

def api(method, path, body=None, user=USER, pw=PW):
    req = urllib.request.Request(BASE + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", "Authorization": "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()})
    try:
        return json.loads(urllib.request.urlopen(req).read() or b"{}")
    except Exception as e:
        return {"error": str(e)}

def main(parts=('shots','viewer','video')):
    # data for the pictures: happy-flow files, with the two numbers the Treatment cascade reads added to the leaf files
    clear_upload(); put_happy()
    fixed = WEB / "fixed-leaf-zips"          # leaf zips from a fixed exporter, when available
    if (fixed / "leaf_node_1.zip").exists():
        put(fixed / "leaf_node_1.zip", fixed / "leaf_node_2.zip")
    else:
        a, b_ = make_full_leaf(); put(a, b_)
    with sync_playwright() as p:
        if 'shots' not in parts: return rest(p, parts)
        b, ctx = browser(p); page = ctx.new_page(); login(page)
        print('logged in', flush=True); print('imported', force_import(page), flush=True)
        # --- cascades (All locations)
        open_dash(page); page.mouse.move(700, 8)
        ob = overview_box(page); ob["width"] += 6
        clip_shot(page, "cascades-overview", ob, pad=4)
        c = cascade_card(page).bounding_box()
        clip_shot(page, "cascades-pair", c, pad=6)
        mid = c["x"] + 520
        clip_shot(page, "cascade-screening", {"x": c["x"], "y": c["y"], "width": mid - c["x"], "height": c["height"]}, pad=6)
        clip_shot(page, "cascade-treatment", {"x": mid, "y": c["y"], "width": c["x"] + c["width"] - mid, "height": c["height"]}, pad=6)
        # --- location tree
        open_location(page); page.wait_for_timeout(1500); page.mouse.move(700, 8)
        tree = page.locator('[data-testid="data-testid dashboard-row-wrapper-for-Change location"]').bounding_box()
        tog = page.locator('[data-testid="data-testid dashboard-row-toggle-for-Change location"]').bounding_box()
        box = union(tog, tree); box["width"] = 520
        clip_shot(page, "location-tree", box, pad=6)
        # --- monitoring page
        page.goto(MON + "&kiosk"); page.wait_for_selector("table.h3ds-table"); page.wait_for_timeout(2500); page.mouse.move(700, 4)
        table = page.locator("div.h3ds-table-wrap").first.bounding_box()
        ths = page.locator("table.h3ds-table th")
        # numbered labels 1..6 on: Latest data received?, Last received, Error, Data available?, Data flow, Org unit mapping
        for n, label in enumerate(["Latest data received?", "Last received", "Error", "Data available?", "Data flow", "Org unit mapping"], 1):
            bx = ths.filter(has_text=label).first.bounding_box()
            mark(page, {"x": bx["x"] + min(bx["width"] / 2, 70) - 11, "y": bx["y"] - 14}, str(n))
        top = page.get_by_role("button", name="Force import").bounding_box()
        clip_shot(page, "monitoring-overview", {"x": 12, "y": top["y"] - 6, "width": 1416, "height": table["y"] + table["height"] - top["y"] + 24}, pad=0)
        unmark(page)
        r = row(page, "leaf_node_1").bounding_box()
        clip_shot(page, "faq-received-row", {"x": table["x"], "y": ths.first.bounding_box()["y"], "width": table["width"], "height": r["y"] + r["height"] - ths.first.bounding_box()["y"]}, pad=4)
        # Force import button, outlined
        fb = page.get_by_role("button", name="Force import").bounding_box()
        pb = page.get_by_role("button", name="Purge everything").bounding_box()
        mark(page, {"x": fb["x"] - 6, "y": fb["y"] - 6, "width": fb["width"] + 12, "height": fb["height"] + 12}, "", "outline")
        hdr = page.locator("h1,h2").first.bounding_box() if page.locator("h1,h2").count() else None
        y0 = 0
        clip_shot(page, "force-import-button", {"x": 12, "y": y0, "width": 1416, "height": fb["y"] + fb["height"] - y0 + 20})
        unmark(page)
        # pause switch: pause leaf_node_2, show the row, turn it back on
        r2 = row(page, "leaf_node_2")
        r2.get_by_role("button").first.click(); page.wait_for_timeout(2500)
        page.mouse.move(700, 4)
        hdr_b = ths.first.bounding_box(); r2b = row(page, "leaf_node_2").bounding_box()
        dfl = ths.filter(has_text="Data flow").first.bounding_box()
        mark(page, {"x": dfl["x"] + 2, "y": r2b["y"] + 2, "width": dfl["width"] - 4, "height": r2b["height"] - 4}, "", "outline")
        clip_shot(page, "monitoring-pause-switch", {"x": table["x"], "y": hdr_b["y"], "width": table["width"], "height": r2b["y"] + r2b["height"] - hdr_b["y"]}, pad=4)
        unmark(page)
        row(page, "leaf_node_2").get_by_role("button").first.click(); page.wait_for_timeout(2500)
        # purge: tick one source and show the purge button (not confirmed)
        row(page, "leaf_node_1").locator("input[type=checkbox]").check(); page.wait_for_timeout(1200); page.mouse.move(700, 4)
        pbtn = page.get_by_role("button", name="Purge")
        print("purge buttons:", [t for t in page.get_by_role("button").all_inner_texts() if "urge" in t])
        top2 = page.get_by_role("button", name="Force import").bounding_box()
        r1 = row(page, "leaf_node_1").bounding_box()
        clip_shot(page, "purge-source", {"x": 12, "y": top2["y"] - 6, "width": 1416, "height": r1["y"] + r1["height"] - top2["y"] + 16})
        row(page, "leaf_node_1").locator("input[type=checkbox]").uncheck()
        b.close(); return rest(p, parts)

def rest(p, parts):
    if 'viewer' in parts:
        # --- viewer: Access Denied
        api("POST", "/api/admin/users", {"name": "Viewer Demo", "login": "viewer_demo", "password": "viewer-demo-123", "email": "viewer_demo@example.org"})
        uid = api("GET", "/api/users/lookup?loginOrEmail=viewer_demo").get("id")
        api("PATCH", f"/api/orgs/1/users/{uid}", {"role": "Viewer"})
        b2, c2 = browser(p); pg = c2.new_page()
        pg.goto(BASE + "/login"); pg.fill('input[name="user"]', "viewer_demo"); pg.fill('input[name="password"]', "viewer-demo-123"); pg.keyboard.press("Enter")
        pg.wait_for_timeout(4000)
        if pg.get_by_text("Skip", exact=True).count(): pg.get_by_text("Skip", exact=True).click()
        try:
            pg.goto(MON)
        except Exception as e:
            print('viewer goto:', str(e)[:80])
        pg.wait_for_timeout(5000); pg.mouse.move(700, 4); print('viewer url', pg.url)
        pg.screenshot(path=out("faq-access-denied"), clip={"x": 0, "y": 0, "width": 1440, "height": 190})
        b2.close()
        api("DELETE", f"/api/admin/users/{uid}")
    if 'video' in parts:
        # --- drill-down video
        def drill(pg):
            open_dash(pg, "&kiosk", 6000); caption(pg, "All locations", 3500)
            for place, label in (("Province A", "Province A"), ("District A1", "District A1"), ("Clinic A1-1", "Clinic A1-1: no cascades")):
                open_location(pg); pg.wait_for_timeout(800)
                pg.get_by_text(place, exact=True).first.click(); caption(pg, label)
                pg.wait_for_timeout(2500)
                collapse_location(pg); pg.wait_for_timeout(3000 if place != "Clinic A1-1" else 4000)
        record(p, "cascades-drill-down", drill)

if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ('shots', 'viewer', 'video'))
