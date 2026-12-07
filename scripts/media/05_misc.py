#!/usr/bin/env python3
"""mapping-find-id (rendered from the real files in kit-neutral ehr_a.zip) and leaf-dashboard (crop of the reused evidence file)."""
import sys, pathlib, zipfile, html
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import *
EVID = pathlib.Path("/private/tmp/claude-501/-Users-tony-Documents-GitHub-h360tk-grafana-core-demo/f35595f8-c8b3-4cf1-9560-66b76b36982f/scratchpad/evidence")
z = zipfile.ZipFile(KIT / "Batch 1 - start here/ehr_a.zip")
meta = z.read("metadata.json").decode().strip(); units = z.read("orgunit.csv").decode().strip().splitlines()
hl = "background:#fde68a;border-radius:3px;padding:0 3px"
def pane(title, body):
    return f"<div style='flex:1;background:#fff;border:1px solid #cbd5e1;border-radius:10px;overflow:hidden'><div style='background:#e2e8f0;padding:10px 16px;font:600 17px sans-serif'>{title}</div><pre style='margin:0;padding:16px 20px;font:20px/1.7 ui-monospace,Menlo,monospace'>{body}</pre></div>"
m = html.escape(meta).replace("&quot;source_key&quot;: &quot;ehr_a&quot;", f"<span style='{hl}'>&quot;source_key&quot;: &quot;ehr_a&quot;</span>")
rows = []
for i, l in enumerate(units):
    e = html.escape(l)
    if "DISTRICT E1" in l:
        id_, name, lvl, par = l.split(",")
        e = f"<span style='{hl}'>{id_}</span>,{html.escape(name)},<span style='{hl}'>{lvl}</span>,{par}"
    rows.append(e)
page_html = (f"<body style='margin:0;padding:24px;background:#f8fafc;display:flex;gap:20px;align-items:flex-start;width:1392px'>"
             + pane("metadata.json", m) + pane("orgunit.csv", "\n".join(rows[:12])) + "</body>")
with sync_playwright() as p:
    b, ctx = browser(p, size=(1440, 520)); page = ctx.new_page(); page.set_content(page_html); page.wait_for_timeout(500)
    box = page.evaluate("()=>{const r=document.body.getBoundingClientRect();return {x:0,y:0,width:1440,height:Math.ceil(r.height)}}")
    clip_shot(page, "mapping-find-id", box); b.close()
from PIL import Image
im = Image.open(EVID / "r9-r10-leaf-dashboard.jpg"); im.crop((220, 0, im.width, im.height)).save(out("leaf-dashboard"))   # crop off the sidebar (carries test branding)
