"""Build the one link for brokers: site/sam-jabr/index.html, on GitHub Pages at
https://samjabrdxb.github.io/Iman-developers-/sam-jabr/

Every unit on IMAN's lists (site/inventory.json) with price, payments, commission and bonus; search by unit,
budget or bedrooms; "send to client" makes a client page (?u=...) with the broker's own name and number and
no commission; "hold with Sam" opens WhatsApp. What's new comes from site/news.json (shown for 21 days).
"""
import datetime, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
inv = json.load(open(os.path.join(HERE, "inventory.json")))
news = json.load(open(os.path.join(HERE, "news.json")))
today = datetime.date.fromisoformat(inv["inventoryDate"])
TYPE = {"studio": "Studio", "one bedroom": "1 BR", "one bedroom with study": "1 BR + Study", "two bedroom": "2 BR",
        "two bedroom with study": "2 BR + Study", "two bedroom with maid": "2 BR + Maid", "three bedroom with maid": "3 BR + Maid",
        "three bedroom with study": "3 BR + Study", "four bedroom duplex with pool": "4 BR Duplex + Pool", "retail": "Retail"}
BEDS = lambda t: "retail" if t == "Retail" else "studio" if t == "Studio" else t[0]
S113 = [[20, "Within 30 days of booking", "خلال 30 يوم من الحجز"], [10, "Within 90 days of booking", "خلال 90 يوم من الحجز"],
        [10, "At 40% construction", "عند إنجاز 40% من البناء"], [60, "On handover", "عند التسليم"]]
S4060 = [[40, "During construction", "خلال البناء"], [60, "On handover", "عند التسليم"]]
PLAN = {"cash": ("Full cash", [[100, "On booking", "عند الحجز"]]), "60-40": ("60/40", [[60, "Now", "الآن"], [40, "On handover", "عند التسليم"]]),
        "50-50": ("50/50", [[50, "Before handover", "قبل التسليم"], [50, "On handover", "عند التسليم"]])}
# Projects shown, in this order. live: on the daily lists; the others come from older lists and are marked "confirm with Sam".
PROJ = [
    dict(id="113-residences", short="113", name="113 Residences", area="Al Sufouh Gardens", handover="Q2 2029", image="img/113-residences.jpg",
         offer=["7% commission", "6% off on 40/60", "16% off full cash", "Bonus up to AED 50K"], page="../sam-jabr-113/", pageLabel="Floor plans", live=True, color="#a8763e"),
    dict(id="sierra-by-iman", short="Retail", name="Sierra Retail", area="Motor City", handover=None, image="assets/sierra-by-iman-main.webp",
         offer=["7% commission", "6% off on 40/60", "20% off full cash", "Extra discount on approval"], page="../sam-jabr-retail/", pageLabel="Ground floor plan", live=True, color="#5b6f4e"),
    # 15 Cascade and One Sky Park (Sam, 19 Dec 2026): 4% off on 60/40, 14% off full cash, 5% commission.
    dict(id="15-cascade", short="15 Cascade", name="15 Cascade", area="Motor City", handover="Q4 2028", image="assets/15-cascade-main.webp",
         offer=["5% commission", "4% off on 60/40", "14% off full cash"], page="../sam-jabr-15-cascade/", pageLabel="Floor plans", live=True, color="#1597a5", comm=0.05, disc={"60-40": 0.04, "cash": 0.14}),
    dict(id="one-sky-park", short="One Sky Park", name="One Sky Park", area="JVC", handover="Q1 2028", image="assets/one-sky-park-main.webp",
         offer=["5% commission", "4% off on 60/40", "14% off full cash"], page="../sam-jabr-one-sky-park/", pageLabel="Floor plans", live=True, color="#2b2f7a", comm=0.05, disc={"60-40": 0.04, "cash": 0.14}),
    dict(id="one-park-square", short="One Park Square", name="One Park Square", area="JVC", handover="Q2 2028", image="assets/one-park-square-main.webp", offer=[], live=False, color="#6b6b6b"),
]
fp = json.load(open(os.path.join(HERE, "fp113.json")))
floor_of = {u["no"]: f["id"] for f in fp["floors"] for u in f["units"]}
projects, units = [], []
for d in PROJ:
    p = next(x for x in inv["projects"] if x["id"] == d["id"])
    if not p["units"]:
        continue
    projects.append(dict(id=d["id"], short=d["short"], name=d["name"], area=d["area"], handover=d["handover"], image=d["image"],
                         offer=d["offer"], color=d.get("color", "#141414"), page=d.get("page"), pageLabel=d.get("pageLabel"), old=not d["live"], listDate=p.get("listDate")))
    for u in p["units"]:
        t = TYPE.get(u["type"].lower(), u["type"])
        if d["id"] == "113-residences":
            plan, sched, disc, cash = "40/60", S113, p["discount"], p["cash"]
            bonus = 25000 if t.startswith("2") else 35000 if t.startswith("3") else 50000 if t.startswith("4") else 0
            img, link = f"assets/fp113/{u['no']}.webp", f"../sam-jabr-113/#/floor/{floor_of.get(u['no'], '1')}"
        elif d["id"] == "sierra-by-iman":
            plan, sched, disc, cash, bonus, img, link = "40/60", S4060, p["discount"], p["cash"], 0, u["planImg"], "../sam-jabr-retail/"
        else:
            plan, sched = PLAN.get(u["plan"], ("On request", []))
            disc, cash, bonus, img, link = d.get("disc", {}).get(u["plan"], 0), None, 0, u.get("planImg"), None
        units.append(dict(pid=d["id"], no=u["no"], t=t, beds=BEDS(t), floor=u.get("floor") or "", view=u.get("view") or "",
                          area=u["area"], op=u["op"], disc=disc or 0, cash=cash, planName=plan, sched=sched, bonus=bonus,
                          comm=d.get("comm", 0.07) if d["live"] else None, img=img, floorLink=link))
recent = [n for n in news if (today - datetime.date.fromisoformat(n["date"])).days <= 21]
data = dict(date=inv["inventoryDate"], base="../", projects=projects, units=units, news=recent,
            links=dict(fp113="../sam-jabr-113/", retail="../sam-jabr-retail/", mkt="https://drive.google.com/drive/folders/1LbabUTGbian6qUDhNoAPbbHC9Aelw4uq"))
tpl = open(os.path.join(HERE, "hub.tpl.html")).read()
assert tpl.count("/*DATA*/") == 1
os.makedirs(os.path.join(HERE, "sam-jabr"), exist_ok=True)
open(os.path.join(HERE, "sam-jabr", "index.html"), "w").write(tpl.replace("/*DATA*/", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")))
print("hub:", len(units), "units,", len(recent), "news")
