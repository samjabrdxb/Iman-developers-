"""Build floor-plan pages, like the 113 one, for the other projects (15 Cascade, One Sky Park, ...).

Each page reuses site/fp113.tpl.html with the project's own name, colour, offer and payment plans. Only the
floors that have available units are drawn, from IMAN's brochure floor plans (site/assets/floors/<id>/floor-N.webp),
and only the available units are outlined (polygons in site/floors/<id>.json, traced in the image's pixels).
Prices, views and plans come from site/inventory.json; a unit in the json but not on the newest list is left out.

Writes site/sam-jabr-<slug>/index.html for GitHub Pages, e.g. https://samjabrdxb.github.io/Iman-developers-/sam-jabr-15-cascade/
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
inv = json.load(open(os.path.join(HERE, "inventory.json")))
TYPE = {"studio": "Studio", "one bedroom": "1 Bedroom", "one bedroom with study": "1 Bedroom + Study", "two bedroom": "2 Bedroom",
        "two bedroom with study": "2 Bedroom + Study", "three bedroom": "3 Bedroom"}
# Offer from Sam (19 Dec 2026) for 15 Cascade and One Sky Park.
PLANS = {"60-40": dict(label="60/40 PAYMENT PLAN", disc=0.04, sched=[[60, "Now"], [40, "On handover"]]),
         "cash": dict(label="FULL CASH ONLY", disc=0.14, sched=[[100, "On booking"]])}
PROJECTS = [
    dict(id="15-cascade", slug="15-cascade", a="15", b="CASCADE", where="Motor City", color="#1597a5", comm=0.05,
         offer="4% off on 60/40 · 14% off full cash · 5% commission"),
    dict(id="one-sky-park", slug="one-sky-park", a="ONE", b="SKY PARK", where="JVC", color="#2b2f7a", comm=0.05,
         offer="4% off on 60/40 · 14% off full cash · 5% commission"),
]

tpl = open(os.path.join(HERE, "fp113.tpl.html")).read()


def swap(s, a, b):
    assert s.count(a) == 1, a[:80]
    return s.replace(a, b)


for P in PROJECTS:
    p = next(x for x in inv["projects"] if x["id"] == P["id"])
    fp = json.load(open(os.path.join(HERE, "floors", P["id"] + ".json")))
    live = {u["no"]: u for u in p["units"]}
    floors = []
    for f in fp["floors"]:
        units = []
        for u in f["units"]:
            v = live.get(u["no"])
            if not v:
                continue
            units.append(dict(no=u["no"], poly=u["poly"], type=TYPE.get(v["type"].lower(), v["type"]), suite=v["suite"],
                              balcony=v["balcony"], total=v["area"], plan=v["plan"], img="../" + v["planImg"] if v.get("planImg") else ""))
        if units:
            floors.append(dict(id=f["id"], name=f["name"], size=f["size"], img=f"../assets/floors/{P['id']}/floor-{f['id']}.webp", units=units))
    missing = set(live) - {u["no"] for f in floors for u in f["units"]}
    avail = {u["no"]: dict(op=u["op"], view=u["view"]) for u in p["units"] if u["no"] not in missing}
    name = p["name"]
    data = dict(floors=floors, avail=avail, date=p.get("listDate") or inv["inventoryDate"],
                cfg=dict(name=name, plans=PLANS, comm=P["comm"], offer=P["offer"]))
    s = tpl
    s = swap(s, "<title>113 Residences Floor Plans</title>", f"<title>{name} Floor Plans · Sam Jabr</title>")
    s = swap(s, "--c:#a8763e;", f"--c:{P['color']};")
    s = s.replace("--bronze:#a8763e; --bronze-2:#a8763e; --gold:#a8763e;", f"--bronze:{P['color']}; --bronze-2:{P['color']}; --gold:{P['color']};")
    s = swap(s, '<b>113 <span>RESIDENCES</span></b><small>by IMAN · Al Sufouh</small>',
             f'<b>{P["a"]} <span>{P["b"]}</span></b><small>by IMAN · {P["where"]}</small>')
    s = swap(s, 'placeholder="Unit no., e.g. 206"', f'placeholder="Unit no., e.g. {next(iter(avail), "")}"')
    s = swap(s, '<div class="row"><span class="lbl">SHOW</span>', '<div class="row" hidden><span class="lbl">SHOW</span>')
    s = swap(s, '"4 Bedroom Duplex + Pool":"#1f7a7a"};', '"4 Bedroom Duplex + Pool":"#1f7a7a","Studio":"#8fb34a"};')
    s = swap(s, 'const SCHED=[[20,"Within 30 days of booking"],[10,"Within 90 days of booking"],[10,"At 40% construction"],[60,"On handover"]];\n'
                'const bonusOf=t=>t.startsWith("2 ")?25000:t.startsWith("3 ")?35000:t.startsWith("4 ")?50000:0;',
             'const C=D.cfg;const net=u=>u.op*(1-C.plans[u.plan].disc);')
    s = swap(s, "$(\"#bandv\").textContent=`${AV.length} of ${U.length} units available · 6% off on 40/60 · 16% off full cash · Agency bonus up to AED 50K · Updated ${dateTxt}`;",
             "$(\"#bandv\").textContent=`${AV.length} units available · ${C.offer} · Updated ${dateTxt}`;")
    s = swap(s, "Plans from IMAN's 113 Residences brochure;", "Plans from IMAN's ${C.name} brochure; only floors with available units are shown;")
    s = swap(s, 's+=`<image href="assets/fp113/floor-${f.id}.webp" width="${w}" height="${h}"/>`;', 's+=`<image href="${f.img}" width="${w}" height="${h}"/>`;')
    s = swap(s, "const c=u.avail?COLORS[u.type]:\"url(#hatch)\";", "const c=u.avail?(COLORS[u.type]||\"#888\"):\"url(#hatch)\";")
    s = swap(s, '<span><i style="background:repeating-linear-gradient(45deg,#d9d2c8 0 3px,#b9aea0 3px 5px)"></i>Sold</span><span>Neighbour at the top · roads on the other three sides</span>',
             '<span>Only available units are outlined</span>')
    s = swap(s, "from AED ${fmt(Math.min(...av.map(u=>u.op*.94)))}", "from AED ${fmt(Math.min(...av.map(net)))}")
    s = swap(s, '<div class="offer"><span><b>6%</b> off on the 40/60 plan · <b>16%</b> off full cash · <b>7%</b> commission</span>\n'
                '      <span>Agency cash bonus: 2 BR <b>AED 25K</b> · 3 BR <b>AED 35K</b> · 4 BR <b>AED 50K</b></span></div>',
             '<div class="offer"><span>${esc(C.offer)}</span></div>')
    s = swap(s, "I'm looking at the ${f.name} of 113 Residences.", "I'm looking at the ${f.name} of ${C.name}.")
    s = swap(s, '["price","PRICE −6%",1]', '["price","PRICE AFTER DISCOUNT",1]')
    s = swap(s, 'u.avail?"AED "+fmt(u.op*.94):"–"', 'u.avail?"AED "+fmt(net(u)):"–"')
    s = swap(s, "price:u=>u.avail?u.op:9e9", "price:u=>u.avail?net(u):9e9")
    s = swap(s, "if(u.avail){const o=u.op*.94,c=u.op*.84,b=bonusOf(u.type);\n"
                "    money=`<div class=\"price\"><div class=\"k\">40/60 PAYMENT PLAN · 6% OFF</div>",
             "if(u.avail){const pl=C.plans[u.plan],o=net(u);\n"
             "    money=`<div class=\"price\"><div class=\"k\">${pl.label} · ${Math.round(pl.disc*100)}% OFF</div>")
    s = swap(s, '<table class="sch"><tbody>${SCHED.map(', '<table class="sch"><tbody>${pl.sched.map(')
    s = swap(s, '\n      <div class="price"><div class="k">FULL CASH · 16% OFF</div><div class="v num">AED ${fmt(c)}</div></div>', '')
    s = swap(s, '<div class="bon">Your 7% commission: <b class="num">AED ${fmt(o*.07)}</b>${b?`<br>+ Agency cash bonus: <b class="num">AED ${fmt(b)}</b>`:""}</div>',
             '<div class="bon">Your ${Math.round(C.comm*100)}% commission: <b class="num">AED ${fmt(o*C.comm)}</b></div>')
    s = swap(s, "is unit ${u.no} at 113 Residences still available?", "is unit ${u.no} at ${C.name} still available?")
    s = swap(s, 'which 113 Residences units are still available?', 'which ${C.name} units are still available?')
    s = swap(s, '<img src="assets/fp113/${u.no}.webp" alt="Floor plan of unit ${u.no}">', '${u.img?`<img src="${u.img}" alt="Floor plan of unit ${u.no}">`:""}')
    s = swap(s, "/*DATA*/", json.dumps(data, separators=(",", ":")))
    head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="color-scheme" content="light">\n'
            f'<meta name="description" content="{name} by IMAN: available units floor by floor, with Sam Jabr, Senior Sales Manager.">\n'
            f'<meta property="og:title" content="{name} · Floor plans · Sam Jabr">\n'
            '<style>[hidden]{display:none!important}</style>\n</head>\n<body>\n')
    out = os.path.join(HERE, "sam-jabr-" + P["slug"])
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w").write(head + s + f'\n<script src="../ai/chat.js" data-project="{P["id"]}" data-name="{name}" data-color="{P["color"]}" defer></script>' + "\n</body>\n</html>\n")
    print(f"{name} floors: {len(floors)} floors, {len(avail)} units" + (f", not traced: {sorted(missing)}" if missing else ""))
