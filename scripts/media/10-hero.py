#!/usr/bin/env python3
"""Docs hero and share image: a laptop and a phone showing the Hypertension dashboard.

  python3 10-hero.py [SOURCE_IMAGE]

SOURCE_IMAGE is Tony's dashboard screenshot (default: ../../../images/7.webp, 1920x1140, Hypertension tab with the
cascades, Patients protected, and the treatment outcomes). The laptop shows it whole; the phone screen is built from
crops of the same image, stacked the way the dashboard reflows on a phone.

Writes to ../hero/:
  hero.png        1600x1000, transparent background (for the Starlight home hero)
  hero@2x.png     3200x2000, the same at scale 2
  hero-light.png  1600x1000 on the soft light background
  og-image.png    1200x630, title and logo on the left, the devices on the right
  source.png, phone-screen.png, crops/*.png   the raw material
No text is added to hero*.png; og-image.png has the title only.
"""
import sys, pathlib, base64
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
WEB = HERE.parent
OUT = WEB / "hero"; CROPS = OUT / "crops"; BUILD = OUT / "_build"
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else WEB.parent.parent.parent / "images/7.webp"
LOGO = pathlib.Path("/Users/tony/Documents/GitHub/experimental-hearts360-toolkit-docs/public/hearts360-icon.svg")
for d in (OUT, CROPS, BUILD):
    d.mkdir(parents=True, exist_ok=True)

src = Image.open(SRC).convert("RGB")
src.save(OUT / "source.png")
PAGE_BG = "#%02x%02x%02x" % src.getpixel((10, 170))

# Crops of the source (x0, y0, x1, y1), in the order the phone shows them.
CROP = {
    "location":  (20, 6, 600, 52),       # "Change location" row
    "tabs":      (20, 62, 600, 118),     # Hypertension | Diabetes | Overdue list | Protocol ad...
    "overview":  (20, 130, 600, 166),    # "Overview indicators" row header
    "protected": (1289, 178, 1900, 627), # Patients protected card (with its own border)
    "program":   (20, 640, 600, 674),    # "Program management indicators" row header
    "outcomes":  (58, 698, 634, 740),    # "Hypertension treatment outcomes (i)"
    "controlled": (58, 784, 654, 1140),  # BP controlled 56% + chart
    "uncontrolled": (673, 784, 1269, 1140),  # BP not controlled 22% + chart (continues below the fold)
}
for name, box in CROP.items():
    src.crop(box).save(CROPS / f"{name}.png")


def uri(p):
    return "data:image/png;base64," + base64.b64encode(pathlib.Path(p).read_bytes()).decode()


LOGO_SVG = LOGO.read_text()
K = 0.55   # phone: source px -> phone CSS px (about 14 px body text on a 390 px wide phone)
PW, PH = 330, 715  # phone screen, CSS px (19.5:9)


def img(name, w=None):
    x0, y0, x1, y1 = CROP[name]
    w = w or round((x1 - x0) * K)
    return f'<img src="{uri(CROPS / (name + ".png"))}" style="display:block;width:{w}px">'


ICONS = """
<svg width="18" height="12" viewBox="0 0 18 12"><g fill="#111"><rect x="0" y="8" width="3" height="4" rx="1"/><rect x="5" y="5.5" width="3" height="6.5" rx="1"/>
<rect x="10" y="3" width="3" height="9" rx="1"/><rect x="15" y="0" width="3" height="12" rx="1"/></g></svg>
<svg width="16" height="12" viewBox="0 0 16 12"><path fill="#111" d="M8 2.2c2.3 0 4.4.9 6 2.4l1.3-1.4A10.6 10.6 0 0 0 8 .3 10.6 10.6 0 0 0 .7 3.2L2 4.6a8.6 8.6 0 0 1 6-2.4zm0 3.7c1.3 0 2.5.5 3.4 1.3l1.3-1.4A6.7 6.7 0 0 0 8 4a6.7 6.7 0 0 0-4.7 1.8l1.3 1.4C5.5 6.4 6.7 5.9 8 5.9zm0 3.6c.5 0 .9.2 1.2.5L8 11.6 6.8 10c.3-.3.7-.5 1.2-.5z"/></svg>
<span style="display:inline-flex;align-items:center;gap:1px"><span style="width:23px;height:11px;border:1.2px solid rgba(0,0,0,.4);border-radius:3.5px;padding:1px;box-sizing:border-box;display:inline-block">
<span style="display:block;width:78%;height:100%;background:#111;border-radius:1.5px"></span></span><span style="width:1.5px;height:4px;background:rgba(0,0,0,.4);border-radius:0 1px 1px 0"></span></span>"""

