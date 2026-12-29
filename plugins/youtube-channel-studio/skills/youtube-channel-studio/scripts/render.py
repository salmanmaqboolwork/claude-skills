#!/usr/bin/env python3
"""Draw YouTube thumbnails (1280x720) from a spec file and a brand profile.

  python3 render.py spec.json --profile profile.json --out out/

Writes out/<name>.png, out/<name>.jpg (upload this one) and out/preview.png
(all designs numbered, to show the channel owner). See references/spec.md.
Needs: pillow, numpy, playwright, and Chrome or Chromium.
"""
import argparse, html, json, math, pathlib, shutil, sys, tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets/fonts"
W, H = 1280, 720
COLORS = dict(background="#050807", accent="#17d16d", accent_text="#31fa8e",
              accent_dark="#0b7a3e", grid="#08381f", ink="#0b0f0d", card="#f4f8f6")
esc = lambda s: html.escape(str(s), quote=True)


class SpecError(SystemExit):
    pass


# ---------- colour helpers ----------
def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(h):
    v = [(c / 255 / 12.92) if c / 255 <= .03928 else ((c / 255 + .055) / 1.055) ** 2.4 for c in rgb(h)]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def mix(a, b, t):
    return "#%02x%02x%02x" % tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(a), rgb(b)))


def theme(profile):
    given = {k: v.lower() for k, v in (profile.get("colors") or {}).items() if v}
    c = {**COLORS, **given}
    # An owner may give one accent only: derive the rest so the set stays in one family.
    if "accent" in given:
        if "accent_text" not in given:
            t = given["accent"]
            while contrast(t, c["background"]) < 7 and t != "#ffffff":
                t = mix(t, "#ffffff", .12)
            c["accent_text"] = t
        if "accent_dark" not in given:
            t = given["accent"]
            while contrast(t, "#ffffff") < 5:
                t = mix(t, "#000000", .1)
            c["accent_dark"] = t
        if "grid" not in given:
            c["grid"] = mix(c["background"], c["accent"], .25)
    c["on_accent"] = c["ink"] if contrast(c["ink"], c["accent"]) >= contrast("#ffffff", c["accent"]) else "#ffffff"
    c["on_accent_text"] = c["ink"] if contrast(c["ink"], c["accent_text"]) >= 4 else "#ffffff"
    c["soft"] = mix("#ffffff", c["accent"], .17)
    c["a"] = ",".join(map(str, rgb(c["accent"])))
    c["t"] = ",".join(map(str, rgb(c["accent_text"])))
    if contrast(c["accent_text"], c["background"]) < 4.5:
        print("WARNING: accent_text is hard to read on the background")
    return c


