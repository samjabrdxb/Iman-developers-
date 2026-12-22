"""Build the availability & offers PDF that Sam sends to partners.

Usage:  python3 availability/tools/make_offers_pdf.py 2026-10-01

Reads the IMAN inventory PDFs in availability/<date>/, lays out a cover, an
overview of the offers, one page per project (offer, payment plan and a unit
table with instalments and commission), one page per unit (payment schedule
and floor plan, reached by tapping the unit number), appends the original lists, and stamps Sam's
name and number on every page. Writes the PDF into availability/<date>/.
Edit PROJECTS when offers change.
"""
import datetime, html, json, os, shutil, sys, urllib.parse
import pymupdf
from PIL import Image
from playwright.sync_api import sync_playwright

TOOLS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TOOLS))
SITE = os.path.join(REPO, "site")

AGENT = "Sam Jabr · Senior Sales Manager · IMAN Developers · WhatsApp +971 50 175 2771"
WA = "https://wa.me/971501752771"

# match: start of the inventory PDF file name. disc: discount on the payment plan (default 4%). cash: discount on 100% payment.
# schedule: payment plan milestones as (percent, long label, short column label). plans: floor plan file prefix in site/assets/plans/.
PROJECTS = [
    dict(match="ELEMENT", name="The Element by IMAN", area="Dubai Science Park", img="img/the-element.jpg",
         offer=["EOI now open", "4% pre-launch discount", "40/60 payment plan", "7% commission"],
         eoi="EOI AED 50K, refundable", bonus="EOI: AED 50,000 · 100% refundable · first come, first served",
         plan="40/60", cash=None, plans="the-element", loc="https://www.google.com/maps/search/?api=1&query=Dubai+Science+Park",
         mkt="https://drive.google.com/drive/folders/1qFHNVeMhbD7OXNO3-tqlyje8dKefQH8K",
         schedule=[(40, "In instalments during construction", "40% construction"), (60, "On handover", "60% handover")]),
    dict(match="113", name="113 Residences", area="Al Sufouh Gardens", img="img/113-residences.jpg", handover="Q2 2029",
         offer=["6% discount", "40/60 payment plan", "16% off full cash", "7% commission"],
         bonus="Agency cash bonus: 2 BR AED 25K · 3 BR AED 35K · 4 BR AED 50K", plan="40/60", disc=0.06, cash=0.16, plans="113-residences",
         schedule=[(20, "Within 30 days of booking", "20% booking"), (10, "Within 90 days of booking", "10% at 90 days"),
                   (10, "At 40% construction", "10% at 40% built"), (60, "On handover", "60% handover")],
         loc="https://maps.app.goo.gl/WCMSqZvg8h2uBqjL9",
         mkt="https://drive.google.com/drive/folders/123km8i0fk4-WMbpkqIHhTNS4DhTcpuOZ"),
    dict(match="OXFORD COVE", name="Oxford Cove", area="Jumeirah Village Circle (JVC)", img="assets/oxford-cove-main.webp",
         offer=["4% discount", "50/50 payment plan", "14% off full cash", "7% commission"],
         plan="50/50", cash=0.14, plans="oxford-cove", loc="https://maps.app.goo.gl/orznbkhTdke94kGM7",
         schedule=[(50, "In instalments before handover", "50% before handover"), (50, "On handover", "50% handover")],
         mkt="https://drive.google.com/drive/folders/1u3iiAnrIkTITz4lvnTTJzU6c8gaIwXiZ"),
    dict(match="SIERRA RESIDENTIAL", key="sierra-res", name="Sierra by Iman · Residential", area="Motor City", img="assets/sierra-by-iman-main.webp",
         offer=["8% discount", "40/60 payment plan", "22% off full cash", "7% commission"],
         plan="40/60", disc=0.08, cash=0.22, plans="sierra-by-iman", loc="https://www.google.com/maps?cid=2303450858755146668", mkt=None,
         schedule=[(40, "In instalments during construction", "40% construction"), (60, "On handover", "60% handover")]),
    dict(match="SIERRA RETAIL", key="sierra-retail", name="Sierra by Iman · Retail", area="Motor City", img="assets/sierra-by-iman-main.webp",
         offer=["6% discount", "40/60 payment plan", "20% off full cash", "7% commission"],
         plan="40/60", disc=0.06, cash=0.20, plans="sierra-by-iman", loc="https://www.google.com/maps?cid=2303450858755146668", mkt=None,
         schedule=[(40, "In instalments during construction", "40% construction"), (60, "On handover", "60% handover")]),
]
COMMISSION = 0.07
COMING = dict(name="The Element by IMAN", area="Dubai Science Park", img="img/dsp-teaser.jpg",
              tag="EOI now open", points=["EOI: AED 50,000, 100% refundable", "Priority: first come, first served", "4% pre-launch discount · 40/60 plan",
                                          "Studios from AED 684K · 1 and 2 bedrooms"],
              msg="Hi Sam, I'd like to book an EOI for The Element by IMAN, Dubai Science Park.", cta="Book an EOI with Sam →")

TYPE = {"one bedroom with study": "1 BR + Study", "two bedroom": "2 BR", "two bedroom with study": "2 BR + Study",
        "two bedroom with maid": "2 BR + Maid", "three bedroom with study": "3 BR + Study", "three bedroom with maid": "3 BR + Maid",
        "four bedroom duplex with pool": "4 BR Duplex + Pool", "studio": "Studio", "one bedroom": "1 BR", "retail": "Retail"}
e = html.escape
num = lambda s: float(s.replace(",", ""))
aed = lambda n: f"{round(n):,}"
# Light project colours, the same as the white pages on the site.
PCOL = {"113-residences": "#a8763e", "sierra-by-iman": "#5b6f4e", "15-cascade": "#1597a5", "one-sky-park": "#2b2f7a",
        "oxford-cove": "#6b6b6b", "the-element": "#6b6b6b"}
pc = lambda p: f"--c:{PCOL.get(p['plans'], '#141414')};--cd:{PCOL.get(p['plans'], '#141414')}"
anchor = lambda p, u: f"u-{p.get('key', p['plans'])}-{u['no']}"
DISC = 0.04
TMP = "/tmp/iman-offers-img"
SOLD_FILE = os.path.join(REPO, "availability", "sold.txt")


def read_sold():
    """Units Sam reported sold that are still on IMAN's newest list: {file name start: {unit, ...}}."""
    sold = {}
    if os.path.exists(SOLD_FILE):
        for line in open(SOLD_FILE):
            line = line.split("#")[0].strip()
            if ":" in line:
                k, v = line.split(":", 1)
                sold.setdefault(k.strip().upper(), set()).update(x.strip().upper() for x in v.split(",") if x.strip())
    return sold


