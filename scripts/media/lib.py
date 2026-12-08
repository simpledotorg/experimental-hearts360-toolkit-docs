"""Shared helpers for the docs media capture scripts (HEARTS360 0.8.0 test central node)."""
import os, re, subprocess, time, shutil, pathlib
from playwright.sync_api import sync_playwright

BASE = os.environ.get("H360_NODE_URL", "http://localhost:3321")
HERE = pathlib.Path(__file__).resolve().parent
# The folder of the local test central node (holds "SFTP folder", mapping.yaml and reset-test-node.sh).
NODE = pathlib.Path(os.environ.get("H360_TEST_NODE", HERE / "test-node"))
UPLOAD = NODE / "SFTP folder"
MAPPING = NODE / "mapping.yaml"
BRANDING = NODE / "branding"           # created by the branding script
# The 0.8.0 happy-flow kit (Step 1, Step 2 and Step 3 folders with the sample zips).
HAPPY = pathlib.Path(os.environ.get("H360_HAPPY_FLOW", HERE / "happy-flow"))
WEB = HERE.parent
# Where the captured files go. Copy .png files to src/assets/media/ and .mp4 files to public/media/.
MEDIA = pathlib.Path(os.environ.get("H360_MEDIA_OUT", HERE / "out"))
TMP = HERE / "_tmp"
KIT = HERE / "kit-neutral"              # built by build_neutral_kit.py
PG = os.environ.get("H360_PG_CONTAINER", "h080-central-pg")
USER, PW = "admin", "admin"             # local test node defaults


def sql(q):
    return subprocess.run(["docker", "exec", PG, "psql", "-U", "h360tk_root", "-d", "heart360tk_database", "-qAt", "-F", " | ", "-c", q],
                          capture_output=True, text=True).stdout.strip()


def clear_upload():
    for f in UPLOAD.glob("*"):
        f.unlink()


def put(*paths):
    for p in paths:
        shutil.copy(p, UPLOAD / pathlib.Path(p).name)


def put_happy():
    put(HAPPY / "Step 1 - population file/eligible_population_and_prevalence.zip",
        HAPPY / "Step 2 - leaf node files/leaf_node_1.zip", HAPPY / "Step 2 - leaf node files/leaf_node_2.zip",
        HAPPY / "Step 3 - screening file/screening_indicators.zip")


def restart_importer():
    """mapping.yaml is bind-mounted read-only; the importer re-reads it on each run, no restart needed.
    Kept for the cases where a restart is wanted."""
    subprocess.run(["docker", "restart", "h080-central-importer"], capture_output=True)


def browser(p, video_dir=None, size=(1440, 900), scale=2, **kw):
    b = p.chromium.launch(channel="chrome")
    if video_dir:
        ctx = b.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=1,
                            record_video_dir=str(video_dir), record_video_size={"width": size[0], "height": size[1]}, **kw)
    else:
        ctx = b.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale, **kw)
    return b, ctx


def login(page):
    for attempt in range(4):
        page.goto(BASE + "/login")
        page.wait_for_timeout(1500)
        if "/login" not in page.url:
            break
        page.fill('input[name="user"]', USER)
        page.fill('input[name="password"]', PW)
        page.keyboard.press("Enter")
        try:
            page.wait_for_url(lambda u: "/login" not in u, timeout=15000)
            break
        except Exception:
            page.wait_for_timeout(3000)
    page.wait_for_load_state("networkidle")
    skip = page.get_by_text("Skip", exact=True)
    if skip.count():
        skip.first.click()


def mp4(webm, out, max_s=40, speed=1.0):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(webm), "-an", "-t", str(max_s), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "30", "-preset", "slow", "-movflags", "+faststart", "-vf", f"setpts=PTS/{speed},fps=20", str(out)], check=True)


MON = BASE + "/d/heart360-central-node-monitoring?orgId=1"
DASH = BASE + "/d/heart360_showcase/hypertension-and-diabetes-program?orgId=1"


def run_max():
    return int(sql("select coalesce(max(id),0) from heart360tk_reporting.import_run_log") or 0)


def force_import(page, quiet=8, timeout=120, nochange=25):
    """Press the real Force import button on Data source monitoring and wait until the run has finished
    (the run log stops growing for `quiet` seconds)."""
    if not page.url.startswith(MON[:40]):
        page.goto(MON)
        page.wait_for_timeout(2500)
    before = run_max()
    page.get_by_role("button", name="Force import").click()
    t0 = time.time(); last = before; last_change = time.time()
    while time.time() - t0 < timeout:
        page.wait_for_timeout(2000)
        cur = run_max()
        if cur != last:
            last, last_change = cur, time.time()
        elif last != before and time.time() - last_change > quiet:
            break
        elif last == before and time.time() - t0 > nochange:
            break   # nothing new to import (files unchanged)
    page.reload(); page.wait_for_timeout(3500)
    return last - before