# ---------- style sheet: the look itself ----------
def css(c):
    u = lambda f: (FONTS / f).as_uri()
    return f"""<meta charset=utf-8><style>
@font-face{{font-family:J;font-weight:700;src:url({u('josefin-sans-latin-ext-700-normal.woff2')});unicode-range:U+0100-02AF,U+1E00-1EFF}}
@font-face{{font-family:J;font-weight:700;src:url({u('josefin-sans-latin-700-normal.woff2')});unicode-range:U+0000-00FF,U+2000-206F,U+20AC,U+2122}}
@font-face{{font-family:I;font-weight:500;src:url({u('inter-latin-ext-500-normal.woff2')});unicode-range:U+0100-02AF,U+1E00-1EFF}}
@font-face{{font-family:I;font-weight:500;src:url({u('inter-latin-500-normal.woff2')});unicode-range:U+0000-00FF,U+2000-206F,U+20AC,U+2122}}
@font-face{{font-family:I;font-weight:600;src:url({u('inter-latin-ext-600-normal.woff2')});unicode-range:U+0100-02AF,U+1E00-1EFF}}
@font-face{{font-family:I;font-weight:600;src:url({u('inter-latin-600-normal.woff2')});unicode-range:U+0000-00FF,U+2000-206F,U+20AC,U+2122}}
*{{margin:0;box-sizing:border-box}}
body{{background:{c['background']};overflow:hidden;position:relative;width:1280px;height:720px}}
.grid{{position:absolute;inset:0;background-image:linear-gradient({c['grid']} 1px,transparent 1px),linear-gradient(90deg,{c['grid']} 1px,transparent 1px);background-size:64px 64px;opacity:.38}}
.glow{{position:absolute;left:400px;top:-200px;width:1120px;height:1120px;background:radial-gradient(closest-side,rgba({c['a']},.75),rgba({c['a']},.26) 52%,transparent)}}
.txt{{position:absolute;left:60px;top:0;height:720px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;z-index:3}}
.pill{{font-family:J,I,sans-serif;font-weight:700;background:{c['accent']};color:{c['on_accent']};font-size:30px;line-height:1;padding:19px 26px 11px;border-radius:99px;margin-bottom:38px;white-space:nowrap}}
.h{{font-family:J,I,sans-serif;font-weight:700;line-height:1;white-space:nowrap;color:#fff;letter-spacing:-2px;margin-bottom:2px}}.g{{color:{c['accent_text']}}}
.wrap{{position:absolute;width:534px;height:524px;z-index:2}}
.card{{position:absolute;left:0;top:0;width:534px;height:524px;background:{c['card']};border-radius:26px;box-shadow:0 0 0 2px rgba({c['t']},.5),0 30px 80px rgba(0,0,0,.7);overflow:hidden;font-family:I,sans-serif;color:{c['ink']}}}
.bar{{height:46px;background:{c['ink']};display:flex;align-items:center;gap:10px;padding-left:22px}}.bar i{{width:13px;height:13px;border-radius:9px;background:#53635b}}.bar i:first-child{{background:{c['accent']}}}
.b{{padding:22px 26px;display:flex;flex-direction:column;gap:12px;height:478px}}
.t{{font-size:31px;font-weight:600;line-height:1.1;margin-bottom:4px;white-space:nowrap}}
.r{{display:flex;align-items:center;gap:16px;background:#fff;border:1.5px solid #dfe8e3;border-radius:16px;flex:1;max-height:86px;padding:0 20px;font-size:27px;font-weight:600;white-space:nowrap}}
.r em{{font-style:normal;font-size:21px;font-weight:500;color:#53635b;display:block}}
.k{{margin-left:auto;font-size:22px;padding:9px 16px;border-radius:99px;font-weight:600;white-space:nowrap}}
.good{{background:{c['soft']};color:{c['accent_dark']}}}.wait{{background:#ffe9c2;color:#8a5200}}.idle{{background:#e6ece9;color:#53635b}}.bad{{background:#ffd9d4;color:#a3241b}}
.pl{{margin-left:auto}}.row{{display:flex;gap:10px}}.row .st{{flex:1}}
.st{{background:#fff;border:1.5px solid #dfe8e3;border-radius:16px;padding:12px 16px;white-space:nowrap}}.st small{{display:block;font-size:20px;font-weight:500;color:#53635b}}.st b{{font-size:36px;font-weight:600;letter-spacing:-1px}}
.dk{{background:{c['ink']};border-color:{c['ink']};color:#fff}}.dk small{{color:#b9c9c0}}.dk b,.dk .pl{{color:{c['accent_text']}}}
.chip{{position:absolute;bottom:-26px;right:-22px;background:{c['accent_text']};color:{c['on_accent_text']};font-family:J,I;font-weight:700;font-size:30px;padding:21px 26px 13px;border-radius:18px;box-shadow:0 12px 40px rgba(0,0,0,.6);z-index:4;line-height:1;white-space:nowrap}}
.float{{position:absolute;z-index:4;background:#fff;border-radius:18px;padding:15px 22px 15px 16px;font:600 28px I;color:{c['ink']};display:flex;gap:12px;align-items:center;white-space:nowrap;box-shadow:0 14px 40px rgba(0,0,0,.6)}}
/* A: words left, straight image right   B: mirror
   E: words low left, tilted image right  F: words high right, tilted image left */
.A .wrap{{left:690px;top:96px;transform:perspective(1600px) rotateY(-7deg);transform-origin:left center}}
.B .wrap{{left:56px;top:96px;transform:perspective(1600px) rotateY(7deg)}}.B .txt{{left:652px}}
.E .txt{{justify-content:flex-end;height:660px}}.E .wrap{{left:716px;top:80px;transform:rotate(5deg) scale(1.06)}}
.F .txt{{left:auto;right:60px;align-items:flex-end;justify-content:flex-start;top:62px}}.F .wrap{{left:38px;top:112px;transform:rotate(-5deg) scale(1.06)}}.F .chip{{bottom:-52px}}
.B .glow,.F .glow{{left:-260px}}
.flat .wrap{{transform:none!important}}
</style>"""