def mark_sold(doc, first_page, units):
    """Take sold units off an attached IMAN list: their rows are blanked out."""
    for page in doc.pages(first_page, len(doc)):
        rows = [pymupdf.Rect(page.rect.x0 + 10, w[1] - 1, page.rect.x1 - 10, w[3] + 1)
                for w in page.get_text("words") if w[4].upper() in units and w[0] < page.rect.width * 0.3]
        if rows:  # IMAN's "Total" count under the table no longer matches, so leave it out
            words = page.get_text("words")
            for t in (w for w in words if w[4].lower().startswith("total")):
                rows += [pymupdf.Rect(w[:4]) for w in words if abs(w[1] - t[1]) < 2 and w[0] > t[0] and w[4].replace(",", "").isdigit()]
        for row in rows:
            page.add_redact_annot(row, fill=(1, 1, 1))
        if rows:
            page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)


def list_table(title, units):
    """An IMAN list typed in from a picture, shown as a table (sold units already left out)."""
    rows = "".join(f"<tr><td>{e(title.split(' · ')[0])}</td><td><b>{e(u['no'])}</b></td><td>{e(u['floor'])}</td><td>{e(u['view'])}</td>"
                   f"<td>{e(u['type'])}</td><td class=r>{u['suite']:,}</td><td class=r>{u['balcony']:,}</td><td class=r>{u['total']:,}</td>"
                   f"<td class=r>{u['price']:,.2f}</td><td>Available</td></tr>" for u in units)
    return (f"<section class=imanlist><h2>{e(title)}</h2><table><tr><th>Project</th><th>Unit</th><th>Floor</th><th>View</th><th>Bedroom type</th>"
            f"<th class=r>Suite</th><th class=r>Balcony</th><th class=r>Total sq ft</th><th class=r>Unit price</th><th>Status</th></tr>{rows}</table></section>")


NOTE_FILE = os.path.join(SITE, "note.txt")  # Sam's note of the day, shown on the cover
NOTE = open(NOTE_FILE).read().strip() if os.path.exists(NOTE_FILE) else ""


def parse(path):
    """Return the available units in one IMAN inventory PDF.

    When IMAN sends a list as a picture, its rows are typed into a .json file with the
    same name; that file is read instead and the picture is attached as the list.
    """
    sidecar = os.path.splitext(path)[0] + ".json"
    if os.path.exists(sidecar):
        return json.load(open(sidecar))["units"]
    lines = [l.strip() for p in pymupdf.open(path) for l in p.get_text("text").split("\n") if l.strip()]
    if lines and lines[0] == "Unit#":
        return parse_unit_first(path)
    units = []
    if any(l.startswith("RETAIL-") for l in lines):  # retail layout: unit, floor, B/R, view, internal, total, price, status
        for i, l in enumerate(lines):
            if l.startswith("RETAIL-") and lines[i + 7].lower() == "available":
                units.append(dict(no=l, floor=lines[i + 1], view=lines[i + 3], type="Retail", suite=None,
                                  balcony=None, total=num(lines[i + 5]), price=num(lines[i + 6])))
        return units
    # residential layout: project, unit, floor, category, view, type, suite, balcony, total, price, status
    project = lines[lines.index("Status") + 1].upper()
    i = lines.index("Status") + 1
    while i + 10 < len(lines) and lines[i].upper() == project:
        no, fl, _cat, view, typ, s, b, tot, price, status = lines[i + 1:i + 11]
        if status.lower() == "available":
            whole = lambda v: int(v) if v == int(v) else v
            units.append(dict(no=no, floor=fl, view=view, type=typ, suite=whole(num(s)), balcony=whole(num(b)),
                              total=whole(num(tot)), price=num(price)))
        i += 11
    return units


def parse_unit_first(path):
    """IMAN lists with the unit number first (The Element): unit, floor, category, view, type, suite, balcony, total, AED, price, status, project.
    Text cells come from the table grid; the four amounts per row are read in order from the page text."""
    import re
    doc = pymupdf.open(path)
    rows = [[(c or "").replace("\n", " ").strip() for c in r] for pg in doc for t in pg.find_tables().tables for r in t.extract()]
    rows = [r for r in rows if r and re.fullmatch(r"[A-Z]?-?\d+", r[0])]
    nums = [num(x) for x in re.findall(r"\d[\d,]*\.\d\d", "\n".join(pg.get_text() for pg in doc))]
    assert len(nums) == 4 * len(rows), (path, len(rows), len(nums))
    squash = lambda v: re.sub(r"\s+", "", v).lower()
    types = {squash(k): k.title().replace(" With ", " with ") for k in TYPE}
    whole = lambda v: int(v) if v == int(v) else v
    units = []
    for i, r in enumerate(rows):
        suite, balcony, total, price = nums[4 * i:4 * i + 4]
        assert abs(suite + balcony - total) < 1.5, r
        if r[10].lower() == "available":
            units.append(dict(no=r[0], floor=r[1], view=re.sub(r"(?<=[a-z])View", " View", r[3]), type=types.get(squash(r[4]), r[4]),
                              suite=whole(suite), balcony=whole(balcony), total=whole(total), price=price))
    return units


def jpg(path, width=1400):
    """file:// URL of a JPEG copy of an image, so Chromium embeds a small JPEG instead of a lossless copy."""
    os.makedirs(TMP, exist_ok=True)
    out = os.path.join(TMP, os.path.basename(path).rsplit(".", 1)[0] + f"-{width}.jpg")
    if not os.path.exists(out):
        im = Image.open(path).convert("RGB")
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        im.save(out, quality=80, optimize=True)
    return "file://" + out


def key(p):
    return p.get("key", p["plans"])


def short(u):
    return TYPE.get(u["type"].lower(), u["type"])


def beds(u):
    t = u["type"].lower()
    return 0 if "studio" in t else next((n for w, n in (("one", 1), ("two", 2), ("three", 3), ("four", 4), ("five", 5)) if t.startswith(w)), None)


def money(n):
    """AED amount in short form: 2.10M, 950K."""
    return f"{n / 1e6:.2f}M" if n >= 1e6 else f"{round(n / 1e3):,}K"


def stats(p, units):
    d = p.get("disc", DISC)
    low = min(u["price"] for u in units)
    b = sorted({beds(u) for u in units if beds(u) is not None})
    if units[0]["type"] == "Retail":
        kind = "Retail shops"
        rng = f"{min(u['total'] for u in units):,.0f} to {max(u['total'] for u in units):,.0f} sq ft"
    else:
        name = lambda n: "Studio" if n == 0 else f"{n} BR"
        kind = "Apartments"
        rng = name(b[0]) if len(b) == 1 else f"{name(b[0])} to {name(b[-1])}"
    return dict(n=len(units), kind=kind, rng=rng, offer=low * (1 - d), cash=low * (1 - p["cash"]) if p.get("cash") else None)


