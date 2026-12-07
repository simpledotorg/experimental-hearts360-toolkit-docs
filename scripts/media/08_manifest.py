#!/usr/bin/env python3
"""Write media/manifest.json from shot-list.json and the files in media/ (sizes read from the files)."""
import json, subprocess, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import WEB, MEDIA
from PIL import Image
shots = json.load(open(WEB / "shot-list.json"))["shots"]
NOTES = {
 "refresh-initial-state": "Not captured: on a central node the Refresh Dashboard button is hidden (the panel query returns is_central_node = true), so the states cannot be shown on the test node. Needs a leaf node on the final build.",
 "refresh-queued": "Not captured: needs a leaf node (see refresh-initial-state).",
 "refresh-success": "Not captured: needs a leaf node (see refresh-initial-state).",
 "refresh-access-denied": "Not captured: needs a leaf node (see refresh-initial-state).",
 "cascades-overview": "Happy-flow data with the fixed leaf zips (fixed-leaf-zips/). Treatment cascade: estimated 63,000, cumulative 40, under care 34, controlled 12.",
 "cascade-screening": "Taken for All locations on the happy-flow data (all five bars have a value), not on scenario 13.",
 "cascade-treatment": "Happy-flow data with the fixed leaf zips (see cascades-overview).",
 "cascades-pair": "Happy-flow data with the fixed leaf zips (see cascades-overview).",
 "cascade-no-data": "Scenario 12 (neutral name: District M1). Only two Screening bars say No data; 'Diagnosed this year' still shows a number from the EHR. Starter medicine is hidden.",
 "cascades-drill-down": "38.7 s. Clicks Province A, District A1, Clinic A1-1; step captions are drawn on the page.",
 "leaf-dashboard": "Reused evidence/r9-r10-leaf-dashboard.jpg, cropped to remove the sidebar (it carries test branding). Low resolution (about 820 px wide). No 0.8.0 leaf node was available to re-shoot it; the leaf dashboard is unchanged by this build.",
 "monitoring-overview": "Numbers 1 to 6 are drawn on the page before the shot (no image editor).",
 "force-import-button": "Button outlined in red.",
 "monitoring-pause-switch": "leaf_node_2 paused, then resumed. ehr_c is not used because it is only on the scenario node.",
 "purge-source": "leaf_node_1 ticked; the button reads 'Purge selected (1)'. The confirm dialog is not confirmed. The dialog title is 'Purge selected data sources?' with 'Yes, purge selected'.",
 "monitoring-failed-rows": "Scenario kit Batch 1 (neutral names), Failed filter. Three failed rows.",
 "refused-file-to-received": "31 s. Source screening_s07a: Failed ('Send it at one level only'), corrected file, Force import, Received. The corrected file is built by 03_scenarios_b.py (province row removed).",
 "error-with-line-numbers": "Made with screening_indicators.zip (a v3 zip), not ehr_a: v1 EHR files have no ref_month in indicators.csv. The message is 'indicators.csv has 1 problem(s): ref_month ... (line 4, 6)'. The negative value (-3) that the test file also had was not reported, so the picture shows one problem type with two line numbers.",
 "restricted-warning-row": "Final build: ehr_c shows Received with a warning (not Failed).",
 "monitoring-broken-yaml": "After the Batch 3 mapping.yaml (missing bracket). Every source still shows its earlier status and 'Default' under Org unit mapping; no message. The importer's run log holds 'is not valid YAML' but the page does not show it.",
 "leaf-export-status": "No 0.8.0 leaf node was available (the test node is a central node only).",
 "location-tree": "Happy-flow tree.",
 "mapping-find-id": "Rendered from the real metadata.json and orgunit.csv of kit-neutral/ehr_a.zip (HTML view, highlights drawn in the page), not a text editor screenshot.",
 "mapping-duplicate-before-after": "Neutral names: District E1 / DISTRICT E1 before; one District E1 after. Order used: purge ehr_a, add rule, Force import.",
 "mapping-walkthrough": "35.7 s (recorded about 57 s, sped up 1.6x). Published order (purge, add the rule, Force import) worked: one District E1 afterwards. The 'editor' view is a rendered page showing the added lines, not a real editor.",
 "mapping-ministry-names": "District C1 (ministry name DISTRICT C1) with the Screening and Treatment cascades. Tree is the unfiltered tree.",
 "mapping-conflict-row": "ehr_b fails with a Mapping conflict.",
 "branding-login-before": "Default branding, 1280x800.",
 "branding-login-after": "Custom branding from media-scripts/branding-kit (neutral 'Example Health Dashboard' logo, icon and title).",
 "branding-top-left": "Corner of the dashboard from a real screenshot; the browser tab strip is drawn from the page's real title and the real favicon file (Playwright cannot capture browser chrome).",
 "branding-walkthrough": "27.8 s. The file copy and restart are shown as a rendered terminal view; the restart itself (docker restart h080-central-grafana) was run for real.",
 "faq-zero-vs-blank": "Not captured: for a v1 EHR file the two variants (no row, row set to 0) produced identical graphs (pixel difference none), because the registration bars read another column. Drop the image and keep the text.",
 "faq-ref-month-error": "Crop of the Error cell.",
 "faq-duplicate-name": "Neutral names.",
 "faq-prevalence-fraction": "Scenario 15 (District P1): estimate is 30 where 3,000 is expected.",
 "faq-last-month-only": "Scenario 16 (District Q1): Adults screened 900 before, 100 after the Batch 2 file.",
 "faq-received-row": "Header row plus the leaf_node_1 row on the happy-flow data.",
 "faq-access-denied": "A Viewer user (created for the shot and deleted afterwards).",
}
FAILED = {"leaf-export-status", "faq-zero-vs-blank", "refresh-initial-state", "refresh-queued", "refresh-success", "refresh-access-denied"}
REUSED = {"leaf-dashboard"}
out = []
for s in shots:
    f = MEDIA / (s["id"] + (".mp4" if s["kind"] == "mp4" else ".png"))
    e = {"id": s["id"], "file": f"media/{f.name}", "kind": s["kind"], "caption": s["caption"], "alt": s["alt"], "pages": s["pages"]}
    if s["id"] in FAILED:
        e.update(status="failed", reason=NOTES[s["id"]], width=None, height=None)
    else:
        if s["kind"] == "mp4":
            pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration,size", "-of", "json", str(f)], capture_output=True, text=True).stdout)
            e.update(width=pr["streams"][0]["width"], height=pr["streams"][0]["height"], duration_s=round(float(pr["format"]["duration"]), 1), size_kb=round(int(pr["format"]["size"]) / 1024))
        else:
            im = Image.open(f); e.update(width=im.width, height=im.height, size_kb=round(f.stat().st_size / 1024))
        e["status"] = "reused" if s["id"] in REUSED else "captured"
        if s["id"] in NOTES: e["note"] = NOTES[s["id"]]
    out.append(e)
(MEDIA / "manifest.json").write_text(json.dumps({"build": "8d54b8f4f49da4f24fc0d6b6e1ff9ca9a96b50e1", "captured_on": "2026-12-07",
    "counts": {k: sum(1 for x in out if x["status"] == k) for k in ("captured", "reused", "failed")}, "items": out}, indent=1, ensure_ascii=False))
print({k: sum(1 for x in out if x["status"] == k) for k in ("captured", "reused", "failed")})