FIT = """(L)=>{const W=[...document.querySelectorAll('.w')],G=document.querySelector('.g');
const w=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().width};
const set=(e,s)=>e.style.fontSize=s+'px';[...W,G].forEach(e=>set(e,100));const m=document.querySelector('.sub')?690:(L=='A'||L=='B')?572:575;
const f=es=>Math.min(122,...es.map(e=>100*m/w(e)));const a=f(W);W.forEach(e=>set(e,a));
const g=Math.min(f([G]),Math.max(a*1.25,100));set(G,g);return [a|0,g|0]}"""
OVER = """()=>{const o=[];for(const e of document.querySelectorAll('.b *')){if(e.closest('svg'))continue;
if(e.clientWidth&&e.scrollWidth>e.clientWidth+2)o.push('too wide: '+e.innerText.slice(0,40))}
for(const b of document.querySelectorAll('.b'))if(b.scrollHeight>b.clientHeight+2)o.push('too many rows for this card');
for(const r of document.querySelectorAll('.r')){const k=r.querySelector('.k,.pl');if(k&&k.getBoundingClientRect().right>r.getBoundingClientRect().right+1)o.push('too wide: '+r.innerText.replace(/\\n/g,' ').slice(0,40))}
const p=document.querySelector('.pill');if(p&&p.getBoundingClientRect().width>590)o.push('label too long: '+p.innerText);return [...new Set(o)]}"""


# ---------- card content ----------
def icon(ok, c):
    d = "M10 17l5 5 9-10" if ok else "M11 11l12 12M23 11l-12 12"
    return (f'<svg width=34 height=34 style="vertical-align:middle"><circle cx=17 cy=17 r=16 fill="{c["accent"] if ok else "#e5484d"}"/>'
            f'<path d="{d}" fill=none stroke="#fff" stroke-width=4 stroke-linecap=round stroke-linejoin=round /></svg>')


def cell(v, c):
    return icon(v, c) if isinstance(v, bool) else esc(v)


