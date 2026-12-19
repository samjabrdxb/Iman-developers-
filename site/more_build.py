"""Build Sam's page for the units left at 15 Cascade and One Sky Park, from site/inventory.json.

A plain white page with a light touch of each project's colour. Each project, then its units as rows
sorted by price; under each unit: Layout (floor plan), Payment plan, After discount, Commission, Ask Sam.
Every unit has its own link (#614, #A507). Writes site/sam-jabr-15cc-osp/index.html:
https://samjabrdxb.github.io/Iman-developers-/sam-jabr-15cc-osp/ (short link /b/)
"""
import datetime, html, json, os, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
inv = json.load(open(os.path.join(HERE, "inventory.json")))
SITE = "https://samjabrdxb.github.io/Iman-developers-/"
WA = "971501752771"
# Offer from Sam (19 Dec 2026): 4% off on the 60/40 plan, 14% off full cash; 5% commission on the price after discount.
DISC, COMM = {"60-40": 0.04, "cash": 0.14}, 0.05
# Projects in order, with a colour taken from each project's logo.
PROJ = [("15-cascade", "#1597a5"), ("one-sky-park", "#2b2f7a")]
TYPE = {"studio": "Studio", "one bedroom": "1 Bedroom", "one bedroom with study": "1 Bedroom + Study", "two bedroom": "2 Bedroom"}
AREA = {"Jumeirah Village Circle": "JVC"}
e = html.escape
fmt = lambda n: f"{round(n):,}"
wa = lambda t: "https://wa.me/" + WA + "?text=" + urllib.parse.quote(t)


def floor(u):
    """Floor from the unit number: 614 is on the 6th floor, A507 on the 5th."""
    d = "".join(c for c in u["no"] if c.isdigit())
    return f"Floor {int(d[:-2])}" if len(d) > 2 else ""


def schedule(u, price):
    if u["plan"] == "cash":
        return "Full cash only", [("100%", "On booking", price)]
    if u["plan"] == "60-40":
        return "60/40 only", [("60%", "Now", price * .6), ("40%", "On handover", price * .4)]
    return "Payment plan on request", []


def table(rows):
    return "<table>" + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</table>"


projects = [(next(x for x in inv["projects"] if x["id"] == i), c) for i, c in PROJ]
projects = [(p, c) for p, c in projects if p["units"]]
total = sum(len(p["units"]) for p, _ in projects)
date = max(datetime.date.fromisoformat(p["listDate"]) for p, _ in projects)
dtxt = date.strftime("%-d %B %Y")

sections = []
for p, color in projects:
    rows = []
    for u in sorted(p["units"], key=lambda u: u["op"]):
        dc = DISC.get(u["plan"], 0)
        net = u["op"] * (1 - dc)
        label, sched = schedule(u, net)
        t = TYPE.get(u["type"].lower(), u["type"])
        meta = " · ".join(x for x in [floor(u), f"{fmt(u['area'])} sq ft", label] if x)
        panes = {
            "pay": f"<p>{e(label)}</p>" + table([("List price", "", f"AED {fmt(u['op'])}"), (f"{round(dc * 100)}% off", "", f"− AED {fmt(u['op'] * dc)}"),
                                                ("<b>After discount</b>", "", f"<b>AED {fmt(net)}</b>")] + [(pc, l, f"AED {fmt(v)}") for pc, l, v in sched]),
            "comm": table([(f"{round(COMM * 100)}%", "of AED " + fmt(net), f"<b>AED {fmt(net * COMM)}</b>")]),
        }
        plan = f'<button type=button data-plan="../{e(u["planImg"])}">Layout</button>' if u.get("planImg") else ""
        msg = f"Hi Sam, is unit {u['no']} at {p['name']} still available? ({t}, AED {fmt(net)} after discount)"
        rows.append(f"""<li id="{e(u['no'])}">
  <div class=a><b>{e(u['no'])}</b><span>{e(t)} · {e(u['view'])}</span><em>AED {fmt(net)}<s>AED {fmt(u['op'])}</s></em></div>
  <div class=m>{e(meta)}</div>
  <div class=bt>{plan}<button type=button data-x=pay>Payment plan</button><button type=button data-x=comm>Commission</button><a class=ask href="{e(wa(msg))}" target=_blank rel=noopener>Ask Sam</a></div>
  {''.join(f'<div class=x data-p={k} hidden>{v}</div>' for k, v in panes.items())}
</li>""")
    n = len(p["units"])
    sections.append(f"""<section style="--c:{color}">
 <h2>{e(p['name'])}</h2>
 <p class=pm>{e(AREA.get(p['area'], p['area']))} · Handover {e(p['handover'])} · {n} unit{'s' if n > 1 else ''}</p>
 <ul>{''.join(rows)}</ul>
</section>""")