def card(p, units):
    """Project card on the overview page."""
    s = stats(p, units)
    chips = "".join(f"<li>{e(o)}</li>" for o in p["offer"])
    return f"""<a class=pcard style="{pc(p)}" href="#p-{key(p)}"><img src="{jpg(os.path.join(SITE, p['img']), 900)}" alt="">
  <div class=pcb><div class=eb>{e(p['area'])}</div><h3>{e(p['name'])}</h3>
  <div class=pn><b>{s['n']}</b> unit{'s' if s['n'] > 1 else ''} · {e(s['rng'])}</div>
  <div class=pf><span>From</span> AED {money(s['offer'])}</div>
  <ul class=chips>{chips}</ul><div class=go>View units →</div></div></a>"""


def tiles(p):
    sch = p["schedule"]
    t = '<span class=arr>›</span>'.join(f"<div class=tile><b>{pc}%</b><span>{e(lbl)}</span></div>" for pc, lbl, _ in sch)
    op = [1, .7, .45, .3]
    bar = "".join(f"<i style='flex:{n};background:var(--c);opacity:{op[min(i, 3)] if n < 50 or i < len(sch) - 1 else .15}'></i>" for i, (n, _, _) in enumerate(sch))
    return f"<div class=tiles>{t}</div><div class=bar>{bar}</div>"


def table(p, units):
    d = p.get("disc", DISC)
    retail = units[0]["type"] == "Retail"
    head = ("<tr><th>Unit</th><th>Floor</th>" + ("" if retail else "<th>Type</th>") + "<th>View</th><th class=r>Sq ft</th>"
            f"<th class=r>List price</th><th class='r hl'>Offer −{round(d * 100)}%</th>"
            + "".join(f"<th class=r>{e(sh)}</th>" for _, _, sh in p["schedule"])
            + (f"<th class='r ca'>Full cash −{round(p['cash'] * 100)}%</th>" if p.get("cash") else "") + f"<th class='r co'>Your {round(COMMISSION * 100)}%</th></tr>")
    cols = (8 if retail else 9) + len(p["schedule"]) - (0 if p.get("cash") else 1)
    groups = {}
    for u in sorted(units, key=lambda u: u["price"]):
        groups.setdefault(short(u), []).append(u)
    rows = []
    for g, us in sorted(groups.items(), key=lambda kv: ((beds(kv[1][0]) or 0), kv[1][0]["price"])):
        if not retail:
            rows.append(f"<tr class=grp><td colspan={cols}>{e(g)} <span>· {len(us)} unit{'s' if len(us) > 1 else ''} · from AED {money(us[0]['price'] * (1 - d))}</span></td></tr>")
        for u in us:
            o = u["price"] * (1 - d)
            fl = "G" if u["floor"].lower().startswith("ground") else u["floor"].split()[0]
            rows.append(f"<tr><td><a class=ulink href='#{anchor(p, u)}'>{e(u['no'])}</a></td><td>{fl}</td>"
                        + ("" if retail else f"<td>{e(short(u))}</td>") + f"<td>{e(u['view'])}</td>"
                        f"<td class=r>{u['total']:,.0f}</td><td class='r lp'>{aed(u['price'])}</td><td class='r hl'>{aed(o)}</td>"
                        + "".join(f"<td class=r>{aed(o * pc / 100)}</td>" for pc, _, _ in p["schedule"])
                        + (f"<td class='r ca'>{aed(u['price'] * (1 - p['cash']))}</td>" if p.get("cash") else "") + f"<td class='r co'>{aed(o * COMMISSION)}</td></tr>")
    return f"<table class=units><thead>{head}</thead><tbody>{''.join(rows)}</tbody></table>"


def section(p, units):
    s = stats(p, units)
    links = [f"<a href='{p['loc']}'>Location ↗</a>"] + ([f"<a href='{p['mkt']}'>Brochure &amp; marketing ↗</a>"] if p["mkt"] else [])
    if p["plans"] == "113-residences" and os.path.exists(FP113):
        links.insert(0, "<a href='#f113-1'>Floor by floor →</a>")
    facts = [(s["n"], "Units available"), (s["rng"], s["kind"]), ("AED " + money(s["offer"]), f"From, {p['plan']} offer price")] + ([
             ("AED " + money(s["cash"]), "From, full cash price")] if s["cash"] else [])
    if p.get("handover"):
        facts.append((p["handover"], "Handover"))
    return f"""<section class=proj style="{pc(p)}" id="p-{key(p)}">
  <div class=band><div><h2>{e(p['name'])}</h2><div class=bs>{e(s['kind'])} · {e(s['rng'])} · {e(p['area'])}</div></div>
    <a class=toc href="#overview">All projects ↑</a></div>
  <div class=intro><img src="{jpg(os.path.join(SITE, p['img']), 900)}" alt="">
    <div class=facts>{''.join(f'<div><b>{e(str(v))}</b><span>{e(k)}</span></div>' for v, k in facts)}</div>
    <div class=offerbox><div class=ok>The offer</div><ul class=chips>{''.join(f'<li>{e(o)}</li>' for o in p['offer'])}</ul>
      {f"<div class=bonus>{e(p['bonus'])}</div>" if p.get('bonus') else ''}
      <div class=ok style='margin-top:10px'>{e(p['plan'])} payment plan</div>{tiles(p)}
      <div class=links>{' '.join(links)}</div></div></div>
  <p class=hint>{'Sorted by price' if units[0]['type'] == 'Retail' else 'Sorted by bedrooms, then price'}. Tap a unit number for its payment schedule and floor plan.</p>
  {table(p, units)}
</section>"""


FP113 = os.path.join(SITE, "fp113.json")  # 113 floor drawings and traced unit outlines (see site/fp113_assets.py)
FCOL = {"1 Bedroom": "#4f86d9", "1 Bedroom + Study": "#2f9e8f", "2 Bedroom": "#e3a12f", "2 Bedroom + Study": "#d9603b",
        "2 Bedroom + Maid": "#8b6a3e", "3 Bedroom + Maid": "#8e5cc2", "3 Bedroom + Study": "#c2508a", "4 Bedroom Duplex + Pool": "#1f7a7a"}