def block(b, c):
    k = b.get("type", "row")
    if k == "title":
        return f'<div class=t>{esc(b["text"])}</div>'
    if k == "row":
        tone = b.get("tone", "good")
        if tone not in ("good", "wait", "idle", "bad"):
            raise SpecError(f"tone must be good, wait, idle or bad, not {tone!r}")
        sub = f'<em>{esc(b["note"])}</em>' if b.get("note") else ""
        tag = f'<span class="k {tone}">{esc(b["tag"])}</span>' if b.get("tag") else ""
        return f'<div class=r><div>{esc(b["label"])}{sub}</div>{tag}</div>'
    if k == "value":
        return f'<div class="r{" dk" if b.get("strong") else ""}">{esc(b["label"])}<span class=pl>{esc(b["value"])}</span></div>'
    if k == "stats":
        return '<div class=row>' + "".join(f'<div class="st{" dk" if i == 0 else ""}"><small>{esc(l)}</small><b>{esc(v)}</b></div>'
                                          for i, (l, v) in enumerate(b["items"])) + "</div>"
    if k == "bars":
        v = b["values"]; n = len(v); w = 482 / n; h = 186; top = max(v)
        return f'<svg width=482 height={h}>' + "".join(
            f'<rect x={i*w+5:.0f} y={h-3-x/top*(h-8):.0f} width={w-12:.0f} height={x/top*(h-8):.0f} rx=7 fill="{c["accent"] if i == n-1 else "#b9c9c0"}"/>'
            for i, x in enumerate(v)) + f'<path d="M0 {h-1}H482" stroke="#cfdad4" stroke-width=3 /></svg>'
    if k == "line":
        v = b["values"]; lo, hi = min(v), max(v); n = len(v) - 1
        pts = [(6 + i / n * 464, 196 - (x - lo) / ((hi - lo) or 1) * 172) for i, x in enumerate(v)]
        d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        return (f'<svg width=482 height=226><path d="M0 60H482M0 115H482M0 170H482" stroke="#dfe8e3" stroke-width=2 />'
                f'<path d="{d}V222H6Z" fill="{c["accent"]}" opacity=.18 /><path d="{d}" fill=none stroke="{c["accent"]}" stroke-width=9 stroke-linecap=round stroke-linejoin=round />'
                f'<circle cx={pts[-1][0]:.0f} cy={pts[-1][1]:.0f} r=11 fill="{c["accent_dark"]}"/><path d="M0 224H482" stroke="#cfdad4" stroke-width=3 /></svg>')
    if k == "table":
        rows = [b["head"]] + b["rows"]; cols = b.get("widths") or ("1.7fr " + "1fr " * (len(b["head"]) - 1))
        o = f'<div style="flex:1;display:flex;flex-direction:column;background:#fff;border:1.5px solid #dfe8e3;border-radius:16px;overflow:hidden;font-size:{b.get("size", 25)}px;font-weight:600">'
        for i, q in enumerate(rows):
            bg = f'background:{c["ink"]};color:#fff;' if i == 0 else (f'background:{c["soft"]};' if b.get("total") and i == len(rows) - 1 else "")
            o += f'<div style="flex:1;display:grid;grid-template-columns:{cols};align-items:center;padding:0 16px;white-space:nowrap;{bg}{"border-top:1.5px solid #dfe8e3" if i > 1 else ""}">' + \
                 "".join(f'<span style="{"text-align:center" if j else ""}">{cell(v, c)}</span>' for j, v in enumerate(q)) + "</div>"
        return o + "</div>"
    if k == "flow":
        o = '<div style="display:flex;flex-direction:column;flex:1;justify-content:space-between">'
        for i, (l, s) in enumerate(b["steps"]):
            if i:
                o += f'<svg width=482 height=26><path d="M241 0V19M231 11l10 11 10-11" stroke="{c["accent"]}" stroke-width=5 fill=none stroke-linecap=round stroke-linejoin=round /></svg>'
            o += f'<div class=r style="max-height:none">{esc(l)}<span class="k good">{esc(s)}</span></div>'
        return o + "</div>"
    if k == "board":
        o = '<div style="display:flex;gap:12px;flex:1">'
        for i, (t, items) in enumerate(b["columns"]):
            last = i == len(b["columns"]) - 1
            o += f'<div style="flex:1;background:#e3ebe7;border-radius:14px;padding:14px 10px"><div style="font-size:23px;font-weight:600;margin:0 4px 12px;white-space:nowrap">{esc(t)}</div>' + \
                 "".join(f'<div style="background:{c["accent"] if last else "#fff"};color:{c["on_accent"] if last else c["ink"]};border-radius:11px;padding:15px 12px;font-size:25px;font-weight:600;margin-bottom:10px;white-space:nowrap">{esc(x)}</div>' for x in items) + "</div>"
        return o + "</div>"
    raise SpecError(f"unknown block type {k!r}")