def out(name, ext="png"):
    return str(MEDIA / f"{name}.{ext}")


def clip_shot(page, name, box, pad=0):
    """Screenshot a viewport rectangle {x,y,width,height} (CSS px) at the context's scale factor."""
    clip = {"x": max(box["x"] - pad, 0), "y": max(box["y"] - pad, 0), "width": box["width"] + 2 * pad, "height": box["height"] + 2 * pad}
    page.screenshot(path=out(name), clip=clip)


def union(*boxes):
    x0 = min(b["x"] for b in boxes); y0 = min(b["y"] for b in boxes)
    x1 = max(b["x"] + b["width"] for b in boxes); y1 = max(b["y"] + b["height"] for b in boxes)
    return {"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}


def open_dash(page, extra="&kiosk", wait=8000):
    page.goto(DASH + extra)
    page.wait_for_selector('section[data-testid^="data-testid Panel header"]', timeout=30000)
    page.wait_for_timeout(wait)


def cascade_card(page):
    return page.locator('section[data-testid^="data-testid Panel header"]').filter(has_text="Screening cascade").first


def overview_box(page):
    tog = page.locator('[data-testid="data-testid dashboard-row-toggle-for-Overview indicators"]')
    tog.scroll_into_view_if_needed()
    wrap = page.locator('[data-testid="data-testid dashboard-row-wrapper-for-Overview indicators"]')
    return union(tog.bounding_box(), wrap.bounding_box())


def open_location(page):
    """Expand 'Change location' (if collapsed) and return the tree search box locator."""
    if page.get_by_placeholder("Search").count() == 0 or not page.get_by_placeholder("Search").first.is_visible():
        page.locator('[data-testid="data-testid dashboard-row-toggle-for-Change location"]').click()
        page.wait_for_timeout(1500)


def pick_location(page, name, wait=6000):
    open_location(page)
    page.get_by_text(name, exact=True).first.click()
    page.wait_for_timeout(wait)


def collapse_location(page):
    t = page.locator('[data-testid="data-testid dashboard-row-toggle-for-Change location"]')
    if t.get_attribute("aria-expanded") != "false":
        t.click(); page.wait_for_timeout(1200)


def make_full_leaf():
    """The happy-flow leaf zips were exported by a build whose exporter leaves out two numbers the Treatment cascade
    reads (cumulative registered patients, patients under care in patients_category). For the documentation pictures
    only, add those two numbers (running total of new patients; same value as patients_under_care) so the cascade
    shows realistic bars. The test node's final state uses the original files."""
    import zipfile, csv, io, json
    outdir = KIT / "happy-full"; outdir.mkdir(parents=True, exist_ok=True)
    res = []
    for n in ("leaf_node_1", "leaf_node_2"):
        zin = zipfile.ZipFile(HAPPY / f"Step 2 - leaf node files/{n}.zip")
        meta = json.loads(zin.read("metadata.json"))
        rows = list(csv.reader(io.StringIO(zin.read("indicators.csv").decode())))
        body = rows[1:]
        new = {(r[0], r[1]): float(r[3] or 0) for r in body if r[2] == "patients_registered.nb_new_patients"}
        uc = {(r[0], r[1]): r[3] for r in body if r[2] == "patients_under_care.nb_patients_under_care"}
        run = {}; add = []
        for (m, o) in sorted(new):
            run[o] = run.get(o, 0) + new[(m, o)]
            add.append([m, o, "patients_registered.cumulative_number_of_patients", int(run[o])])
        for (m, o), v in uc.items():
            add.append([m, o, "patients_category.nb_patients_under_care", v])
        buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows([rows[0]] + body + add)
        meta["includeIndicators"] = sorted(set(meta["includeIndicators"]) | {"patients_registered.cumulative_number_of_patients", "patients_category.nb_patients_under_care"})
        path = outdir / f"{n}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for name in zin.namelist():
                if name == "indicators.csv": z.writestr(name, buf.getvalue())
                elif name == "metadata.json": z.writestr(name, json.dumps(meta, indent=2) + "\n")
                else: z.writestr(name, zin.read(name))
        res.append(path)
    return res


def mark(page, box, text, kind="badge"):
    """Draw a numbered badge or an outline on the page (for annotated screenshots). box = CSS-px dict."""
    page.evaluate("""([b,t,k])=>{const d=document.createElement('div');d.className='__mark';
      d.style.cssText='position:fixed;z-index:99999;pointer-events:none;left:'+b.x+'px;top:'+b.y+'px;';
      if(k==='badge'){d.style.cssText+='width:22px;height:22px;border-radius:11px;background:#d92d20;color:#fff;font:600 13px/22px sans-serif;text-align:center;box-shadow:0 0 0 2px #fff;';d.textContent=t}
      else{d.style.cssText+='width:'+b.width+'px;height:'+b.height+'px;border:3px solid #d92d20;border-radius:8px;box-sizing:border-box;'}
      document.body.appendChild(d)}""", [box, text, kind])


def unmark(page):
    page.evaluate("document.querySelectorAll('.__mark').forEach(e=>e.remove())")


def row(page, source):
    return page.locator("table.h3ds-table tbody tr").filter(has=page.locator("td.h3ds-key", has_text=source)).first


def auth_state(p):
    """Log in once and save the session so recordings start signed in."""
    path = TMP / "state.json"
    b, ctx = browser(p, scale=1)
    pg = ctx.new_page(); login(pg); ctx.storage_state(path=str(path)); b.close()
    return str(path)


def record(p, name, fn, size=(1280, 720), max_s=40, speed=1.0, signed_in=True):
    """Run fn(page) in a signed-in context that records video; convert to MEDIA/<name>.mp4."""
    vdir = TMP / f"vid-{name}"
    if vdir.exists():
        shutil.rmtree(vdir)
    vdir.mkdir(parents=True)
    state = auth_state(p) if signed_in else None
    b = p.chromium.launch(channel="chrome")
    ctx = b.new_context(viewport={"width": size[0], "height": size[1]}, **({"storage_state": state} if state else {}),
                        record_video_dir=str(vdir), record_video_size={"width": size[0], "height": size[1]})
    page = ctx.new_page()
    fn(page)
    page.wait_for_timeout(500)
    ctx.close(); b.close()
    webm = sorted(vdir.glob("*.webm"))[-1]
    mp4(webm, out(name, "mp4"), max_s, speed)
    return out(name, "mp4")


def caption(page, text, ms=0):
    """Show a step label across the top of the page (for the walkthrough videos)."""
    page.evaluate("""(t)=>{let d=document.getElementById('__cap');if(!d){d=document.createElement('div');d.id='__cap';
      d.style.cssText='position:fixed;z-index:99999;left:50%;transform:translateX(-50%);top:8px;background:#101828;color:#fff;font:600 16px sans-serif;padding:8px 16px;border-radius:8px;pointer-events:none;box-shadow:0 2px 8px rgba(0,0,0,.3)';document.body.appendChild(d)}
      d.textContent=t}""", text)
    if ms:
        page.wait_for_timeout(ms)


def reset_node(mapping_file=None):
    """Recreate the four test-node containers empty (the node's own reset script), optionally with another mapping.yaml."""
    if mapping_file:
        shutil.copy(mapping_file, MAPPING)
    subprocess.run([str(NODE / "reset-test-node.sh")], check=True, capture_output=True)
    for _ in range(30):
        if sql("select 1") == "1":
            break
        time.sleep(2)


def load_batch(folder, import_page=None):
    """Copy every zip (and mapping.yaml) of a kit folder into the node."""
    clear_upload()
    for f in pathlib.Path(folder).glob("*.zip"):
        shutil.copy(f, UPLOAD / f.name)
    m = pathlib.Path(folder) / "mapping.yaml"
    if m.exists():
        shutil.copy(m, MAPPING)


def monitoring_rows():
    return sql("select source_key, data_status, coalesce(is_paused::text,''), coalesce(review_note,'') from heart360tk_reporting.import_source_control order by 1")


def last_runs(n=12):
    return sql(f"select source_key, status, left(coalesce(error_message,''),400) from heart360tk_reporting.import_run_log where log_type='leaf_node' order by id desc limit {n}")


def tree_search(page, text):
    open_location(page)
    box = page.get_by_placeholder("Search").first
    box.fill(text); page.wait_for_timeout(1500)


def tree_box(page, width=520):
    tree = page.locator('[data-testid="data-testid dashboard-row-wrapper-for-Change location"]').bounding_box()
    tog = page.locator('[data-testid="data-testid dashboard-row-toggle-for-Change location"]').bounding_box()
    b = union(tog, tree); b["width"] = width
    return b


def mon_page(page, filt=None):
    page.goto(MON + "&kiosk"); page.wait_for_selector("table.h3ds-table"); page.wait_for_timeout(2500)
    if filt:
        page.locator("button", has_text=re.compile(rf"^{filt}")).first.click()
        page.wait_for_timeout(1000)
    page.mouse.move(700, 4)


def table_clip(page, name, sources=None, header=True, outline_col=None, pad=4):
    """Clip the monitoring table header + the given source rows (or the whole table)."""
    ths = page.locator("table.h3ds-table th")
    if sources:   # hide every other row so the clip is the header plus the wanted rows
        page.evaluate("""(keep)=>{document.querySelectorAll('table.h3ds-table tbody tr').forEach(r=>{const k=r.querySelector('td.h3ds-key');
          if(!k||!keep.some(s=>k.textContent.trim()===s)) r.style.display='none'})}""", sources)
        page.wait_for_timeout(300)
    h = ths.first.bounding_box()
    if sources:
        rows = [row(page, s).bounding_box() for s in sources]
        y1 = max(r["y"] + r["height"] for r in rows)
    else:
        t = page.locator("div.h3ds-table-wrap").first.bounding_box(); y1 = t["y"] + t["height"]
    tb = page.locator("div.h3ds-table-wrap").first.bounding_box()
    if outline_col:
        c = ths.filter(has_text=outline_col).first.bounding_box()
        mark(page, {"x": c["x"] + 2, "y": h["y"] + 2, "width": c["width"] - 4, "height": y1 - h["y"] - 4}, "", "outline")
    clip_shot(page, name, {"x": tb["x"], "y": h["y"], "width": tb["width"], "height": y1 - h["y"]}, pad=pad)
    unmark(page)


def tree_clip_box(page, width=520):
    """From the 'Change location' heading down to the dashboard tabs."""
    tog = page.locator('[data-testid="data-testid dashboard-row-toggle-for-Change location"]').bounding_box()
    tab = page.get_by_role("tab", name="Hypertension").bounding_box()
    return {"x": tog["x"], "y": tog["y"], "width": width, "height": tab["y"] - tog["y"] - 4}


def treatment_mid(page):
    h3 = page.locator("h3", has_text="Treatment cascade").first.bounding_box()
    return h3["x"] - 30


def edit_zip(src, dst, fn):
    """Copy a zip, passing each member through fn(name, bytes) -> bytes (or None to drop it)."""
    import zipfile
    zin = zipfile.ZipFile(src)
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for n in zin.namelist():
            data = fn(n, zin.read(n))
            if data is not None:
                z.writestr(n, data)


def metric_count(like="screening.%"):
    return sql(f"select count(*) from heart360tk_reporting.indicator_metrics where indicator_key like '{like}'")


def wait_row(page, source, text, tries=30, pause=4000, filt=None):
    """Reload the monitoring page until the source's row shows `text`."""
    for _ in range(tries):
        page.reload(); page.wait_for_selector("table.h3ds-table"); page.wait_for_timeout(2500)
        r = row(page, source)
        if r.count() and text in r.inner_text():
            return True
        page.wait_for_timeout(pause)
    return False


def yaml_mock(page, old_tail, added):
    """Show a plain 'editor' view of mapping.yaml with the added lines highlighted (used in the walkthrough video)."""
    esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;")
    html = ("<body style='margin:0;background:#0f172a;color:#e2e8f0;font:15px/1.5 ui-monospace,Menlo,monospace;padding:70px 40px'>"
            "<div style='color:#94a3b8;margin-bottom:12px'>mapping.yaml</div><pre style='margin:0'>"
            + esc(old_tail) + "<span style='background:#14532d;color:#bbf7d0;display:block'>" + esc(added) + "</span></pre></body>")
    page.set_content(html)


def side_by_side(left, right, outname, ll, rl, gap=24, h=None):
    """Join two PNGs (paths) side by side with a text label above each."""
    from PIL import Image, ImageDraw, ImageFont
    a, b = Image.open(left).convert("RGB"), Image.open(right).convert("RGB")
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
    except Exception:
        font = ImageFont.load_default()
    top = 70
    W = a.width + b.width + gap * 3
    H = max(a.height, b.height) + top + gap
    c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
    c.paste(a, (gap, top)); c.paste(b, (a.width + 2 * gap, top))
    d.text((gap, 14), ll, fill=(16, 24, 40), font=font); d.text((a.width + 2 * gap, 14), rl, fill=(16, 24, 40), font=font)
    c.save(out(outname))