desc = f"{total} units left at 15 Cascade and One Sky Park by IMAN. 4% off on 60/40, 14% off full cash. Prices of {dtxt}."
page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="color-scheme" content="light"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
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
:root{{color-scheme:light;--bg:#fff;--ink:#141414;--muted:#767676;--line:#ececec;--soft:#f7f7f7;--shade:rgba(0,0,0,.82);--c:#141414}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 Figtree,system-ui,-apple-system,sans-serif;-webkit-tap-highlight-color:transparent}}
main{{max-width:680px;margin:0 auto;padding:max(28px,env(safe-area-inset-top)) 16px 40px}}
h1{{font-size:26px;font-weight:700;letter-spacing:-.01em;margin:0}}
.sub{{color:var(--muted);margin:4px 0 0;font-size:15px}}
.offer{{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px}}
.offer span{{font-size:13px;font-weight:600;border:1px solid var(--line);border-radius:99px;padding:3px 10px}}
section{{margin-top:34px}}
h2{{font-size:20px;font-weight:700;margin:0;color:var(--c);display:flex;align-items:center;gap:9px}}
h2::before{{content:"";width:4px;height:20px;border-radius:2px;background:var(--c)}}
.pm{{color:var(--muted);font-size:14px;margin:2px 0 10px 13px}}
ul{{list-style:none;margin:0;padding:0;border-top:2px solid var(--c)}}
li{{padding:14px 2px;border-bottom:1px solid var(--line);scroll-margin-top:12px}}
li:target{{background:var(--soft)}}
.a{{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;row-gap:0}}
.a b{{font-size:18px;font-weight:700;font-variant-numeric:tabular-nums;color:var(--c)}}
.a span{{order:3;flex-basis:100%;font-weight:500}}
.a em{{font-style:normal;font-weight:700;margin-left:auto;white-space:nowrap;font-variant-numeric:tabular-nums;text-align:right}}
.a s{{display:block;font-weight:400;font-size:12.5px;color:var(--muted)}}
.m{{color:var(--muted);font-size:14px;font-variant-numeric:tabular-nums}}
.bt{{display:grid;grid-template-columns:repeat(3,auto) 1fr;gap:5px;margin-top:10px;align-items:center}}
.bt button,.bt a{{font:600 12px Figtree,system-ui,sans-serif;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:99px;padding:6px 8px;white-space:nowrap;cursor:pointer;text-decoration:none;line-height:1.2}}
.bt button[aria-pressed=true]{{background:var(--c);border-color:var(--c);color:#fff}}
.bt .ask{{border-color:var(--c);color:var(--c);text-align:center}}
@media (max-width:460px){{.bt{{grid-template-columns:repeat(4,1fr)}}.bt button{{padding:6px 4px;text-align:center}}}}
.x{{margin-top:10px;background:var(--soft);border-left:3px solid var(--c);border-radius:0 8px 8px 0;padding:10px 12px;font-size:14px}}
.x p{{margin:0 0 6px;color:var(--muted)}}
.x table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
.x td{{padding:4px 0}}
.x td:nth-child(2){{color:var(--muted);padding-left:8px}}
.x td:last-child{{text-align:right;white-space:nowrap}}
.x tr+tr td{{border-top:1px solid var(--line)}}
.x tr:nth-child(3) td{{border-bottom:2px solid var(--line)}}
.foot{{color:var(--muted);font-size:13px;margin-top:34px}}
.foot a{{color:var(--ink);font-weight:600;text-decoration:none}}
dialog{{border:0;padding:0;margin:0;width:100vw;height:100dvh;max-width:none;max-height:none;background:var(--shade)}}
dialog::backdrop{{background:transparent}}
dialog div{{width:100%;height:100%;overflow:auto;display:grid;place-items:center;padding:16px}}
dialog img{{max-width:100%;max-height:calc(100dvh - 32px);background:#fff;border-radius:6px}}
</style></head><body>
<main>
<h1>15 Cascade &amp; One Sky Park</h1>
<p class=sub>by IMAN · {total} units left · {dtxt}</p>
<div class=offer><span>60/40 · 4% off</span><span>Full cash · 14% off</span><span>{round(COMM * 100)}% commission</span></div>
{''.join(sections)}
<p class=foot>Prices in AED from IMAN's list of {dtxt}. Discount and commission as offered by Sam; availability is confirmed at booking, DLD and registration fees are extra.<br><br>
Sam Jabr · Senior Sales Manager · IMAN Developers<br><a href="https://wa.me/{WA}">WhatsApp +971 50 175 2771</a></p>
</main>
<dialog id=d><div><img id=i alt="Floor plan"></div></dialog>
<script>
const d=document.getElementById("d"),i=document.getElementById("i");
document.querySelector("main").addEventListener("click",e=>{{
  const b=e.target.closest("button");if(!b)return;const li=b.closest("li");
  if(b.dataset.plan){{i.src=b.dataset.plan;i.alt="Floor plan of unit "+li.id;d.showModal();history.replaceState(null,"","#"+li.id);return}}
  const on=b.getAttribute("aria-pressed")!=="true";
  li.querySelectorAll("[data-x]").forEach(x=>x.setAttribute("aria-pressed",String(on&&x===b)));
  li.querySelectorAll(".x").forEach(x=>x.hidden=!(on&&x.dataset.p===b.dataset.x));
}});
d.addEventListener("click",()=>d.close());
</script>
</body></html>
"""
os.makedirs(os.path.join(HERE, "sam-jabr-15cc-osp"), exist_ok=True)
open(os.path.join(HERE, "sam-jabr-15cc-osp", "index.html"), "w").write(page)
print("15cc/osp page:", total, "units")