# ---------- photos ----------
def load(p, base):
    f = pathlib.Path(p["file"]).expanduser()
    f = f if f.is_absolute() else base / f
    if not f.exists():
        raise SpecError(f"photo not found: {f}")
    i = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    if min(i.size) < 700:
        print(f"WARNING: {f.name} is only {i.width}x{i.height}. Use a photo at least 2000 px wide.")
    if p.get("flip"):
        i = ImageOps.mirror(i)
    if p.get("rotate"):
        i = i.rotate(p["rotate"], expand=True)
    return i


def tone(i, p, b):
    return ImageEnhance.Color(ImageEnhance.Brightness(i).enhance(p.get("brightness", b))).enhance(1.1)


def big_photo(p, side, base, tmp):
    """Full-height photo that fades into the dark side."""
    i = tone(load(p, base), p, 1.1)
    w = p.get("width", 820); h = round(H * p.get("zoom", 1))
    if i.width * h / i.height < w:
        h = math.ceil(w * i.height / i.width)
    i = i.resize((round(i.width * h / i.height), h), Image.LANCZOS)
    a = int(p.get("focus_x", .5) * (i.width - w)); t = int(p.get("focus_y", .5) * (h - H))
    i = i.crop((a, t, a + w, t + H))
    m = np.clip((w - np.arange(w)) / 300, 0, 1) ** 1.3
    if side == "right":
        m = m[::-1]
    i.putalpha(Image.fromarray(np.tile(m * 255, (H, 1)).astype(np.uint8)))
    f = tmp / "big.png"; i.save(f)
    return f'<img src="{f.as_uri()}" style="position:absolute;{side}:0;top:0">'


def crop(p, w, h, base, tmp, name, b=1.1):
    i = ImageOps.fit(tone(load(p, base), p, b), (w * 2, h * 2), Image.LANCZOS, bleed=0,
                     centering=(p.get("focus_x", .5), p.get("focus_y", .5))) if p.get("zoom", 1) <= 1 else None
    if i is None:
        s = tone(load(p, base), p, b); z = p["zoom"]
        k = min(s.width / w, s.height / h) / z; cw, ch = w * k, h * k
        x = p.get("focus_x", .5) * (s.width - cw); y = p.get("focus_y", .5) * (s.height - ch)
        i = s.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((w * 2, h * 2), Image.LANCZOS)
    f = tmp / f"{name}.png"; i.save(f)
    return f.as_uri()


