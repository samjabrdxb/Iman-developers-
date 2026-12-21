"""Build the facts the "Ask AI" button answers from: site/ai/<project>.json.

Each file joins Sam's notes for the project (site/ai/notes/<project>.md, written from what Sam sends)
with today's available units from site/inventory.json: list price, price after discount per plan,
and commission. The Cloudflare Worker (ai-worker/worker.js) reads these files from GitHub Pages.
Run after every availability update: python3 site/ai_build.py
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
inv = json.load(open(os.path.join(HERE, "inventory.json")))

P4060 = "40/60 (20% within 30 days of booking, 10% within 90 days, 10% at 40% construction, 60% on handover)"
PROJECTS = {
    "113-residences": dict(name="113 Residences", comm=0.07, plans={"40/60": (0.06, P4060), "Full cash": (0.16, "100% on booking")},
                           extra="Bonus on booking: AED 25,000 for 2 BR, AED 35,000 for 3 BR, AED 50,000 for 4 BR."),
    "sierra-by-iman": dict(name="Sierra Retail", comm=0.07, plans={"40/60": (0.06, "40% during construction, 60% on handover"),
                                                                  "Full cash": (0.20, "100% on booking")},
                           extra="Extra discount possible, subject to IMAN's approval (ask Sam)."),
    "15-cascade": dict(name="15 Cascade", comm=0.05, per_unit_plan=True,
                       plans={"60-40": (0.04, "60% now, 40% on handover"), "cash": (0.14, "100% on booking")}),
    "one-sky-park": dict(name="One Sky Park", comm=0.05, per_unit_plan=True,
                         plans={"60-40": (0.04, "60% now, 40% on handover"), "cash": (0.14, "100% on booking")}),
}
PLAN_NAME = {"60-40": "60/40", "cash": "Full cash"}
aed = lambda v: f"AED {round(v):,}"

os.makedirs(os.path.join(HERE, "ai"), exist_ok=True)
for pid, cfg in PROJECTS.items():
    p = next(x for x in inv["projects"] if x["id"] == pid)
    notes_path = os.path.join(HERE, "ai", "notes", pid + ".md")
    notes = open(notes_path).read().strip() if os.path.exists(notes_path) else ""
    L = [f"# {cfg['name']} by IMAN Developers",
         f"Area: {p.get('area')}. Handover: {p.get('handover')}." + (f" Construction progress: {p['progress']}%." if p.get("progress") else ""),
         f"Availability list date: {p.get('listDate') or inv['inventoryDate']}.",
         f"Commission for brokers: {round(cfg['comm'] * 100)}% of the price after discount.",
         "Payment plans and discounts: " + "; ".join(f"{PLAN_NAME.get(k, k)}: {round(d * 100)}% off, {s}" for k, (d, s) in cfg["plans"].items()) + "."]
    if cfg.get("per_unit_plan"):
        L.append("Each unit is sold on the plan shown next to it.")
    if cfg.get("extra"):
        L.append(cfg["extra"])
    L.append(f"Project page on IMAN's site: {p.get('source')}")
    L.append("\n## Available units")
    avail = [u for u in p["units"] if u.get("status", "Available") == "Available"]
    for u in avail:
        size = f"{u['area']:,.0f} sq ft total" + (f" (suite {u['suite']:,.0f}, balcony {u['balcony']:,.0f})" if u.get("balcony") else "")
        digits = "".join(c for c in u["no"] if c.isdigit())
        floor = u.get("floor") or (f"Floor {int(digits[:-2])}" if len(digits) > 2 else "")
        head = f"- {u['no']}: {u['type']}, {floor}, {u.get('view') or ''}, {size}. List price {aed(u['op'])}."
        plans = {u["plan"]: cfg["plans"][u["plan"]]} if cfg.get("per_unit_plan") and u["plan"] in cfg["plans"] else cfg["plans"]
        parts = []
        for k, (d, _) in plans.items():
            net = u["op"] * (1 - d)
            parts.append(f"{PLAN_NAME.get(k, k)}: {aed(net)} after {round(d * 100)}% off (commission {aed(net * cfg['comm'])})")
        L.append(head + " " + "; ".join(parts) + ".")
    sold = [u["no"] for u in p["units"] if u.get("status", "Available") != "Available"]
    if sold:
        L.append("Sold: " + ", ".join(sold) + ".")
    if notes:
        L.append("\n## Project details from Sam\n" + notes)
    json.dump({"project": pid, "name": cfg["name"], "facts": "\n".join(L)},
              open(os.path.join(HERE, "ai", pid + ".json"), "w"), ensure_ascii=False, indent=1)
    print(f"ai: {cfg['name']}: {len(avail)} units, notes {'yes' if notes else 'none yet'}")
