#!/usr/bin/env python3
"""Draw the channel's brand kit from the saved profile.

  python3 brand.py --profile profile.json --out brand/

Writes:
  banner.png           2560x1440, words and photo inside the safe area
  banner-check.png     what computers, phones and TVs show (do not upload)
  profile-picture.png  800x800, safe when cropped to a circle
  watermark.png        150x150
Profile fields used: name, role, message, colors, and portrait or logo.
"""
import argparse, json, pathlib, sys, tempfile

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from render import browser, css, esc, show, theme

SAFE = (507, 508, 2053, 931)  # 1546x423 in the middle: visible on every device


def image(prof, key, base):
    f = prof.get(key)
    if not f:
        return None
    f = pathlib.Path(f).expanduser(); f = f if f.is_absolute() else base / f
    if not f.exists():
        raise SystemExit(f"{key} not found: {f}")
    i = Image.open(f)
    if key == "portrait" and (i.mode != "RGBA" or i.getchannel("A").getextrema()[0] > 0):
        raise SystemExit("the portrait needs a transparent background (PNG or WebP). Remove the background first, without changing the face.")
    return f.resolve().as_uri()


def initials(name):
    w = [x for x in name.replace("-", " ").split() if x[0].isalnum()]
    return (w[0][0] + (w[-1][0] if len(w) > 1 else "")).upper() if w else "?"