# ---------- phone in a real hand ----------
def phone(d, page, c, tmp):
    s = d["screen"]; k = s.get("type", "chat"); base = f'margin:0;width:600px;height:1300px;'
    if k == "call":
        wave = "".join(f'<rect x={i*22} y={75-h/2} width=12 height={h} rx=6 fill="{c["accent_text"]}"/>' for i, h in enumerate([30, 56, 100, 64, 138, 88, 150, 100, 142, 76, 116, 56, 86, 34]))
        dot = lambda f, r, t: (f'<div style="width:135px;height:135px;border-radius:99px;background:{f};display:flex;align-items:center;justify-content:center"><svg width=70 height=70 viewBox="0 0 24 24" fill="{t}" style="transform:rotate({r}deg)">'
                               '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg></div>')
        body = (f'<div style="{base}background:linear-gradient({c["accent_dark"]},{mix(c["background"], c["accent"], .06)} 80%);display:flex;flex-direction:column;align-items:center;font-family:I;color:#fff">'
                f'<div style="margin-top:150px;font-size:42px;font-weight:500;color:#dfe8e3">{esc(s.get("top", "Incoming call"))}</div><div style="font-size:66px;font-weight:600;margin-top:8px;white-space:nowrap">{esc(s["name"])}</div>'
                f'<div style="margin-top:70px;font-size:46px;font-weight:600;color:{c["on_accent_text"]};background:{c["accent_text"]};border-radius:99px;padding:18px 44px;white-space:nowrap">{esc(s["status"])}</div>'
                f'<svg width=300 height=150 style="margin-top:80px;transform:scale(1.45)">{wave}</svg><div style="font-size:66px;font-weight:600;margin-top:70px">{esc(s.get("time", "02:14"))}</div>'
                f'<div style="display:flex;gap:110px;margin-top:80px">{dot("#e5484d", 135, "#fff")}{dot(c["accent"], 0, c["on_accent"])}</div></div>')
    elif k == "chat":
        o = f'<div style="{base}background:#fff;display:flex;flex-direction:column;font-family:I;color:{c["ink"]}"><div style="text-align:center;margin-top:112px;font-size:52px;font-weight:600">{esc(s["name"])}</div>'
        for m in s["messages"]:
            who = m.get("from", "them")
            if who == "draft":
                o += (f'<div style="margin:40px 28px 0;border-radius:42px;padding:7px;background:linear-gradient(120deg,{c["accent_text"]},{c["accent_dark"]})"><div style="background:#fff;border-radius:36px;padding:26px 30px;font-size:44px;font-weight:500;line-height:1.25">'
                      f'<div style="font-weight:600;color:{c["accent_dark"]};font-size:42px;margin-bottom:8px">{esc(m.get("title", "AI draft"))}</div>{esc(m["text"])}</div></div>'
                      f'<div style="align-self:center;margin-top:34px;background:{c["ink"]};color:#fff;border-radius:99px;font-size:50px;font-weight:600;padding:24px 92px">{esc(m.get("button", "Send"))}</div>')
            else:
                me = who == "me"
                o += f'<div style="align-self:{"flex-end" if me else "flex-start"};margin:26px 28px 0;max-width:430px;padding:24px 32px;border-radius:40px;font-size:44px;font-weight:500;line-height:1.22;background:{c["accent"] if me else "#e6ece9"};color:{c["on_accent"] if me else c["ink"]}">{esc(m["text"])}</div>'
        body = o + "</div>"
    else:
        raise SpecError("phone screen type must be call or chat")
    page.set_viewport_size({"width": 600, "height": 1300})
    show(page, css(c) + body, tmp)
    page.screenshot(path=str(tmp / "ui.png"))
    page.set_viewport_size({"width": W, "height": H})
    ui = Image.open(tmp / "ui.png").convert("RGBA")
    r = Image.new("L", ui.size, 0); ImageDraw.Draw(r).rounded_rectangle((0, 0, 599, 1299), 75, fill=255); ui.putalpha(r)
    hand = Image.open(ROOT / "assets/hand-phone.webp").convert("RGBA")
    dst = [(790, 86), (1322, 86), (1462, 1210), (882, 1258)]  # screen corners in the hand photo
    src = [(0, 0), (600, 0), (600, 1300), (0, 1300)]
    A, B = [], []
    for (x, y), (X, Y) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y]]; B += [X, Y]
    q = np.linalg.solve(np.array(A, float), np.array(B, float))
    out = ui.transform(hand.size, Image.PERSPECTIVE, tuple(q), Image.BICUBIC); out.alpha_composite(hand)
    f = tmp / "phone.png"; out.save(f)
    x = 300 if d["side"] == "right" else -285
    return f'<img src="{f.as_uri()}" style="position:absolute;left:{x}px;top:-8px;width:920px;z-index:2;filter:drop-shadow(0 20px 50px rgba(0,0,0,.6))">'


def show(page, markup, tmp):
    f = tmp / "page.html"; f.write_text("<!doctype html>" + markup, encoding="utf-8")
    page.goto(f.as_uri()); page.evaluate("document.fonts.ready"); page.wait_for_timeout(200)


