#!/usr/bin/env python3
"""Branding shots: login before/after, the walkthrough video, top-left corner. Needs the node's grafana container to mount
<test node>/branding at /var/lib/grafana/branding (reset-test-node.sh does). Leaves the branding folder empty again at the end."""
import sys, pathlib, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import *
KITB = HERE / "branding-kit"
TITLE = "Example Health Dashboard"   # from branding-kit/text.env
TRIM = []; ONLY_VIDEO = "video" in sys.argv   # `04_branding.py video` re-records only the walkthrough

def trim_start(mp4_path, secs):
    tmp = mp4_path + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{secs:.2f}", "-i", mp4_path, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "30", "-preset", "slow", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, mp4_path)

def clear_branding():
    BRANDING.mkdir(exist_ok=True)
    for f in BRANDING.glob("*"): f.unlink()

def restart_grafana():
    subprocess.run(["docker", "restart", "h080-central-grafana"], capture_output=True)
    for _ in range(45):   # up to 90 s
        try:
            if "ok" in subprocess.run(["curl", "-s", BASE + "/api/health"], capture_output=True, text=True).stdout: break
        except Exception: pass
        time.sleep(2)
    time.sleep(3)

def login_shot(p, name, size=(1280, 800)):
    b, ctx = browser(p, size=size); page = ctx.new_page()
    page.goto(BASE + "/login"); page.wait_for_selector('input[name="user"]'); page.wait_for_timeout(1500)
    page.screenshot(path=out(name)); b.close()

def terminal(page, lines):
    html = ("<body style='margin:0;background:#111827;color:#e5e7eb;font:17px/1.7 ui-monospace,Menlo,monospace;padding:60px 48px'>"
            "<div style='color:#6b7280;margin-bottom:14px'>Terminal</div>" + "".join(f"<div>{l}</div>" for l in lines) + "</body>")
    page.set_content(html)

def main():
    clear_branding(); restart_grafana()
    with sync_playwright() as p:
        if not ONLY_VIDEO: login_shot(p, "branding-login-before")
        # video
        def fn(pg):
            t0 = time.time()
            cdp = pg.context.new_cdp_session(pg); cdp.send("Network.enable"); cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            pg.goto(BASE + "/login"); pg.wait_for_selector('input[name="user"]'); pg.wait_for_timeout(1500)
            TRIM.append(time.time() - t0)   # video frames before this are the blank page; cut them afterwards
            caption(pg, "Default login page", 3000)
            terminal(pg, ["$ ls branding/", "$ cp logo.svg favicon.png text.env branding/"]); caption(pg, "1  Copy logo.svg, favicon.png and text.env into branding/", 2500)
            for f in KITB.glob("*"): shutil.copy(f, BRANDING / f.name)
            terminal(pg, ["$ ls branding/", "favicon.png  logo.svg  text.env", "$ docker compose restart grafana"]); caption(pg, "2  Restart the dashboard", 500)
            restart_grafana()
            terminal(pg, ["$ ls branding/", "favicon.png  logo.svg  text.env", "$ docker compose restart grafana", " ✔ Container grafana  Started"]); caption(pg, "2  Restart the dashboard", 1500)
            cdp.send("Network.clearBrowserCache")   # hard reload: the browser would otherwise keep the old title
            for _ in range(10):   # reload until the branded login page is there (up to ~30 s)
                try:
                    pg.goto(BASE + "/login"); pg.wait_for_selector('input[name="user"]', timeout=3000); pg.reload(); pg.wait_for_timeout(1500)
                    if TITLE in pg.inner_text("body"): break
                except Exception: pass
                pg.wait_for_timeout(1000)
            caption(pg, "3  Refresh the browser: the new logo and title", 3000)
        print(record(p, "branding-walkthrough", fn, signed_in=False))
        trim_start(out("branding-walkthrough", "mp4"), TRIM[-1])
        if ONLY_VIDEO: return clear_branding(), restart_grafana()
        login_shot(p, "branding-login-after")
        # top-left corner after sign-in
        b, ctx = browser(p, size=(1440, 900)); page = ctx.new_page(); login(page)
        page.goto(DASH); page.wait_for_selector('section[data-testid^="data-testid Panel header"]'); page.wait_for_timeout(2500)
        title = page.title()
        page.screenshot(path=str(TMP / "_corner.png"), clip={"x": 0, "y": 0, "width": 420, "height": 130})
        b.close()
    from PIL import Image, ImageDraw, ImageFont
    corner = Image.open(TMP / "_corner.png").convert("RGB"); fav = Image.open(KITB / "favicon.png").convert("RGBA")
    S = corner.width / 420
    strip = Image.new("RGB", (corner.width, int(44 * S)), (222, 225, 230)); d = ImageDraw.Draw(strip)
    d.rounded_rectangle((int(8 * S), int(8 * S), int(260 * S), int(44 * S) + 10), radius=int(10 * S), fill="white")
    strip.paste(fav.resize((int(16 * S), int(16 * S))), (int(20 * S), int(18 * S)), fav.resize((int(16 * S), int(16 * S))))
    try: font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", int(13 * S))
    except Exception: font = ImageFont.load_default()
    d.text((int(44 * S), int(18 * S)), title[:28], fill=(30, 41, 59), font=font)
    c = Image.new("RGB", (corner.width, strip.height + corner.height)); c.paste(strip, (0, 0)); c.paste(corner, (0, strip.height))
    c.save(out("branding-top-left"))
    side_by_side(out("branding-login-before"), out("branding-login-after"), "branding-before-after", "Default", "Custom")
    # leave the node with default branding
    clear_branding(); restart_grafana()

main()