def floors(p, units):
    """113 Residences floor by floor, as on the floor plans page: every unit drawn, available ones coloured by type
    (tap one for its unit page), sold ones hatched, with the floor's summary beside the drawing."""
    if p["plans"] != "113-residences" or not os.path.exists(FP113):
        return ""
    fp = json.load(open(FP113))["floors"]
    av = {u["no"]: u for u in units}
    d = p.get("disc", DISC)
    nav = lambda cur: "".join(f"<a class='fchip{' on' if f['id'] == cur else ''}{'' if any(x['no'] in av for x in f['units']) else ' none'}' href='#f113-{f['id']}'>"
                              f"{f['id']}{('<i>' + str(sum(x['no'] in av for x in f['units'])) + '</i>') if any(x['no'] in av for x in f['units']) else ''}</a>" for f in fp)
    out = []
    for f in fp:
        w, h = f["size"]
        img = jpg(os.path.join(SITE, "assets", "fp113", f"floor-{f['id']}.webp"), 1400)
        polys, labels, links = "", "", ""
        for x in f["units"]:
            pts = " ".join(f"{a},{b}" for a, b in x["poly"])
            cx = sum(a for a, _ in x["poly"]) / len(x["poly"]); cy = sum(b for _, b in x["poly"]) / len(x["poly"])
            if x["no"] in av:
                c = FCOL[x["type"]]
                polys += f"<polygon points='{pts}' fill='{c}' fill-opacity='.5' stroke='{c}' stroke-width='4'/>"
                xs = [a for a, _ in x["poly"]]; ys = [b for _, b in x["poly"]]
                links += (f"<a href='#{anchor(p, av[x['no']])}' style='left:{min(xs) / w * 100:.2f}%;top:{min(ys) / h * 100:.2f}%;"
                          f"width:{(max(xs) - min(xs)) / w * 100:.2f}%;height:{(max(ys) - min(ys)) / h * 100:.2f}%'></a>")
            else:
                polys += f"<polygon points='{pts}' fill='url(#hatch)' fill-opacity='.55' stroke='#a99d8f' stroke-width='2'/>"
            labels += f"<text x='{cx:.0f}' y='{cy:.0f}' class='{'' if x['no'] in av else 'sold'}'>{x['no']}</text>"
        svg = (f"<svg viewBox='0 0 {w} {h}'><defs><pattern id='hatch' width='10' height='10' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'>"
               f"<rect width='10' height='10' fill='#d9d2c8'/><line x1='0' y1='0' x2='0' y2='10' stroke='#b9aea0' stroke-width='4'/></pattern></defs>"
               f"<image href='{img}' width='{w}' height='{h}'/>{polys}{labels}</svg>")
        here = [x for x in f["units"] if x["no"] in av]
        types = [t for t in FCOL if any(x["type"] == t for x in f["units"])]
        tl = "".join(f"<div><span><i style='background:{FCOL[t]}'></i>{t}</span><span>{('<b>' + str(sum(x['type'] == t for x in here)) + ' available</b> · ') if any(x['type'] == t for x in here) else ''}"
                     f"{sum(x['type'] == t for x in f['units'])}</span></div>" for t in types)
        rows = "".join(f"<tr><td><a class=ulink href='#{anchor(p, av[x['no']])}'>{x['no']}</a></td><td>{e(x['type'])}</td><td class=r>{x['total']:,}</td>"
                       f"<td class='r b'>AED {aed(av[x['no']]['price'] * (1 - d))}</td></tr>" for x in sorted(here, key=lambda x: av[x["no"]]["price"]))
        lo = f" · from AED {aed(min(av[x['no']]['price'] for x in here) * (1 - d))}" if here else ""
        out.append(f"""<section class=floorpage style="{pc(p)}" id="f113-{f['id']}">
  <div class=fhead><div><div class=eb>{e(p['name'])} · Floor by floor</div><h2>{e(f['name'])}</h2></div><div class=fnav>{nav(f['id'])}</div></div>
  <div class=fbody><div class=fplan>{svg}<div class=flinks>{links}</div></div>
    <div class=fside><div class=fsum><b>{len(f['units'])}</b> units · <b class=ok>{len(here)}</b> available{lo}</div>
      <div class=ftl>{tl}</div>
      {f"<table class=ftab><tr><th>Unit</th><th>Type</th><th class=r>Sq ft</th><th class=r>Offer −{round(d * 100)}%</th></tr>{rows}</table><p class=fhint>Tap a coloured unit or its number for the payment schedule and floor plan.</p>" if here else "<p class=fhint>All units on this floor are sold.</p>"}
      <div class=fleg><span><i style='background:#e3a12f;opacity:.7'></i>Available (colour = type)</span><span><i class=hz></i>Sold</span></div></div></div>
</section>""")
    return "".join(out)


def detail(p, u):
    """One page per unit: facts, payment schedule with amounts, and the floor plan."""
    retail = u["type"] == "Retail"
    pd = p.get("disc", DISC)
    offer = u["price"] * (1 - pd)
    cash = u["price"] * (1 - p["cash"]) if p.get("cash") else None
    facts = [("Floor", u["floor"]), ("View", u["view"])]
    if retail:
        facts.append(("Area", f"{u['total']:,.2f} sq ft"))
    else:
        facts += [("Suite", f"{u['suite']:,} sq ft"), ("Balcony", f"{u['balcony']:,} sq ft"),
                  ("Total", f"{u['total']:,} sq ft · {round(u['total'] * 0.092903):,} m²")]
    plan_img = os.path.join(SITE, "assets", "plans", f"{p['plans']}-{u['no']}.webp")
    rows = "".join(f"<tr><td class=pc>{pc}%</td><td>{e(label)}</td><td class='r b'>AED {aed(offer * pc / 100)}</td></tr>" for pc, label, _ in p["schedule"])
    msg = f"Hi Sam, I'm interested in unit {u['no']} at {p['name']}. Is it still available?"
    wa = WA + "?text=" + html.escape(urllib.parse.quote(msg))
    cashcard = (f"<div class='card alt'><div class=ck>Full cash · {round(p['cash'] * 100)}% off</div>"
                f"<div class=cv>AED {aed(cash)}</div><div class=cs>You save AED {aed(u['price'] - cash)}</div></div>") if cash else ""
    plan = (f'<img src="{jpg(plan_img, 1100)}" alt="">' if os.path.isfile(plan_img) else "<p class=noplan>Floor plan available on request.</p>")
    return f"""<section class=unitpage style="{pc(p)}" id="{anchor(p, u)}">
  <div class=ucol>
    <a class=back href="#p-{key(p)}">← {e(p['name'])} list</a>
    <div class=eb style='margin-top:10px'>{e(p['name'])} · {e(p['area'])}</div>
    <h1>Unit {e(u['no'])}</h1><div class=utype>{e(short(u))}</div>
    <dl class=ufacts>{''.join(f'<div><dt>{k}</dt><dd>{e(v)}</dd></div>' for k, v in facts)}</dl>
    <div class=card><div class=ck>{p['plan']} payment plan · {round(pd * 100)}% off</div>
      <div class=cv>AED {aed(offer)}</div><div class=cs>List price <s>AED {aed(u['price'])}</s> · you save AED {aed(u['price'] - offer)}</div>
      <table class=sch><tbody>{rows}</tbody></table></div>
    {cashcard}
    <div class=comm>Your commission ({round(COMMISSION * 100)}%): <b>AED {aed(offer * COMMISSION)}</b> on the plan price{f" · <b>AED {aed(cash * COMMISSION)}</b> on cash" if cash else ""}</div>
    <a class=ask href="{wa}">Reserve unit {e(u['no'])} with Sam on WhatsApp</a>
  </div>
  <div class=plan>{plan}</div>
</section>"""