# ---------- one thumbnail ----------
def draw(d, page, c, prof, base, pbase, tmp):
    for k in ("name", "label", "headline", "accent", "style"):
        if not d.get(k):
            raise SpecError(f'{d.get("name", "a design")}: "{k}" is missing')
    if isinstance(d["headline"], str):
        d["headline"] = [d["headline"]]
    side = d.setdefault("side", "right"); st = d["style"]
    if side not in ("left", "right"):
        raise SpecError('side must be "left" or "right". Top and bottom layouts are not part of this look.')
    tilt = d.get("tilt", False)
    L = {("right", False): "A", ("right", True): "E", ("left", False): "B", ("left", True): "F"}[(side, tilt)]
    blocks = "".join(block(b, c) for b in d.get("blocks", [])); flat = ""
    if st == "photo":
        if side == "right": L = "E"
        else: L = "B"
        flat = "flat"; h = d.get("card_height") or (124 if len(d.get("blocks", [])) == 1 else 222)
        media = big_photo(d["photo"], side, base, tmp)
        if blocks:
            media += (f'<div class=wrap style="left:{44 if side == "left" else 716}px;top:{674-h}px;height:{h}px;width:520px"><div class=card style="height:{h}px;width:520px">'
                      f'<div class=b style="height:{h}px;padding:18px 20px;gap:12px">{blocks}</div></div></div>')
    elif st == "card":
        u = crop(d["photo"], 534, 270, base, tmp, "card", 1.15)
        media = f'<div class=wrap><div class=card><div style="height:270px;background:url({u}) center/cover"></div><div class=b style="height:254px;padding:16px 22px 18px;gap:10px">{blocks}</div></div></div>'
    elif st == "screen":
        chip = f'<div class=chip>{esc(d["chip"])}</div>' if d.get("chip") else ""
        media = f'<div class=wrap><div class=card><div class=bar><i></i><i></i><i></i></div><div class=b>{blocks}</div></div>{chip}</div>'
    elif st == "phone":
        L = "A" if side == "right" else "F"
        media = phone(d, page, c, tmp)
        if d.get("chip"):
            x, y = d.get("chip_at") or ((540, 84) if side == "right" else (418, 540))
            media += f'<div class=float style="left:{x}px;top:{y}px">{icon(True, c)}{esc(d["chip"])}</div>'
    elif st == "trio":
        if len(d.get("panels", [])) != 3 or side != "right":
            raise SpecError('trio needs 3 panels and side "right"')
        L = "E"; media = ""
        for i, p in enumerate(d["panels"]):
            u = crop(p["photo"], 196, 560, base, tmp, f"p{i}")
            media += (f'<div style="position:absolute;z-index:2;left:{650+204*i}px;top:{72 if i == 1 else 104}px;width:196px;height:560px;border-radius:24px;overflow:hidden;background:url({u}) center/cover;box-shadow:0 0 0 2px rgba({c["t"]},.5),0 24px 60px rgba(0,0,0,.7)">'
                      f'<div style="position:absolute;left:14px;top:14px;background:{c["background"]};color:#fff;font:700 26px J;padding:12px 18px 6px;border-radius:99px">{esc(p["title"])}</div>'
                      f'<div style="position:absolute;left:10px;right:10px;bottom:10px;background:#fff;border-radius:16px;padding:14px 8px;text-align:center;font:600 25px I;color:{c["ink"]};white-space:nowrap">{esc(p["label"])}'
                      f'<div style="margin-top:10px"><span class={p.get("tone", "good")} style="display:inline-block;font-size:21px;padding:7px 16px;border-radius:99px">{esc(p["tag"])}</span></div></div></div>')
    elif st == "portrait":
        f = d.get("portrait") or prof.get("portrait")
        if not f:
            raise SpecError("portrait style needs a cut-out photo (PNG with a transparent background) in the profile")
        f = pathlib.Path(f).expanduser(); f = f if f.is_absolute() else pbase / f
        i = Image.open(f)
        if i.mode != "RGBA" or i.getchannel("A").getextrema()[0] > 0:
            raise SpecError("the portrait must be a PNG with a transparent background. Remove the background first, without changing the face.")
        w = d.get("portrait_width", 750); x = d.get("portrait_x", 636 if side == "right" else -106); y = d.get("portrait_y", 20)
        fade = "90deg" if side == "right" else "270deg"
        media = (f'<img src="{f.resolve().as_uri()}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;z-index:2;filter:drop-shadow(0 0 14px rgba({c["t"]},.38));-webkit-mask-image:linear-gradient({fade},transparent 0,#000 17%)">')
        L = "A" if side == "right" else "B"
    else:
        raise SpecError(f"style must be photo, card, screen, phone, trio or portrait, not {st!r}")
    sub = f'<div class=sub style="font:600 40px/1.3 I;color:#fff;margin-top:14px;white-space:pre-line">{esc(d["subtitle"])}</div>' if d.get("subtitle") else ""
    show(page, css(c) + f'<body class="{L} {flat}"><div class=grid></div><div class=glow></div>{media}<div class=txt><div class=pill>{esc(d["label"] if d.get("keep_case") else d["label"].upper())}</div>'
         + "".join(f'<div class="h w">{esc(x)}</div>' for x in d["headline"]) + f'<div class="h g">{esc(d["accent"])}</div>{sub}</div>', tmp)
    size = page.evaluate(FIT, L); page.wait_for_timeout(60); bad = page.evaluate(OVER)
    if min(size) < 62:
        bad.append(f"headline is small ({min(size)} px): use fewer or shorter words")
    out = tmp / "shot.png"; page.screenshot(path=str(out))
    return Image.open(out).convert("RGB"), bad


