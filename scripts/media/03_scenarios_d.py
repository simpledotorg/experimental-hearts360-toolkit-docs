#!/usr/bin/env python3
"""faq-zero-vs-blank: two copies of ehr_a for Clinic C1-1, one with no registration row for a month, one with 0.
Needs the Batch 1/2 state (see 03_scenarios_a/b/c). Restores the original ehr_a.zip at the end."""
import sys, pathlib, csv, io
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import *
B1 = KIT / "Batch 1 - start here"
MONTH = "2026-08-01"

def variant(mode):
    dst = TMP / f"ehr_a_{mode}.zip"
    def fn(n, d):
        if n != "HEART360_PATIENTS_REGISTERED.csv":
            return d
        rows = list(csv.reader(io.StringIO(d.decode()))); out = [rows[0]]
        for r in rows[1:]:
            if r[1] == "3":
                if r[0] == MONTH and mode == "blank":
                    continue
                r = r[:3] + ["0" if (r[0] == MONTH and mode == "zero") else "4"]
            out.append(r)
        buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(out); return buf.getvalue().encode()
    edit_zip(B1 / "ehr_a.zip", dst, fn)
    return dst

with sync_playwright() as p:
    b, ctx = browser(p); page = ctx.new_page(); login(page)
    for mode in ("blank", "zero"):
        shutil.copy(variant(mode), UPLOAD / "ehr_a.zip")
        print(mode, force_import(page, nochange=45, quiet=10))
        open_dash(page); tree_search(page, "Clinic C1-1"); page.get_by_text("Clinic C1-1", exact=True).first.click(); page.wait_for_timeout(7000)
        collapse_location(page); page.mouse.move(700, 8)
        sec = page.locator('section[data-testid^="data-testid Panel header"]').filter(has_text="registrations").first
        sec.scroll_into_view_if_needed(); page.wait_for_timeout(1500)
        clip_shot(page, f"_zb-{mode}", sec.bounding_box(), pad=4)
    shutil.copy(B1 / "ehr_a.zip", UPLOAD / "ehr_a.zip")
    force_import(page, nochange=45, quiet=10)
    b.close()
from PIL import ImageChops, Image
d = ImageChops.difference(Image.open(out("_zb-blank")).convert("RGB"), Image.open(out("_zb-zero")).convert("RGB")).getbbox()
print("difference bbox:", d)
side_by_side(out("_zb-blank"), out("_zb-zero"), "faq-zero-vs-blank", "No row for the month", "The month set to 0")
