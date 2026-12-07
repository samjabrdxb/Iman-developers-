"""Build Sam's page for the Sierra by IMAN retail units, from site/inventory.json.

Writes site/sam-jabr-retail/index.html for GitHub Pages: https://samjabrdxb.github.io/Iman-developers-/sam-jabr-retail/
"""
import datetime, html, json, os, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
inv = json.load(open(os.path.join(HERE, "inventory.json")))
p = next(x for x in inv["projects"] if x["id"] == "sierra-by-iman")
units = sorted([u for u in p["units"] if u["type"] == "Retail"], key=lambda u: u["op"])
# Retail units sold since IMAN's first list, shown greyed out like sold units on the 113 floor plans page (area from that list).
SOLD = [dict(no="RETAIL-1", floor="Ground Floor", view="Roadside View", area=2897.97, planImg="assets/plans/sierra-by-iman-RETAIL-1.webp")]
num = lambda u: int(u["no"].split("-")[1])
D, C, COMM = p["discount"], p["cash"], 0.07
WA = "971501752771"
e = html.escape
wa = lambda t: "https://wa.me/" + WA + "?text=" + urllib.parse.quote(t)
fmt = lambda n: f"{round(n):,}"
cards = {}
for u in SOLD:
    cards[num(u)] = f"""<article class="unit sold"><div class=ut><b class=no>{e(u['no'].replace('RETAIL-', 'Retail '))}</b><span class="tag so">Sold</span></div>
  <div class=me>{e(u['floor'])} · {fmt(u['area'])} sq ft · {fmt(u['area'] * 0.092903)} m²</div>
  <div class=sobox>SOLD</div>
  <div class=ac><a class=pl href="../{e(u['planImg'])}" target=_blank rel=noopener>Floor plan</a></div></article>"""
for u in units:
    o, c = u["op"] * (1 - D), u["op"] * (1 - C)
    cards[num(u)] = (f"""<article class=unit><div class=ut><b class=no>{e(u['no'].replace('RETAIL-', 'Retail '))}</b><span class=tag>{e(u['view'])}</span></div>
  <div class=me>{e(u['floor'])} · {fmt(u['area'])} sq ft · {fmt(u['area'] * 0.092903)} m²</div>
  <div class=k>40/60 plan · {round(D * 100)}% off</div><div class=pr>AED {fmt(o)}</div><s>AED {fmt(u['op'])}</s>
  <table class=sch><tr><td>40% · Construction</td><td>AED {fmt(o * .4)}</td></tr><tr><td>60% · On handover</td><td>AED {fmt(o * .6)}</td></tr></table>
  <div class=cash><span>Full cash · {round(C * 100)}% off</span><b>AED {fmt(c)}</b></div>
  <div class=com>Your 7%: <b>AED {fmt(o * COMM)}</b></div>
  <div class=ac><a class=pl href="../{e(u['planImg'])}" target=_blank rel=noopener>Floor plan</a>
   <a class=wa href="{e(wa(f"Hi Sam, is {u['no'].replace('RETAIL-', 'Retail ')} at Sierra by IMAN, Motor City still available?"))}" target=_blank rel=noopener>WhatsApp Sam</a></div></article>""")