def cover(date_long, parts):
    """Cover: title and Sam on the left; one photo per project on the right, each labelled with its own offer."""
    n = sum(len(us) for _, us in parts)
    byproj = {}
    for p, us in parts:
        byproj.setdefault(p["plans"], []).append(p)
    panels = []
    for ps in byproj.values():
        title = ps[0]["name"].split(" · ")[0] if len(ps) > 1 else ps[0]["name"]
        lines = "".join(f"<div>{e(p['name'].split(' · ')[1]) + ': ' if len(ps) > 1 else ''}<b>{round(p.get('disc', DISC) * 100)}% off</b> on {p['plan']}"
                        + (f" · <b>{round(p['cash'] * 100)}% off</b> full cash" if p.get("cash") else f" · {e(p['eoi'])}" if p.get("eoi") else "") + "</div>" for p in ps)
        panels.append(f"<a class=cpanel style='{pc(ps[0])}' href='#p-{key(ps[0])}'><img src=\"{jpg(os.path.join(SITE, ps[0]['img']), 1000)}\" alt=''>"
                      f"<div class=cap><b class=cn>{e(title)}</b>{lines}</div></a>")
    return f"""<section class=cover><div class=stack>{''.join(panels)}</div>
  <div class=cin>
    <div class=logo>IMAN<small>DEVELOPERS</small></div>
    <div class=ct><div class=eb>Partner availability · {e(date_long)}</div><h1>Availability<br>&amp; Offers</h1>
      <div class=cp>{' · '.join(e(ps[0]['name'].split(' · ')[0]) for ps in byproj.values())}</div>
      <ul class=hl3><li><b>{round(COMMISSION * 100)}%</b>commission on every project</li><li><b>{n}</b>units available</li></ul>
      {f"<div class=cnote><b>Today</b>{e(NOTE)}</div>" if NOTE else ''}
      <div class=cp style='margin-top:12px;font-size:9pt'>Each project's discount is shown on its photo →</div></div>
    <div class=me><img src="{jpg(os.path.join(SITE, 'img', 'sam-jabr.jpg'), 300)}" alt="">
      <div><b>Sam Jabr</b><br><span>Senior Sales Manager · IMAN Developers</span><br>
      <a href="{WA}">WhatsApp +971 50 175 2771</a></div></div>
  </div></section>"""


def overview(parts):
    cards = "".join(card(p, us) for p, us in parts)
    # Projects in PROJECTS with no list today are shown as sold out.
    live = {p["plans"] for p, _ in parts}
    gone = list({p["plans"]: p for p in PROJECTS if p["plans"] not in live}.values())
    cards += "".join(f"""<div class="pcard sold" style="{pc(p)}"><img src="{jpg(os.path.join(SITE, p['img']), 900)}" alt="">
  <div class=pcb><div class=eb>{e(p['area'])}</div><h3>{e(p['name'].split(' · ')[0])}</h3><div class=so>Sold out</div>
  <div class=pn>Ask Sam about upcoming releases</div>{f"<a class=go href='{p['mkt']}'>Brochure &amp; marketing ↗</a>" if p.get('mkt') else ''}</div></div>""" for p in gone)
    c = COMING
    # The Element is in PROJECTS now: live it has its own card, sold out it shows in the sold-out cards, so no "coming soon" box.
    live_el = any(p["match"] == "ELEMENT" for p in PROJECTS)
    soon = "" if live_el else f"""<div class=soon><img src="{jpg(os.path.join(SITE, c['img']), 900)}" alt=""><div><div class=eb>{e(c['tag'])} · {e(c['area'])}</div>
      <h3>{e(c['name'])}</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in c['points'])}</ul>
      <a href="{WA}?text={urllib.parse.quote(c['msg'])}">{e(c['cta'])}</a></div></div>"""
    bonus = "".join(f"<div class=bonus>{e(p['bonus'])} ({e(p['name'].split(' · ')[0])})</div>" for p, _ in parts if p.get("bonus") and not p.get("eoi"))
    return f"""<section class=over id=overview>
  <div class=band><div><h2>Today's offers at a glance</h2><div class=bs>Tap a project to see its units</div></div></div>
  <div class=cards>{cards}</div>
  <div class=row2{" one" if live_el else ""}>{soon}<div class=how>{bonus}
      <div class=ok>How to use this file</div><ol><li>Tap a project card.</li><li>Tap any unit number to open its payment schedule, cash price, your commission and floor plan.</li>
      <li>Tap Sam's name at the foot of any page to WhatsApp Sam.</li></ol>
      <a class=allmkt href="https://drive.google.com/drive/folders/1LbabUTGbian6qUDhNoAPbbHC9Aelw4uq">All IMAN projects: sales &amp; marketing materials ↗</a></div>
  </div></section>"""