PHONE_SCREEN = f"""
<div class="pscreen">
  <div class="status"><div class="icons">{ICONS}</div></div>
  <div class="appbar">
    <div class="burger"><i></i><i></i><i></i></div>
    <div class="plogo">{LOGO_SVG}</div>
    <div class="spacer"></div>
    <div class="sicon"><svg width="16" height="16" viewBox="0 0 16 16"><circle cx="7" cy="7" r="5" fill="none" stroke="#6b6f76" stroke-width="1.6"/><path d="M11 11l3.5 3.5" stroke="#6b6f76" stroke-width="1.6" stroke-linecap="round"/></svg></div>
    <div class="avatar"></div>
  </div>
  <div class="scroll">
    <div class="row">{img("location", 318)}</div>
    <div class="row">{img("tabs", 318)}</div>
    <div class="row">{img("overview", 318)}</div>
    <div class="card-crop">{img("protected", 318)}</div>
    <div class="row" style="margin-top:6px">{img("program", 318)}</div>
    <div class="panel">{img("outcomes", 316)}{img("controlled", 316)}<div style="height:18px;border-bottom:1px solid #f1f1f2;margin:0 8px 10px"></div>{img("uncontrolled", 316)}</div>
  </div>
  <div class="homebar"></div>
</div>"""

# Natural size of the device group (CSS px). The laptop screen keeps the source's aspect ratio.
SW = 1180; SH = round(SW * src.height / src.width)
LID_W, LID_H = SW + 32, SH + 22 + 26
GROUP_W, GROUP_H = 1490, 815
PHONE_SCALE = 0.82

DEVICES = f"""
<div class="group" style="width:{GROUP_W}px;height:{GROUP_H}px">
  <div class="lshadow"></div>
  <div class="lid" style="left:74px;top:0;width:{LID_W}px;height:{LID_H}px">
    <div class="cam"></div>
    <div class="lscreen" style="width:{SW}px;height:{SH}px"><img src="{uri(OUT / 'source.png')}" style="width:{SW}px;height:{SH}px;display:block"><div class="glare"></div></div>
  </div>
  <div class="hinge" style="left:{74 + 40}px;top:{LID_H}px;width:{LID_W - 80}px"></div>
  <div class="base" style="left:0;top:{LID_H + 4}px;width:{74 * 2 + LID_W}px"><div class="notch"></div></div>
  <div class="pshadow" style="left:{1212}px;top:{GROUP_H - 30}px"></div>
  <div class="phone" style="left:1200px;top:{GROUP_H - round((PH + 24) * PHONE_SCALE)}px;transform:scale({PHONE_SCALE})">
    <div class="btn b1"></div><div class="btn b2"></div><div class="btn b3"></div><div class="btn b4"></div>
    <div class="pbody">{PHONE_SCREEN}<div class="island"></div></div>
  </div>
</div>"""

CSS = f"""
*{{box-sizing:border-box}} html,body{{margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","Inter","Segoe UI",sans-serif;-webkit-font-smoothing:antialiased}}
.bg{{position:absolute;inset:0;overflow:hidden;background:linear-gradient(135deg,#fbfcff 0%,#f4f6fa 45%,#f2f4f8 100%)}}
.bg:before{{content:"";position:absolute;width:62%;height:70%;left:-8%;top:-18%;background:radial-gradient(closest-side,rgba(49,113,227,.10),rgba(49,113,227,0));filter:blur(10px)}}
.bg:after{{content:"";position:absolute;width:70%;height:80%;right:-15%;bottom:-30%;background:radial-gradient(closest-side,rgba(110,130,170,.13),rgba(110,130,170,0))}}
.group{{position:absolute}}
.lid{{position:absolute;border-radius:22px 22px 6px 6px;padding:22px 16px 26px;
  background:linear-gradient(180deg,#26272b,#141518);box-shadow:inset 0 0 0 1.5px #3b3d43,inset 0 0 0 3px #0c0c0e}}
.cam{{position:absolute;left:50%;top:9px;width:6px;height:6px;margin-left:-3px;border-radius:50%;background:#2c3440;box-shadow:inset 0 0 0 1.5px #10141a}}
.lscreen{{position:relative;overflow:hidden;border-radius:3px;background:{PAGE_BG}}}
.glare{{position:absolute;inset:0;background:linear-gradient(115deg,rgba(255,255,255,.10) 0%,rgba(255,255,255,0) 38%)}}
.hinge{{position:absolute;height:6px;background:linear-gradient(180deg,#5c5e63,#2a2b2f);border-radius:0 0 4px 4px}}
.base{{position:absolute;height:22px;border-radius:2px 2px 18px 18px/2px 2px 14px 14px;
  background:linear-gradient(180deg,#eceef1 0%,#d7d9de 40%,#b6b9c0 82%,#8f939b 100%);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.9),0 1px 0 rgba(0,0,0,.08)}}
.notch{{position:absolute;left:50%;top:0;width:180px;margin-left:-90px;height:8px;border-radius:0 0 10px 10px;
  background:linear-gradient(180deg,#b9bcc3,#d5d7dc)}}
.lshadow{{position:absolute;left:30px;right:200px;top:{LID_H + 10}px;height:40px;border-radius:50%;
  background:radial-gradient(closest-side,rgba(20,25,35,.35),rgba(20,25,35,0));filter:blur(8px)}}
.pshadow{{position:absolute;width:270px;height:46px;border-radius:50%;
  background:radial-gradient(closest-side,rgba(20,25,35,.38),rgba(20,25,35,0));filter:blur(9px)}}
.phone{{position:absolute;width:{PW + 24}px;height:{PH + 24}px;transform-origin:0 0}}
.pbody{{position:absolute;inset:0;border-radius:58px;padding:12px;background:#0d0d0f;
  box-shadow:inset 0 0 0 2px #7e8188,inset 0 0 0 3.5px #2a2b2e,0 30px 60px -18px rgba(20,25,40,.45),0 12px 24px -10px rgba(20,25,40,.30)}}
.btn{{position:absolute;width:4px;background:linear-gradient(90deg,#5a5c61,#8c8f95);border-radius:2px}}
.b1{{left:-3px;top:118px;height:30px}} .b2{{left:-3px;top:168px;height:58px}} .b3{{left:-3px;top:238px;height:58px}} .b4{{right:-3px;top:190px;height:92px}}
.island{{position:absolute;left:50%;top:23px;width:104px;height:30px;margin-left:-52px;border-radius:16px;background:#000}}
.pscreen{{position:relative;width:{PW}px;height:{PH}px;border-radius:46px;overflow:hidden;background:{PAGE_BG}}}
.status{{height:50px;background:#fff;display:flex;align-items:center;justify-content:flex-end;padding:6px 26px 0}}
.icons{{display:flex;gap:6px;align-items:center}}
.appbar{{height:42px;background:#fff;border-bottom:1px solid #e6e7ea;display:flex;align-items:center;gap:10px;padding:0 14px}}
.burger{{display:flex;flex-direction:column;gap:3.5px}} .burger i{{display:block;width:16px;height:2px;border-radius:1px;background:#4b4f57}}
.plogo svg{{width:24px;height:24px;display:block}}
.spacer{{flex:1}} .sicon{{display:flex}}
.avatar{{width:22px;height:22px;border-radius:50%;background:linear-gradient(135deg,#c8325e,#8b1d44)}}
.scroll{{padding:4px 6px 0}}
.row{{margin:0 0 1px}}
.card-crop{{margin:4px 0 2px}}
.panel{{margin-top:4px;background:#fff;border:1px solid #e9e9ea;border-radius:7px;overflow:hidden;padding:2px 0 0}}
.homebar{{position:absolute;left:50%;bottom:8px;width:120px;height:5px;margin-left:-60px;border-radius:3px;background:#111}}
"""


