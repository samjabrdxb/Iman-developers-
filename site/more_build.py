"""Build Sam's page for the units left at 15 Cascade and One Sky Park, from site/inventory.json.

A plain page: each project, then its units as rows sorted by price. Tapping a unit opens its
floor plan; every unit has its own link (#614, #A507). Writes site/sam-jabr-15cc-osp/index.html:
https://samjabrdxb.github.io/Iman-developers-/sam-jabr-15cc-osp/ (short link /b/)
"""
import datetime, html, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
inv = json.load(open(os.path.join(HERE, "inventory.json")))
IDS = ["15-cascade", "one-sky-park"]
SITE = "https://samjabrdxb.github.io/Iman-developers-/"
WA = "971501752771"
TYPE = {"studio": "Studio", "one bedroom": "1 Bedroom", "one bedroom with study": "1 Bedroom + Study", "two bedroom": "2 Bedroom"}
AREA = {"Jumeirah Village Circle": "JVC"}
e = html.escape
fmt = lambda n: f"{round(n):,}"


def floor(u):
    """Floor from the unit number: 614 is on the 6th floor, A507 on the 5th."""
    d = "".join(c for c in u["no"] if c.isdigit())
    return f"Floor {int(d[:-2])}" if len(d) > 2 else ""


def pay(u):
    if u["plan"] == "cash":
        return "Full cash"
    if u["plan"] == "60-40":
        return f"60/40 · AED {fmt(u['op'] * .6)} now · {fmt(u['op'] * .4)} on handover"
    return "Payment plan on request"


projects = [next(x for x in inv["projects"] if x["id"] == i) for i in IDS]
projects = [p for p in projects if p["units"]]
total = sum(len(p["units"]) for p in projects)
date = max(datetime.date.fromisoformat(p["listDate"]) for p in projects)
dtxt = date.strftime("%-d %B %Y")

sections = []
for p in projects:
    rows = []
    for u in sorted(p["units"], key=lambda u: u["op"]):
        meta = " · ".join(x for x in [floor(u), f"{fmt(u['area'])} sq ft", pay(u)] if x)
        plan = f' data-plan="../{e(u["planImg"])}"' if u.get("planImg") else ""
        rows.append(f"""<li id="{e(u['no'])}"{plan} tabindex="0">
  <div class=a><b>{e(u['no'])}</b><span>{e(TYPE.get(u['type'].lower(), u['type']))} · {e(u['view'])}</span><em>AED {fmt(u['op'])}</em></div>
  <div class=m>{e(meta)}</div></li>""")
    n = len(p["units"])
    sections.append(f"""<section>
 <h2>{e(p['name'])}</h2>
 <p class=pm>{e(AREA.get(p['area'], p['area']))} · Handover {e(p['handover'])} · {n} unit{'s' if n > 1 else ''}</p>
 <ul>{''.join(rows)}</ul>
</section>""")

desc = f"{total} units left at 15 Cascade and One Sky Park by IMAN. Prices of {dtxt}."
page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>15 Cascade & One Sky Park · Sam Jabr</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:title" content="15 Cascade & One Sky Park · Last units">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}img/og-15cc-osp.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:url" content="{SITE}sam-jabr-15cc-osp/">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&display=swap">
<style>
:root{{--bg:#fff;--ink:#141414;--muted:#767676;--line:#ececec;--hover:#f6f6f6;--shade:rgba(0,0,0,.82)}}
@media (prefers-color-scheme:dark){{:root{{--bg:#111;--ink:#f2f2f2;--muted:#9a9a9a;--line:#262626;--hover:#1a1a1a;color-scheme:dark}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 Figtree,system-ui,-apple-system,sans-serif;-webkit-tap-highlight-color:transparent}}
main{{max-width:680px;margin:0 auto;padding:max(28px,env(safe-area-inset-top)) 16px 40px}}
h1{{font-size:26px;font-weight:700;letter-spacing:-.01em;margin:0}}
.sub{{color:var(--muted);margin:4px 0 0;font-size:15px}}
section{{margin-top:34px}}
h2{{font-size:20px;font-weight:700;margin:0}}
.pm{{color:var(--muted);font-size:14px;margin:2px 0 8px}}
ul{{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}}
li{{padding:13px 4px;border-bottom:1px solid var(--line);outline:none;scroll-margin-top:12px}}
li[data-plan]{{cursor:pointer}}
@media (hover:hover){{li[data-plan]:hover{{background:var(--hover)}}}}
li:target{{background:var(--hover)}}
.a{{display:flex;align-items:baseline;gap:10px}}
.a b{{font-size:18px;font-weight:700;min-width:52px;font-variant-numeric:tabular-nums}}
.a span{{flex:1;min-width:0;font-weight:500}}
.a em{{font-style:normal;font-weight:700;white-space:nowrap;font-variant-numeric:tabular-nums}}
.m{{color:var(--muted);font-size:14px;margin-left:62px;font-variant-numeric:tabular-nums}}
.foot{{color:var(--muted);font-size:13px;margin-top:34px}}
.foot a{{color:var(--ink);font-weight:600;text-decoration:none}}
dialog{{border:0;padding:0;margin:0;width:100vw;height:100dvh;max-width:none;max-height:none;background:var(--shade)}}
dialog::backdrop{{background:transparent}}
dialog div{{width:100%;height:100%;overflow:auto;display:grid;place-items:center;padding:16px}}
dialog img{{max-width:100%;max-height:calc(100dvh - 32px);background:#fff;border-radius:6px}}
@media (max-width:420px){{.a{{flex-wrap:wrap;row-gap:0}}.a span{{order:3;flex-basis:100%}}.a em{{margin-left:auto}}.m{{margin-left:0}}}}
</style></head><body>
<main>
<h1>15 Cascade &amp; One Sky Park</h1>
<p class=sub>by IMAN · {total} units left · {dtxt}</p>
{''.join(sections)}
<p class=foot>Tap a unit to see its floor plan. Prices in AED from IMAN's list of {dtxt}; availability is confirmed at booking, DLD and registration fees are extra.<br><br>
Sam Jabr · Senior Sales Manager · IMAN Developers<br><a href="https://wa.me/{WA}">WhatsApp +971 50 175 2771</a></p>
</main>
<dialog id=d><div><img id=i alt="Floor plan"></div></dialog>
<script>
const d=document.getElementById("d"),i=document.getElementById("i");
function show(li){{if(!li||!li.dataset.plan)return;i.src=li.dataset.plan;i.alt="Floor plan of unit "+li.id;d.showModal();history.replaceState(null,"","#"+li.id)}}
document.querySelector("main").addEventListener("click",e=>show(e.target.closest("li")));
document.querySelector("main").addEventListener("keydown",e=>{{if(e.key==="Enter")show(e.target.closest("li"))}});
d.addEventListener("click",()=>d.close());
</script>
</body></html>
"""
os.makedirs(os.path.join(HERE, "sam-jabr-15cc-osp"), exist_ok=True)
open(os.path.join(HERE, "sam-jabr-15cc-osp", "index.html"), "w").write(page)
print("15cc/osp page:", total, "units")