date = datetime.date.fromisoformat(inv["inventoryDate"]).strftime("%-d %B %Y")
page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Sierra Retail · Sam Jabr</title>
<meta name="description" content="The last retail units at Sierra by IMAN, Motor City, with Sam Jabr, Senior Sales Manager.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Marcellus&family=Figtree:wght@400;600;700;800&display=swap">
<style>
:root{{--ink:#2a1f17;--bronze:#a8763e;--gold:#d9b27c;--bg:#f6f1e9;--surface:#fff;--line:#e3d6c2;--muted:#8a7560;--chip:#efe6d8;--ok:#2f7a4a}}
@media (prefers-color-scheme:dark){{:root{{--bg:#17120e;--surface:#211a14;--line:#3a2e24;--muted:#b7a48f;--chip:#2c231b;--ink:#f3ebdf;--ok:#7fcf9b;color-scheme:dark}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Figtree,system-ui,sans-serif}}
h1,h2{{font-family:Marcellus,Georgia,serif;font-weight:400;margin:0;line-height:1.1}}
.top{{background:#2a1f17;color:#f6f1e9;padding:18px 16px}} .top h1{{font-size:28px}} .top h1 span{{color:var(--gold)}} .top p{{margin:4px 0 0;color:#bfae98;font-size:14px}}
.band{{background:linear-gradient(90deg,#a8763e,#c4955a);color:#fff;padding:9px 16px;font-weight:700;font-size:14px}}
main{{max-width:1100px;margin:0 auto;padding:0 16px 30px}}
.hero{{margin-top:18px;background:var(--surface);border:1px solid var(--line);border-radius:14px;display:grid;grid-template-columns:minmax(0,300px) 1fr;gap:16px;padding:14px;align-items:center}}
.hero img{{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px}}
.eb{{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--bronze);font-weight:800}}
.hero h2{{font-size:30px;margin-top:4px}} .hero p{{margin:6px 0 10px;color:var(--muted)}}
.tiles{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:8px 0 10px}}
.tile{{background:var(--chip);border-radius:10px;padding:8px 10px}} .tile b{{display:block;font-family:Marcellus,serif;font-weight:400;font-size:24px;line-height:1}} .tile span{{font-size:12px;color:var(--muted);font-weight:700}}
.tile.hot{{background:linear-gradient(135deg,#c4955a,#9a6a33);color:#fff}} .tile.hot span{{color:#fff}}
.extra{{background:#2a1f17;color:#f6f1e9;border-radius:10px;padding:8px 12px;font-weight:700;font-size:14px;display:inline-block}} .extra b{{color:var(--gold)}}
.map{{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:5px 12px;font-weight:700;font-size:13px;text-decoration:none;color:inherit;margin-left:6px}}
.units{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;margin-top:14px}}
.unit{{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:3px}}
.ut{{display:flex;justify-content:space-between;align-items:baseline;gap:8px}} .no{{font-family:Marcellus,serif;font-weight:400;font-size:26px}}
.tag{{font-size:11.5px;font-weight:800;background:var(--chip);border-radius:99px;padding:2px 9px;white-space:nowrap}}
.me{{color:var(--muted);font-size:13px}} .k{{font-size:11.5px;letter-spacing:.1em;text-transform:uppercase;color:var(--bronze);font-weight:800;margin-top:8px}}
.pr{{font-weight:800;font-size:21px}} s{{color:var(--muted);font-size:12.5px}}
.sch{{width:100%;font-size:13px;border-collapse:collapse;margin-top:4px}} .sch td{{padding:3px 0;border-top:1px solid var(--line)}} .sch td:last-child{{text-align:right;font-weight:700;white-space:nowrap}}
.cash{{display:flex;justify-content:space-between;gap:8px;background:var(--chip);border-radius:8px;padding:6px 9px;font-size:13px;margin-top:6px}}
.com{{font-size:13px;color:var(--ok);margin-top:4px}}
.ac{{display:flex;gap:6px;margin-top:10px}} .ac a{{flex:1;text-align:center;border-radius:99px;padding:7px;font-weight:700;font-size:13px;text-decoration:none;white-space:nowrap}}
.pl{{border:1px solid var(--line);color:inherit}} .wa{{background:var(--bronze);color:#fff}}
.unit.sold{{background:repeating-linear-gradient(45deg,#e6ddd0 0 6px,#d6cbbb 6px 9px);color:#8a7f73;border-color:#cfc3b2}}
.unit.sold .no{{color:#8a7f73}} .tag.so{{background:#2a1f17;color:#f6f1e9}}
.sobox{{flex:1;display:flex;align-items:center;justify-content:center;font-family:Marcellus,serif;font-size:34px;letter-spacing:.2em;color:#8a7f73;min-height:120px}}
.unit.sold .pl{{background:#fff;color:#2a1f17}}
.foot{{color:var(--muted);font-size:12.5px;margin-top:16px}} .foot b{{color:var(--ink)}}
@media (max-width:600px){{.hero{{grid-template-columns:1fr}}.tiles{{grid-template-columns:repeat(2,1fr)}}}}
</style></head><body>
<header class=top><h1>SIERRA <span>RETAIL</span></h1><p>by IMAN Developers · Motor City · Sam Jabr, Senior Sales Manager</p></header>
<div class=band>Last {len(units)} retail units · Updated {date}</div>
<main>
<section class=hero><img src="../{e(p['image'])}" alt="Sierra by IMAN">
 <div><div class=eb>Motor City · Ground floor · Roadside</div><h2>Sierra by IMAN · Retail</h2>
 <p>{len(units)} retail units left, from {fmt(units[0]['area'])} to {fmt(units[-1]['area'])} sq ft, all on the road.</p>
 <div class=tiles><div class="tile hot"><b>7%</b><span>Commission</span></div><div class=tile><b>{round(D * 100)}%</b><span>Off on 40/60</span></div>
  <div class=tile><b>40/60</b><span>Payment plan</span></div><div class=tile><b>{round(C * 100)}%</b><span>Off full cash</span></div></div>
 <span class=extra>Extra discount <b>subject to approval</b></span><a class=map href="{e(p['mapUrl'])}" target=_blank rel=noopener>Location ↗</a></div></section>
<div class=units>{''.join(cards[k] for k in sorted(cards))}</div>
<p class=foot>Prices in AED from IMAN's latest Sierra retail list. Prices, availability and offers are confirmed at booking; DLD and registration fees are extra.<br>
<b>Sam Jabr</b> · Senior Sales Manager · IMAN Developers · <a href="https://wa.me/{WA}">WhatsApp +971 50 175 2771</a></p></main>
</body></html>
"""
os.makedirs(os.path.join(HERE, "sam-jabr-retail"), exist_ok=True)
open(os.path.join(HERE, "sam-jabr-retail", "index.html"), "w").write(page)
print("retail page:", len(units), "units")