def page_html(body, w, h):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body style='width:{w}px;height:{h}px;position:relative;overflow:hidden'>{body}</body></html>"


HERO_W, HERO_H = 1600, 1000
hero_group = f'<div style="position:absolute;left:{(HERO_W - GROUP_W) // 2}px;top:84px">{DEVICES}</div>'

OG_W, OG_H = 1200, 630
og_s = min(690 / GROUP_W, 480 / GROUP_H)
og_left = OG_W - 40 - round(GROUP_W * og_s)
og_top = round((OG_H - GROUP_H * og_s) / 2) - 8
OG = f"""<div class="bg"></div>
<div style="position:absolute;left:0;top:0;bottom:0;width:14px;background:#3171E3"></div>
<div style="position:absolute;left:66px;top:0;bottom:0;width:400px;display:flex;flex-direction:column;justify-content:center">
  <div style="width:84px;height:84px;margin-bottom:28px">{LOGO_SVG.replace('width="370" height="370"', 'width="84" height="84"')}</div>
  <div style="font-size:52px;line-height:1.04;font-weight:800;letter-spacing:-1.2px;color:#16181d">HEARTS360<br>Toolkit</div>
  <div style="font-size:52px;line-height:1.1;font-weight:800;letter-spacing:-1.2px;color:#3171E3;margin-top:2px">Documentation</div>
</div>
<div style="position:absolute;left:{og_left}px;top:{og_top}px;transform:scale({og_s:.4f});transform-origin:0 0">{DEVICES}</div>"""

phone_only = f'<div style="position:absolute;left:0;top:0">{PHONE_SCREEN}</div>'

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")

    def render(html, w, h, path, scale=1, transparent=False):
        f = BUILD / (pathlib.Path(path).stem + ".html"); f.write_text(page_html(html, w, h))
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=scale)
        pg = ctx.new_page(); pg.goto(f.as_uri()); pg.wait_for_timeout(600)
        pg.screenshot(path=str(path), omit_background=transparent)
        ctx.close()

    render(hero_group, HERO_W, HERO_H, OUT / "hero.png", transparent=True)
    render(hero_group, HERO_W, HERO_H, OUT / "hero@2x.png", scale=2, transparent=True)
    render('<div class="bg"></div>' + hero_group, HERO_W, HERO_H, OUT / "hero-light.png")
    render(OG, OG_W, OG_H, OUT / "og-image.png")
    render(phone_only, PW, PH, OUT / "phone-screen.png", scale=2)
    b.close()
print("written to", OUT)