FIT = """()=>{const m=+document.querySelector('.in').dataset.w,o=[];
for(const e of document.querySelectorAll('.fit')){let s=+e.dataset.max;const lo=+e.dataset.min;e.style.fontSize=s+'px';
while(e.scrollWidth>m&&s>lo){s-=2;e.style.fontSize=s+'px'}if(e.scrollWidth>m)o.push('too long: '+e.innerText.slice(0,50)+' (use a shorter role or message, or set banner_name)')}
const b=document.querySelector('.in');if(b.scrollHeight>423)o.push('the words are taller than the safe area: shorten the message');return o}"""


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--profile", required=True); a.add_argument("--out", default="brand"); a = a.parse_args()
    pf = pathlib.Path(a.profile).resolve(); prof = json.loads(pf.read_text(encoding="utf-8")); c = theme(prof)
    name = prof.get("name") or sys.exit("the profile needs a name")
    man, logo = image(prof, "portrait", pf.parent), image(prof, "logo", pf.parent)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True); bad = []
    with tempfile.TemporaryDirectory() as t, sync_playwright() as p:
        tmp = pathlib.Path(t); pg = browser(p).new_page(viewport={"width": 2560, "height": 1440})
        # ---------- banner ----------
        pic, width = "", 1500
        align = "center" if not (man or logo) else "flex-start"
        if man:
            width = 1040
            pic = (f'<img src="{man}" style="position:absolute;left:1552px;top:510px;width:520px;filter:drop-shadow(0 0 14px rgba({c["t"]},.32));'
                   '-webkit-mask-image:linear-gradient(#000 80%,transparent 99%),linear-gradient(90deg,transparent 0,#000 14%,#000 86%,transparent);-webkit-mask-composite:source-in;mask-composite:intersect">')
        elif logo:
            width = 1100
            pic = f'<div style="position:absolute;left:1660px;top:540px;width:360px;height:360px;background:url({logo}) center/contain no-repeat"></div>'
        msg = str(prof.get("message", "")).strip()
        if len(msg) > 48 and "\n" not in msg:  # two even lines
            w = msg.split(); k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:])))) if len(w) > 1 else 1
            msg = " ".join(w[:k]) + "\n" + " ".join(w[k:])
        gx = 1100 if (man or logo) else 580
        body = (f'<body style="width:2560px;height:1440px"><div class=grid style="background-size:80px 80px;-webkit-mask-image:radial-gradient(ellipse 1500px 900px at 60% 50%,#000,transparent)"></div>'
                f'<div style="position:absolute;left:{gx}px;top:80px;width:1400px;height:1280px;background:radial-gradient(closest-side,rgba({c["a"]},.42),rgba({c["a"]},.14) 45%,transparent)"></div>{pic}'
                f'<div class=in data-w={width} style="position:absolute;left:520px;top:508px;width:{1520 if align == "center" else width}px;height:423px;display:flex;flex-direction:column;justify-content:center;align-items:{align};text-align:{"center" if align == "center" else "left"};white-space:nowrap">'
                f'<div class=fit data-max=120 data-min=64 style="font-family:J,I;font-weight:700;line-height:1;color:#fff;letter-spacing:-2px;max-width:100%">{esc(prof.get("banner_name") or name)}</div>'
                + (f'<div class=fit data-max=68 data-min=40 style="font-family:J,I;font-weight:700;line-height:1;color:{c["accent_text"]};margin-top:20px;max-width:100%">{esc(prof["role"])}</div>' if prof.get("role") else "")
                + (f'<div class=fit data-max=39 data-min=30 style="font-family:I;font-weight:500;line-height:1.36;color:#fff;margin-top:26px;white-space:pre;max-width:100%">{esc(msg)}</div>' if msg else "") + "</div>")
        show(pg, css(c) + body, tmp); bad += pg.evaluate(FIT)
        pg.screenshot(path=str(out / "banner.png")); b = Image.open(out / "banner.png").convert("RGB")
        if (out / "banner.png").stat().st_size > 5_900_000:
            (out / "banner.png").unlink(); b.save(out / "banner.jpg", quality=92)
        # ---------- check sheet ----------
        s = Image.new("RGB", (1320, 1180), "white"); d = ImageDraw.Draw(s)
        try:
            from PIL import ImageFont; f = ImageFont.load_default(size=22)
        except TypeError:
            f = None
        tv = b.resize((1280, 720), Image.LANCZOS); q = ImageDraw.Draw(tv); q.rectangle([v / 2 for v in SAFE], outline="#ff3b30", width=2)
        d.text((20, 10), "TV: the whole banner. Red box = safe area", fill="black", font=f); s.paste(tv, (20, 44))
        d.text((20, 780), "Computer: the middle strip", fill="black", font=f); s.paste(b.crop((0, 508, 2560, 931)).resize((1280, 212), Image.LANCZOS), (20, 812))
        d.text((20, 1036), "Phone: only the safe area", fill="black", font=f); s.paste(b.crop(SAFE).resize((380, 104), Image.LANCZOS), (20, 1068))
        s.save(out / "banner-check.png")
        # ---------- profile picture ----------
        pg.set_viewport_size({"width": 800, "height": 800})
        ring = " ".join(f"drop-shadow({x}px {y}px 0 {c['accent_text']})" for x, y in ((3, 0), (-3, 0), (0, 3), (0, -3)))
        if man:
            z = float(prof.get("portrait_zoom", 1)); w = 840 * z
            inner = f'<img src="{man}" style="position:absolute;left:{400-w/2}px;top:{880-w}px;width:{w}px;filter:{ring}">'
        elif logo:
            inner = f'<div style="position:absolute;inset:150px;background:url({logo}) center/contain no-repeat"></div>'
        else:
            inner = f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:700 290px/1 J;color:{c["accent_text"]};letter-spacing:-12px;padding-top:54px">{esc(initials(name))}</div>'
        glow = "" if man else f'<div style="position:absolute;inset:0;background:radial-gradient(circle,rgba({c["a"]},.30),transparent 68%)"></div>'
        show(pg, css(c) + f'<body style="width:800px;height:800px;background:{c["background"]}">{glow}{inner}', tmp)
        pg.screenshot(path=str(out / "profile-picture.png"))
        # ---------- watermark ----------
        pg.set_viewport_size({"width": 600, "height": 600})
        mark = (f'<div style="position:absolute;inset:110px;background:url({logo}) center/contain no-repeat"></div>' if logo else
                f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:700 240px/1 J;color:{c["on_accent"]};letter-spacing:-8px;padding-top:44px">{esc(initials(name))}</div>')
        show(pg, css(c) + f'<body style="width:600px;height:600px;background:transparent"><div style="position:absolute;inset:0;border-radius:50%;background:{c["background"] if logo else c["accent"]}"></div>{mark}', tmp)
        pg.screenshot(path=str(tmp / "w.png"), omit_background=True)
        Image.open(tmp / "w.png").resize((150, 150), Image.LANCZOS).save(out / "watermark.png")
    for x in bad: print("CHECK", x)
    print("done:", ", ".join(sorted(x.name for x in out.iterdir())))
    sys.exit(2 if bad else 0)


if __name__ == "__main__":
    main()