def preview(items, path):
    cols = 1 if len(items) == 1 else 2 if len(items) < 9 else 3
    tw, th, gap, cap = 640, 360, 20, 42
    rows = math.ceil(len(items) / cols)
    im = Image.new("RGB", (cols * (tw + gap) + gap, rows * (th + cap + gap) + gap), "white"); d = ImageDraw.Draw(im)
    try: f = ImageFont.load_default(size=26)
    except TypeError: f = ImageFont.load_default()
    for i, (n, p, new) in enumerate(items):
        x = gap + i % cols * (tw + gap); y = gap + i // cols * (th + cap + gap)
        d.text((x, y + 4), f"{i+1}. {n}" + ("   NEW" if new else ""), fill="black", font=f)
        im.paste(p.resize((tw, th), Image.LANCZOS), (x, y + cap))
    im.save(path)


def browser(p):
    args = ["--no-sandbox", "--allow-file-access-from-files"]
    tries = [{"executable_path": x} for x in map(shutil.which, ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")) if x]
    for t in tries + [{}, {"channel": "chrome"}, {"channel": "msedge"}]:
        try: return p.chromium.launch(args=args, **t)
        except Exception as e: err = e
    raise SystemExit(f"No Chrome found. Run: python3 -m playwright install chromium\n{err}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("spec"); a.add_argument("--profile"); a.add_argument("--out", default="thumbnails"); a.add_argument("--only", nargs="*")
    a = a.parse_args()
    spec = pathlib.Path(a.spec).resolve(); data = json.loads(spec.read_text(encoding="utf-8"))
    data = data if isinstance(data, list) else data["thumbnails"]
    pf = pathlib.Path(a.profile).resolve() if a.profile else None
    prof = json.loads(pf.read_text(encoding="utf-8")) if pf else {}
    c = theme(prof); out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True); items = []; problems = 0
    with tempfile.TemporaryDirectory() as t, sync_playwright() as p:
        tmp = pathlib.Path(t); page = browser(p).new_page(viewport={"width": W, "height": H})
        for d in data:
            if a.only and d["name"] not in a.only: continue
            im, bad = draw(d, page, c, prof, spec.parent, pf.parent if pf else spec.parent, tmp)
            im.save(out / f'{d["name"]}.png'); q = 95
            while True:
                im.save(out / f'{d["name"]}.jpg', quality=q, subsampling=0)
                if (out / f'{d["name"]}.jpg').stat().st_size < 1_900_000 or q < 70: break
                q -= 5
            items.append((d["name"], im, d.get("new"))); problems += len(bad)
            print(("CHECK " if bad else "ok    ") + d["name"], "; ".join(bad))
    preview(items, out / "preview.png"); print("preview:", out / "preview.png")
    sys.exit(2 if problems else 0)


if __name__ == "__main__":
    main()