CSS = f"""
@font-face{{font-family:Marcellus;src:url(file://{TOOLS}/marcellus.woff2) format('woff2')}}
@font-face{{font-family:Figtree;src:url(file://{TOOLS}/figtree.woff2) format('woff2');font-weight:300 900}}
@page{{size:A4 landscape;margin:0 0 11mm}}
@page cover{{margin:0}}
:root{{--g:#141414;--g2:#ffffff;--c:#141414;--cd:#141414;--cr:#f7f7f7;--ln:#ececec;--mu:#767676}}
*{{box-sizing:border-box}}
body{{margin:0;font:9pt/1.4 Figtree,'DejaVu Sans',sans-serif;color:#141414;background:#fff}}
h1,h2,h3{{font-family:Figtree,'DejaVu Sans',sans-serif;font-weight:700;letter-spacing:-.01em;margin:0;line-height:1.08}}
a{{color:inherit}}
.eb{{font-size:7pt;letter-spacing:.16em;text-transform:uppercase;color:var(--cd);font-weight:700}}
.og{{display:inline-block;border:1px solid var(--c);color:var(--c);border-radius:99px;padding:0 7px;font-size:7pt;font-weight:800;letter-spacing:.08em;vertical-align:2px}}
.logo{{color:#141414;font-family:Marcellus,serif;letter-spacing:.42em;font-size:20pt;line-height:1}}
.logo small{{display:block;font-size:6pt;letter-spacing:.62em;margin-top:5px}}
.cover{{page:cover;position:relative;width:297mm;height:210mm;overflow:hidden;background:#fff;color:#141414}}
.stack{{position:absolute;right:0;top:0;width:47%;height:201mm;display:flex;flex-direction:column;gap:4px;background:#fff;padding-left:4px}}
.cpanel{{flex:1;position:relative;overflow:hidden;display:block;text-decoration:none;border-left:4px solid var(--c)}}
.cpanel img{{width:100%;height:100%;object-fit:cover;display:block}}
.cap{{position:absolute;left:0;bottom:0;background:rgba(255,255,255,.95);color:#141414;padding:6px 12px 7px;border-top-right-radius:10px;font-size:8.5pt;line-height:1.35}}
.cap b{{color:var(--c)}} .cap .cn{{display:block;font-weight:800;font-size:12pt;color:#141414}}
.cin{{position:relative;height:100%;padding:16mm 14mm 20mm 16mm;display:flex;flex-direction:column;justify-content:space-between;width:53%}}
.ct .eb{{color:var(--mu)}} .ct h1{{font-size:44pt;margin:8px 0 10px}}
.cp{{color:#767676;font-size:11pt}}
.hl3{{list-style:none;padding:0;margin:16px 0 0;display:flex;gap:10px}}
.hl3 li{{border:1px solid #ececec;background:#f7f7f7;border-radius:10px;padding:8px 12px;font-size:8pt;color:#767676;text-transform:uppercase;letter-spacing:.08em}}
.hl3 b{{display:block;font-weight:800;font-size:19pt;color:#141414;letter-spacing:0;text-transform:none}}
.cnote{{margin-top:14px;background:#f7f7f7;border-left:3px solid #141414;color:#141414;border-radius:10px;padding:8px 13px;font-weight:700;font-size:11pt;width:max-content;max-width:100%}}
.cnote b{{font-size:7pt;letter-spacing:.14em;text-transform:uppercase;margin-right:10px}}
.me{{display:flex;align-items:center;gap:12px;background:#f7f7f7;border:1px solid #ececec;border-radius:14px;padding:10px 16px 10px 10px;width:max-content}}
.me img{{width:62px;height:62px;border-radius:50%;object-fit:cover;object-position:50% 12%;border:2px solid #fff}}
.me b{{font-size:13pt}} .me span{{color:#767676;font-size:8.5pt}} .me a{{color:#141414;font-weight:700;text-decoration:none;font-size:10pt}}
.band{{background:#fff;color:#141414;padding:8mm 12mm 5mm;display:flex;justify-content:space-between;align-items:flex-end;border-top:5px solid var(--c);border-bottom:1px solid #ececec}}
.band h2{{font-size:24pt}} .bs{{color:#767676;font-size:9pt;margin-top:4px}}
a.toc{{color:#141414;font-weight:700;font-size:8.5pt;text-decoration:none;border:1px solid #ececec;border-radius:99px;padding:3px 11px}}
.over,.proj{{break-before:page}}
.cards{{display:grid;grid-template-columns:repeat(4,1fr);gap:9px;padding:8mm 12mm 0}}
.pcard.sold img{{filter:grayscale(1);opacity:.75}}
.so{{display:inline-block;margin:6px 0;background:#141414;color:#fff;border-radius:99px;padding:3px 12px;font-weight:800;font-size:9pt;letter-spacing:.08em;text-transform:uppercase}}
.pcard{{display:block;text-decoration:none;border:1px solid var(--ln);border-top:4px solid var(--c);border-radius:12px;overflow:hidden;background:#fff}}
.pcard img{{width:100%;height:30mm;object-fit:cover;display:block}}
.pcb{{padding:9px 11px 11px}} .pcb h3{{font-size:13.5pt;margin:3px 0 4px}}
.pn{{font-size:8.5pt;color:var(--mu)}} .pn b{{color:#141414}}
.pf{{font-weight:800;font-size:14pt;color:#141414;margin:5px 0 6px}} .pf span{{font-family:Figtree,sans-serif;font-size:7.5pt;color:var(--mu);text-transform:uppercase;letter-spacing:.1em}}
.chips{{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:4px}}
.chips li{{background:#f7f7f7;border:1px solid #ececec;color:#141414;border-radius:99px;padding:2px 8px;font-weight:700;font-size:7.5pt}}
.chips li:first-child{{background:var(--c);border-color:var(--c);color:#fff}}
.go{{margin-top:8px;font-weight:800;color:var(--cd);font-size:8.5pt}}
.row2{{display:grid;grid-template-columns:1.45fr 1fr;gap:9px;padding:9px 12mm 0}} .row2.one{{grid-template-columns:1fr}}
.soon{{display:flex;gap:12px;border:1px solid var(--ln);border-radius:12px;overflow:hidden;background:var(--cr)}}
.soon img{{width:42%;object-fit:cover}} .soon>div{{padding:10px 12px 10px 0}} .soon h3{{font-size:14pt;margin:3px 0 4px}}
.soon ul{{margin:0;padding-left:15px;font-size:8.5pt}} .soon a{{display:inline-block;margin-top:7px;font-weight:800;color:var(--cd);text-decoration:none}}
.how{{border:1px solid var(--ln);border-radius:12px;padding:11px 13px}} .how ol{{margin:5px 0 0;padding-left:16px;font-size:8.5pt}}
.allmkt{{display:block;margin-top:8px;background:#141414;color:#fff;border-radius:8px;padding:6px 10px;font-weight:800;font-size:8.5pt;text-decoration:none}}
.ok{{font-size:7pt;letter-spacing:.14em;text-transform:uppercase;font-weight:800;color:var(--cd)}}
.bonus{{background:#f7f7f7;border-left:3px solid var(--c);color:#141414;border-radius:8px;padding:6px 10px;font-weight:800;font-size:9pt;margin-bottom:9px;display:inline-block}}
.offerbox .bonus{{margin:8px 0 0}}
.intro{{display:grid;grid-template-columns:90mm 55mm 1fr;gap:10px;padding:7mm 12mm 0}}
.intro img{{width:100%;height:62mm;object-fit:cover;border-radius:12px}}
.facts{{display:flex;flex-direction:column;justify-content:space-between;border-left:3px solid var(--c);padding-left:10px}}
.facts b{{display:block;font-size:13pt;color:#141414;font-weight:800;line-height:1.1}}
.facts span{{font-size:6.8pt;text-transform:uppercase;letter-spacing:.1em;color:var(--mu);font-weight:700}}
.offerbox{{background:#f7f7f7;border:1px solid #ececec;color:#141414;border-radius:12px;padding:11px 13px}}
.offerbox .ok{{color:var(--c)}} .offerbox .chips{{margin-top:5px}} .offerbox .chips li{{background:#fff}} .offerbox .chips li:first-child{{background:var(--c);color:#fff}}
.tiles{{display:flex;align-items:center;gap:3px;margin-top:6px}}
.tile{{flex:1;background:#fff;border:1px solid #ececec;color:#141414;border-radius:8px;padding:5px 4px;text-align:center}}
.tile b{{display:block;font-size:14pt;color:#141414;line-height:1.05}} .tile span{{font-size:6.5pt;line-height:1.15;display:block}}
.arr{{color:var(--c);font-weight:900}}
.bar{{display:flex;height:5px;border-radius:3px;overflow:hidden;margin-top:6px;gap:1px}}
.links{{margin-top:9px;display:flex;gap:14px;font-weight:700;font-size:8.5pt}} .links a{{color:var(--c)}}
.hint{{margin:7px 12mm 0;font-size:7.5pt;color:var(--mu)}}
table.units{{width:calc(100% - 24mm);margin:4px 12mm 0;border-collapse:collapse;font-size:8.2pt}}
.units thead{{display:table-header-group}}
.units th{{background:#f7f7f7;color:#141414;border-bottom:2px solid var(--c);text-align:left;padding:5px 5px;font-weight:700;font-size:7pt;white-space:nowrap}}
.units th.hl{{background:var(--c);color:#fff}} .units th.ca{{background:#ececec}} .units th.co{{background:#ececec}}
.units td{{padding:3.6px 5px;border-bottom:1px solid var(--ln);font-variant-numeric:tabular-nums;white-space:nowrap}}
.units tr{{break-inside:avoid}}
.units tr.grp td{{background:#fafafa;font-weight:800;color:#141414;padding-top:5px;font-size:8pt;border-bottom:1px solid #ececec}} .grp span{{font-weight:600;color:var(--mu)}}
.units td.lp{{color:#9a9a9a;text-decoration:line-through;text-decoration-color:rgba(138,149,141,.5)}}
.units td.hl{{font-weight:800;color:#141414;background:#f7f7f7}} .units td.ca{{font-weight:700;color:var(--cd)}} .units td.co{{font-weight:700;color:#141414}}
.r{{text-align:right}} .units th.r{{text-align:right}} .b{{font-weight:700}}
a.ulink{{display:inline-block;min-width:44px;text-align:center;background:var(--c);color:#fff;border-radius:5px;padding:1px 6px;font-weight:800;text-decoration:none}}
.note{{margin:12px 12mm 0;font-size:7pt;color:var(--mu);border-top:1px solid var(--ln);padding-top:6px}}
.imanlist{{break-before:page;padding:7mm 12mm 0}}
.imanlist h2{{font-size:16pt;margin-bottom:8px;color:var(--g)}}
.imanlist table{{width:100%;border-collapse:collapse;font-size:7.6pt}}
.imanlist th{{background:#f7f7f7;text-align:left;padding:4px 5px;font-size:7.5pt}}
.imanlist td{{padding:2px 5px;border-bottom:1px solid var(--ln);font-variant-numeric:tabular-nums}}
.imanlist tr{{break-inside:avoid}}
.floorpage{{break-before:page;border-top:5px solid var(--c);padding:8mm 12mm 0;height:199mm;display:flex;flex-direction:column;gap:5mm}}
.fhead{{display:flex;justify-content:space-between;align-items:flex-end;gap:8mm}} .fhead h2{{font-size:24pt;margin-top:2px}}
.fnav{{display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end}}
.fchip{{text-decoration:none;border:1px solid var(--ln);border-radius:99px;padding:3px 9px;font-weight:800;font-size:8.5pt;display:inline-flex;gap:4px;align-items:center}}
.fchip i{{font-style:normal;background:#f7f7f7;border-radius:99px;padding:0 5px;font-size:7pt}}
.fchip.on{{background:var(--c);color:#fff;border-color:var(--c)}} .fchip.on i{{background:#fff;color:#141414}} .fchip.none{{opacity:.5}}
.fbody{{flex:1;display:grid;grid-template-columns:200mm 1fr;gap:7mm;min-height:0}}
.fplan{{position:relative;border:1px solid var(--ln);border-radius:12px;overflow:hidden;background:#fff;align-self:start}}
.fplan svg{{display:block;width:100%;height:auto}}
.fplan text{{font:800 22px Figtree,sans-serif;fill:#141414;paint-order:stroke;stroke:#fff;stroke-width:5px;text-anchor:middle;dominant-baseline:middle}}
.fplan text.sold{{fill:#8a7f73;font-weight:600}}
.flinks{{position:absolute;inset:0}} .flinks a{{position:absolute;display:block}}
.fside{{display:flex;flex-direction:column;gap:4mm}}
.fsum{{font-size:10pt;color:var(--mu)}} .fsum b{{color:var(--g)}} .fsum b.ok{{color:#2f7a4a}}
.ftl div{{display:flex;justify-content:space-between;border-bottom:1px solid var(--ln);padding:3px 0;font-size:8.5pt}}
.ftl i,.fleg i{{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px}} .ftl b{{color:#2f7a4a}}
.ftab{{width:100%;border-collapse:collapse;font-size:8.5pt}} .ftab th{{text-align:left;font-size:6.5pt;letter-spacing:.1em;text-transform:uppercase;color:var(--mu);padding:3px 4px;border-bottom:1px solid var(--ln)}}
.ftab td{{padding:4px;border-bottom:1px solid var(--ln)}} .ftab .r{{text-align:right}} .ftab .b{{font-weight:800}}
.fhint{{font-size:7.5pt;color:var(--mu);margin:0}}
.fleg{{display:flex;gap:10px;font-size:7.5pt;color:var(--mu);margin-top:auto}} .fleg i{{border-radius:2px}}
.fleg i.hz{{background:repeating-linear-gradient(45deg,#d9d2c8 0 2px,#b9aea0 2px 4px)}}
.unitpage{{break-before:page;border-top:5px solid var(--c);display:grid;grid-template-columns:100mm 1fr;gap:10mm;padding:9mm 12mm 0;height:199mm}}
.ucol h1{{font-size:30pt;margin-top:3px}} .utype{{font-size:12pt;font-weight:700;margin-top:3px}}
a.back{{display:inline-block;font-size:8.5pt;font-weight:800;color:#141414;border:1px solid #ececec;border-radius:99px;padding:3px 12px;text-decoration:none}}
.ufacts{{display:flex;flex-wrap:wrap;gap:5px 18px;margin:9px 0;padding:7px 0;border-block:1px solid var(--ln)}}
.ufacts dt{{font-size:6.5pt;text-transform:uppercase;letter-spacing:.1em;color:var(--mu)}} .ufacts dd{{margin:0;font-weight:700;font-size:8.5pt}}
.card{{border:1px solid var(--ln);border-left:3px solid var(--c);border-radius:12px;padding:9px 12px;margin-bottom:7px}}
.card.alt{{background:#f7f7f7;color:#141414}}
.ck{{font-size:7pt;text-transform:uppercase;letter-spacing:.12em;font-weight:800;color:var(--cd)}} .alt .ck{{color:var(--c)}}
.cv{{font-weight:800;font-size:18pt;margin-top:1px}}
.cs{{font-size:7.5pt;color:var(--mu)}} .alt .cs{{color:#767676}}
table.sch{{width:100%;border-collapse:collapse;margin-top:5px;font-size:8.3pt}} .sch td{{padding:3px 2px;border-bottom:1px solid var(--ln)}} .sch tr:last-child td{{border:0}}
.sch td.pc{{font-weight:800;color:var(--cd);width:34px}}
.comm{{background:#f7f7f7;border-radius:10px;padding:7px 11px;font-size:8.3pt;color:var(--g)}}
a.ask{{display:block;text-align:center;margin-top:7px;background:var(--c);color:#fff;border-radius:99px;padding:7px 12px;font-weight:800;font-size:9pt;text-decoration:none}}
.plan{{border:1px solid var(--ln);border-radius:12px;overflow:hidden;display:flex;align-items:center;justify-content:center;background:#fff;height:186mm}}
.plan img{{max-width:100%;max-height:100%;object-fit:contain}}
.noplan{{color:var(--mu)}}
"""

