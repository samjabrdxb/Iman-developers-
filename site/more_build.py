"""Build Sam's page for the units left at 15 Cascade and One Sky Park, from site/inventory.json.

Writes site/sam-jabr-15cc-osp/index.html for GitHub Pages:
https://samjabrdxb.github.io/Iman-developers-/sam-jabr-15cc-osp/
"""
import datetime, html, json, os, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
inv = json.load(open(os.path.join(HERE, "inventory.json")))
IDS = ["15-cascade", "one-sky-park"]
WA = "971501752771"
TYPE = {"studio": "Studio", "one bedroom": "1 Bedroom", "one bedroom with study": "1 Bedroom + Study", "two bedroom": "2 Bedroom"}
PLAN = {"cash": ("Full cash only", [(100, "On booking")]), "60-40": ("60/40 plan", [(60, "Now"), (40, "On handover")])}
e = html.escape
wa = lambda t: "https://wa.me/" + WA + "?text=" + urllib.parse.quote(t)
fmt = lambda n: f"{round(n):,}"
blocks = []
for pid in IDS:
    p = next(x for x in inv["projects"] if x["id"] == pid)
    if not p["units"]:
        continue
    cards = []
    for u in sorted(p["units"], key=lambda u: u["op"]):
        label, sched = PLAN.get(u["plan"], ("Payment plan on request", []))
        rows = "".join(f"<tr><td>{pc}% · {l}</td><td>AED {fmt(u['op'] * pc / 100)}</td></tr>" for pc, l in sched)
        cards.append(f"""<article class=unit><div class=ut><b class=no>{e(u['no'])}</b><span class=tag>{e(label)}</span></div>
  <div class=ty>{e(TYPE.get(u['type'].lower(), u['type']))}</div>
  <div class=me>{e(u['view'])} · {fmt(u['area'])} sq ft · {fmt(u['area'] * 0.092903)} m²</div>
  <div class=pr>AED {fmt(u['op'])}</div>
  <table class=sch>{rows}</table>
  <div class=ac>{f'<a class=pl href="../{e(u["planImg"])}" target=_blank rel=noopener>Floor plan</a>' if u.get('planImg') else ''}
   <a class=wa href="{e(wa(f"Hi Sam, is unit {u['no']} at {p['name']} still available?"))}" target=_blank rel=noopener>WhatsApp Sam</a></div></article>""")
    blocks.append(f"""<section class=proj><div class=ph><img src="../{e(p['image'])}" alt="{e(p['name'])}">
  <div><div class=eb>{e(p['area'])} · Handover {e(p['handover'])}</div><h2>{e(p['name'])} <small>by IMAN</small></h2>
  <p>{len(p['units'])} unit{'s' if len(p['units']) > 1 else ''} left · {p['progress']}% built</p>
  <a class=map href="{e(p['mapUrl'])}" target=_blank rel=noopener>Location ↗</a></div></div>
  <div class=units>{''.join(cards)}</div></section>""")
page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>15 Cascade & One Sky Park · Sam Jabr</title>
<meta name="description" content="Last units at 15 Cascade (Motor City) and One Sky Park (JVC) by IMAN, with Sam Jabr, Senior Sales Manager.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Marcellus&family=Figtree:wght@400;600;700;800&display=swap">
<style>
:root{{--ink:#2a1f17;--bronze:#a8763e;--gold:#d9b27c;--bg:#f6f1e9;--surface:#fff;--line:#e3d6c2;--muted:#8a7560;--chip:#efe6d8}}
@media (prefers-color-scheme:dark){{:root{{--bg:#17120e;--surface:#211a14;--line:#3a2e24;--muted:#b7a48f;--chip:#2c231b;--ink:#f3ebdf;color-scheme:dark}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Figtree,system-ui,sans-serif}}
h1,h2{{font-family:Marcellus,Georgia,serif;font-weight:400;margin:0;line-height:1.1}}
.top{{background:#2a1f17;color:#f6f1e9;padding:18px 16px}} .top h1{{font-size:26px}} .top h1 span{{color:var(--gold)}} .top p{{margin:4px 0 0;color:#bfae98;font-size:14px}}
.band{{background:linear-gradient(90deg,#a8763e,#c4955a);color:#fff;padding:9px 16px;font-weight:700;font-size:14px}}
main{{max-width:1100px;margin:0 auto;padding:0 16px 30px}}
.proj{{margin-top:18px;background:var(--surface);border:1px solid var(--line);border-radius:14px;overflow:hidden}}
.ph{{display:grid;grid-template-columns:minmax(0,260px) 1fr;gap:16px;padding:14px;align-items:center}}
.ph img{{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px}}
.eb{{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--bronze);font-weight:800}}
.ph h2{{font-size:30px;margin-top:4px}} .ph h2 small{{font-size:15px;color:var(--muted)}} .ph p{{margin:6px 0 10px;color:var(--muted)}}
.map{{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:5px 12px;font-weight:700;font-size:13px;text-decoration:none;color:inherit}}
.units{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;padding:0 14px 14px}}
.unit{{border:1px solid var(--line);border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:3px}}
.ut{{display:flex;justify-content:space-between;align-items:baseline;gap:8px}} .no{{font-family:Marcellus,serif;font-weight:400;font-size:26px}}
.tag{{font-size:11.5px;font-weight:800;background:var(--chip);border-radius:99px;padding:2px 9px}}
.ty{{font-weight:700}} .me{{color:var(--muted);font-size:13px}} .pr{{font-weight:800;font-size:20px;margin-top:6px}}
.sch{{width:100%;font-size:13px;border-collapse:collapse}} .sch td{{padding:3px 0;border-top:1px solid var(--line)}} .sch td:last-child{{text-align:right;font-weight:700}}
.ac{{display:flex;gap:6px;margin-top:10px}} .ac a{{flex:1;text-align:center;border-radius:99px;padding:7px;font-weight:700;font-size:13px;text-decoration:none;white-space:nowrap}}
.pl{{border:1px solid var(--line);color:inherit}} .wa{{background:var(--bronze);color:#fff}}
.foot{{color:var(--muted);font-size:12.5px;margin-top:16px}} .foot b{{color:var(--ink)}}
@media (max-width:600px){{.ph{{grid-template-columns:1fr}}}}
</style></head><body>
<header class=top><h1>15 CASCADE <span>&amp;</span> ONE SKY PARK</h1><p>by IMAN Developers · Sam Jabr, Senior Sales Manager</p></header>
<div class=band>Last units available · Availability confirmed with Sam before booking</div>
<main>{''.join(blocks)}
<p class=foot>Prices in AED from IMAN's list of {datetime.date.fromisoformat(next(x for x in inv['projects'] if x['id'] == IDS[0])['listDate']).strftime('%-d %B %Y')}. Prices and availability are confirmed at booking; DLD and registration fees are extra.<br>
<b>Sam Jabr</b> · Senior Sales Manager · IMAN Developers · <a href="https://wa.me/{WA}">WhatsApp +971 50 175 2771</a></p></main>
</body></html>
"""
os.makedirs(os.path.join(HERE, "sam-jabr-15cc-osp"), exist_ok=True)
open(os.path.join(HERE, "sam-jabr-15cc-osp", "index.html"), "w").write(page)
print("15cc/osp page:", sum(len(next(x for x in inv["projects"] if x["id"] == i)["units"]) for i in IDS), "units")
