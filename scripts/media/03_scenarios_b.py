#!/usr/bin/env python3
"""Scenario shots, part B (state: neutral kit Batch 1 loaded and imported, see 03_scenarios_a.py setup):
 refused-file-to-received video, error-with-line-numbers, faq-ref-month-error, duplicate before, mapping-walkthrough video."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import *

B1 = KIT / "Batch 1 - start here"; B2 = KIT / "Batch 2 - fixes"
LOG = {}

def dup_crop(page, name, width=360):
    tree_search(page, ""); page.wait_for_timeout(1500)
    pe = page.get_by_text("Province E", exact=True).first.bounding_box()
    de = page.get_by_text("DISTRICT E1", exact=True).first.bounding_box() if page.get_by_text("DISTRICT E1", exact=True).count() else page.get_by_text("District E1", exact=True).last.bounding_box()
    y0 = pe["y"] - 16; y1 = max(de["y"] + de["height"], pe["y"] + 60) + 14
    clip_shot(page, name, {"x": pe["x"] - 50, "y": y0, "width": width, "height": y1 - y0})

def q_crop(page, name):
    open_dash(page); tree_search(page, "District Q1"); page.get_by_text("District Q1", exact=True).first.click(); page.wait_for_timeout(6000)
    collapse_location(page); page.mouse.move(700, 8)
    clip_shot(page, name, cascade_card(page).bounding_box(), pad=6)

def part_refused_video(p):
    fixed = TMP / "screening_s07a_fixed.zip"
    def drop_province(n, d):
        if n == "indicators.csv":
            lines = d.decode().splitlines(); return ("\n".join(l for i, l in enumerate(lines) if i == 0 or l.split(",")[1] != "700") + "\n").encode()
        return d
    edit_zip(B1 / "screening_s07a.zip", fixed, drop_province)
    def fn(pg):
        pg.goto(MON + "&kiosk"); pg.wait_for_selector("table.h3ds-table"); pg.wait_for_timeout(2000)
        pg.get_by_placeholder("Search by source name").fill("screening_s07a"); pg.wait_for_timeout(1200)
        caption(pg, "1  screening_s07a: Failed. The Error column says why.", 4500)
        caption(pg, "2  Fix the file and put it in the upload folder", 2500)
        shutil.copy(fixed, UPLOAD / "screening_s07a.zip"); pg.wait_for_timeout(1500)
        caption(pg, "3  Press Force import")
        pg.get_by_role("button", name="Force import").click(); pg.wait_for_timeout(3000)
        for _ in range(20):
            pg.reload(); pg.wait_for_selector("table.h3ds-table"); pg.wait_for_timeout(2000)
            pg.get_by_placeholder("Search by source name").fill("screening_s07a"); pg.wait_for_timeout(1000)
            if "Received" in row(pg, "screening_s07a").inner_text(): break
            pg.wait_for_timeout(2500)
        caption(pg, "4  The row shows Received", 4000)
    print(record(p, "refused-file-to-received", fn))
    LOG["s07a_after"] = last_runs(3)

def part_error_lines(p):
    bad = TMP / "screening_indicators_bad.zip"
    cnt = {"n": 0}
    def mangle(n, d):
        if n == "indicators.csv":
            rows = d.decode().splitlines(); out = [rows[0]]
            for i, l in enumerate(rows[1:], 1):
                f = l.split(",")
                if i == 3 or i == 5: f[0] = "2026-01-15"
                if i == 7: f[3] = "-3"
                out.append(",".join(f))
            return ("\n".join(out) + "\n").encode()
        return d
    edit_zip(B1 / "screening_indicators.zip", bad, mangle)
    LOG["scr_before"] = metric_count()
    shutil.copy(bad, UPLOAD / "screening_indicators.zip")
    b, ctx = browser(p); page = ctx.new_page(); login(page)
    force_import(page, nochange=40, quiet=10)
    LOG["scr_after_bad"] = metric_count(); LOG["bad_run"] = last_runs(2)
    mon_page(page)
    table_clip(page, "error-with-line-numbers", sources=["screening_indicators"], outline_col="Error")
    mon_page(page)
    page.evaluate("""()=>document.querySelectorAll('table.h3ds-table tbody tr').forEach(r=>{const k=r.querySelector('td.h3ds-key');if(!k||k.textContent.trim()!=='screening_indicators')r.style.display='none'})""")
    page.wait_for_timeout(300)
    cell = row(page, "screening_indicators").locator("td").nth(5).bounding_box()
    clip_shot(page, "faq-ref-month-error", cell, pad=8)
    # restore the original file and import again
    shutil.copy(B1 / "screening_indicators.zip", UPLOAD / "screening_indicators.zip")
    force_import(page, nochange=40, quiet=10)
    LOG["scr_after_restore"] = metric_count()
    b.close()

def part_dup_before(p):
    b, ctx = browser(p); page = ctx.new_page(); login(page)
    open_dash(page); open_location(page); page.mouse.move(700, 8)
    dup_crop(page, "_dup-before"); dup_crop(page, "faq-duplicate-name", 360)
    q_crop(page, "_q-before")
    b.close()

def part_walkthrough(p):
    B2txt = (B2 / "mapping.yaml").read_text(); RULE = B2txt[B2txt.index("\nehr_a:"):]
    cur = MAPPING.read_text()
    def fn(pg):
        open_dash(pg, "&kiosk", 5000); caption(pg, "1  See the duplicate", 600)
        open_location(pg); pg.wait_for_timeout(1500)
        caption(pg, "1  See the duplicate: District E1 and DISTRICT E1", 4500)
        pg.goto(MON + "&kiosk"); pg.wait_for_selector("table.h3ds-table"); pg.wait_for_timeout(1500)
        caption(pg, "2  Purge the source (ehr_a)", 1500)
        row(pg, "ehr_a").locator("input[type=checkbox]").check(); pg.wait_for_timeout(800)
        pg.get_by_role("button", name=re.compile("Purge selected")).click(); pg.wait_for_timeout(1800)
        pg.get_by_role("button", name="Yes, purge selected").click(); pg.wait_for_timeout(4000)
        caption(pg, "3  Add the rule to mapping.yaml", 500)
        yaml_mock(pg, "\n".join(cur.rstrip().splitlines()[-9:]) + "\n", RULE.strip("\n") + "\n")
        caption(pg, "3  Add the rule to mapping.yaml", 5500)
        MAPPING.write_text(cur.rstrip("\n") + "\n" + RULE)
        pg.goto(MON + "&kiosk"); pg.wait_for_selector("table.h3ds-table"); pg.wait_for_timeout(1500)
        caption(pg, "4  Force import, then check the tree", 1500)
        pg.get_by_role("button", name="Force import").click(); pg.wait_for_timeout(2500)
        ok = wait_row(pg, "ehr_a", "Received", tries=25)
        LOG["walkthrough_ehr_a_received"] = ok
        pg.get_by_placeholder("Search by source name").fill("ehr_a"); pg.wait_for_timeout(2500)
        open_dash(pg, "&kiosk", 5000); open_location(pg); pg.wait_for_timeout(1500)
        caption(pg, "4  One District E1", 4500)
    print(record(p, "mapping-walkthrough", fn, max_s=40, speed=1.6))
    LOG["tree_after"] = sql("select o.id, o.name, p.name from heart360tk_schema.org_units o left join heart360tk_schema.org_units p on p.id=o.parent_id where o.name ilike 'district e1' order by 1")
    LOG["ehr_a_runs"] = last_runs(3)

def part_dup_after(p):
    b, ctx = browser(p); page = ctx.new_page(); login(page)
    open_dash(page); open_location(page); page.mouse.move(700, 8)
    dup_crop(page, "_dup-after")
    b.close()

if __name__ == "__main__":
    parts = sys.argv[1:] or ["refused", "errors", "dup", "walk", "after"]
    with sync_playwright() as p:
        for a in parts:
            {"refused": part_refused_video, "errors": part_error_lines, "dup": part_dup_before, "walk": part_walkthrough, "after": part_dup_after}[a](p)
            print(a, "done", flush=True)
    print(json.dumps(LOG, indent=1))
    (TMP / "log-b.json").write_text(json.dumps(LOG, indent=1))