def direct_links(doc):
    """Turn the browser's named jumps into plain page links, which every PDF viewer follows."""
    names = doc.resolve_names()
    for page in doc:
        for link in page.get_links():
            if link["kind"] != pymupdf.LINK_NAMED:
                continue
            target = names.get(link.get("nameddest") or link.get("name") or "")
            if target is None:
                continue
            page.delete_link(link)
            page.insert_link({"kind": pymupdf.LINK_GOTO, "from": link["from"], "page": target["page"], "to": pymupdf.Point(0, 0)})


def stamp(doc):
    """Put Sam's name and number at the foot of every page, with a WhatsApp link."""
    for page in doc:
        r = page.rect
        page.draw_rect(pymupdf.Rect(0, r.height - 26, r.width, r.height), color=None, fill=(1, 1, 1))
        page.draw_line(pymupdf.Point(14, r.height - 26), pymupdf.Point(r.width - 14, r.height - 26), color=(0.925, 0.925, 0.925), width=0.8)
        w = pymupdf.get_text_length(AGENT, fontname="helv", fontsize=9)
        page.insert_text(((r.width - w) / 2, r.height - 10), AGENT, fontname="helv", fontsize=9, color=(0.08, 0.08, 0.08))
        num_ = f"{page.number + 1} / {len(doc)}"
        page.insert_text((r.width - 14 - pymupdf.get_text_length(num_, fontname="helv", fontsize=7.5), r.height - 10.5), num_,
                         fontname="helv", fontsize=7.5, color=(0.46, 0.46, 0.46))
        page.insert_link({"kind": pymupdf.LINK_URI, "from": pymupdf.Rect(0, r.height - 26, r.width, r.height), "uri": WA})


def main(date):
    global SOLD
    SOLD = read_sold()
    folder = os.path.join(REPO, "availability", date)
    pdfs = sorted(f for f in os.listdir(folder) if f.lower().endswith(".pdf") and not f.upper().startswith("IMAN"))
    parts, sources, typed = [], [], []
    for p in PROJECTS:
        # A project can have several lists on one day, for example the last full list plus a new release.
        fs = [f for f in pdfs if f.upper().startswith(p["match"] + " ") or f.upper().startswith(p["match"] + "-")]
        gone = SOLD.get(p["match"], set())
        units, seen = [], set()
        for f in fs:
            for u in parse(os.path.join(folder, f)):
                if u["no"].upper() not in gone and u["no"] not in seen:
                    seen.add(u["no"])
                    units.append(u)
        if units:
            parts.append((p, units))
            sources += [(os.path.join(folder, f), gone) for f in fs]
            for f in fs:
                if os.path.exists(os.path.join(folder, os.path.splitext(f)[0] + ".json")):
                    keep = [u for u in parse(os.path.join(folder, f)) if u["no"].upper() not in gone]
                    typed.append(list_table(f"{os.path.splitext(f)[0].split(' - ')[0]} · IMAN availability {os.path.splitext(f)[0].split(' - ')[-1]}", keep))
            print(f"{p['name']}: {len(units)} units from {', '.join(fs)}")
    dt = datetime.date.fromisoformat(date)
    d = dt.strftime("%d.%m.%Y")
    note = (f"Prices in AED from IMAN's inventory lists dated {d}. Offer price = list price less the project's plan discount; "
            "instalments are calculated on the offer price. Commission shown is an estimate on the price paid. "
            "Final price, availability and offer terms are subject to confirmation at booking. Excludes DLD and registration fees. "
            "The original IMAN inventory lists are attached at the end of this file.")
    sections = "".join(section(p, us) + floors(p, us) for p, us in parts)
    details = "".join(detail(p, u) for p, us in parts for u in sorted(us, key=lambda u: u["price"]))
    page = (f"<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body>"
            f"{cover(f'{dt.day} {dt:%B %Y}', parts)}{overview(parts)}{sections}<p class=note>{e(note)}{' <a href=#lists>Go to the lists.</a>' if typed else ''}</p>{details}{''.join(typed).replace('<section class=imanlist>', '<section class=imanlist id=lists>', 1)}</body></html>")
    tmp_html = os.path.join(folder, ".offers.html")
    tmp_pdf = os.path.join(folder, ".offers.pdf")
    open(tmp_html, "w").write(page)
    with sync_playwright() as pw:
        exe = "/opt/pw-browsers/chromium"
        b = pw.chromium.launch(executable_path=exe) if os.path.isfile(exe) else pw.chromium.launch()
        pg = b.new_page()
        pg.goto("file://" + tmp_html)
        pg.wait_for_timeout(500)
        pg.pdf(path=tmp_pdf, print_background=True, prefer_css_page_size=True)
        b.close()
    doc = pymupdf.open(tmp_pdf)
    names = doc.resolve_names()
    made = len(doc)
    toc = [[1, "Cover", 1], [1, "Offers at a glance", names["overview"]["page"] + 1]]
    for p, us in parts:
        toc.append([1, p["name"], names[f"p-{key(p)}"]["page"] + 1])
        toc += [[2, f"Floor {k[5:]}", v["page"] + 1] for k, v in names.items() if p["plans"] == "113-residences" and k.startswith("f113-")]
        toc += [[2, f"Unit {u['no']} · {short(u)}", names[anchor(p, u)]["page"] + 1] for u in sorted(us, key=lambda u: u["price"])]
    toc.append([1, "Original IMAN lists", (names["lists"]["page"] + 1) if typed else made + 1])
    for src, gone in sources:
        if os.path.exists(os.path.splitext(src)[0] + ".json"):
            continue  # shown as a typed table instead of the picture
        start = len(doc)
        doc.insert_pdf(pymupdf.open(src))
        if gone:
            mark_sold(doc, start, gone)
    direct_links(doc)
    stamp(doc)
    doc.set_toc(toc)
    doc.set_metadata({"title": f"IMAN Availability & Offers · {d}", "author": "Sam Jabr, IMAN Developers"})
    out = os.path.join(folder, f"IMAN-Availability-Sam-Jabr-{d}.pdf")  # no spaces or &: some phones fail to open such names
    doc.save(out, garbage=4, deflate=True)
    os.remove(tmp_html)
    os.remove(tmp_pdf)
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"wrote {out} ({len(doc)} pages, {os.path.getsize(out) // 1024} KB)")

if __name__ == "__main__":
    main(sys.argv[1])
