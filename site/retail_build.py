"""Build Sam's page for the Sierra by IMAN retail units, from site/inventory.json and site/retail.json.

Works like the 113 floor plans page: the ground floor drawn with every retail unit on it, available ones
coloured, sold ones hatched; tap a unit for its plan, prices, payments and commission.
Writes site/sam-jabr-retail/index.html for GitHub Pages: https://samjabrdxb.github.io/Iman-developers-/sam-jabr-retail/
"""
import datetime, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
inv = json.load(open(os.path.join(HERE, "inventory.json")))
geo = json.load(open(os.path.join(HERE, "retail.json")))
p = next(x for x in inv["projects"] if x["id"] == "sierra-by-iman")
avail = {u["no"]: u for u in p["units"] if u["type"] == "Retail"}
# Retail units sold since IMAN's first list (area from that list), shown hatched like sold units on the 113 page.
SOLD = {"RETAIL-1": 2897.97}
units = []
for no, poly in sorted(geo["polys"].items(), key=lambda kv: int(kv[0].split("-")[1])):
    u = avail.get(no)
    assert u or no in SOLD, no
    units.append(dict(no=no, name=no.replace("RETAIL-", "Retail "), poly=poly, avail=bool(u), area=u["area"] if u else SOLD[no],
                      op=u["op"] if u else None, view=u["view"] if u else "Roadside View",
                      plan=f"../assets/plans/sierra-by-iman-{no}.webp"))
data = dict(units=units, size=geo["size"], disc=p["discount"], cash=p["cash"], map=p["mapUrl"],
            date=inv["inventoryDate"])
date = datetime.date.fromisoformat(inv["inventoryDate"]).strftime("%-d %b %Y")
page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="color-scheme" content="light"><meta name="theme-color" content="#ffffff"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Sierra Retail · Sam Jabr</title>
<meta name="description" content="Live availability of the retail units at Sierra by IMAN, Motor City, with Sam Jabr, Senior Sales Manager.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Marcellus&family=Figtree:wght@400;500;600;700;800&display=swap">
<style>
:root{--c:#5b6f4e;--ink:#141414;--bronze:#5b6f4e;--bronze-2:#5b6f4e;--gold:#5b6f4e;--bg:#fff;--surface:#fff;--line:#ececec;--muted:#767676;--chip:#f7f7f7;--ok:#2f7a4a;--shade:rgba(20,20,20,.55);color-scheme:light}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Figtree,system-ui,sans-serif}
h1,h2,h3{font-family:Figtree,system-ui,sans-serif;font-weight:700;margin:0;line-height:1.1}
button{font:inherit;color:inherit;cursor:pointer}
.wrap{max-width:1240px;margin:0 auto;padding-inline:16px}
.top{background:#fff;color:var(--ink);border-bottom:1px solid var(--line)} .top .wrap{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;padding-block:14px}
.top b{font-family:Marcellus,serif;font-weight:400;font-size:24px;letter-spacing:.08em;display:inline-flex;align-items:center;gap:10px}.top b:before{content:"";width:4px;height:22px;border-radius:2px;background:var(--c)} .top b span{color:var(--gold)} .top small{color:var(--muted);font-size:13px;letter-spacing:.1em}
.band{background:var(--chip);color:var(--ink);border-bottom:2px solid var(--c)} .band .wrap{display:flex;gap:8px 18px;flex-wrap:wrap;align-items:center;padding-block:9px;font-size:14px}
.band b{letter-spacing:.16em;font-size:12.5px;color:var(--c)} .band span{font-weight:600}
.main{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:14px;margin-top:14px;align-items:start}
.plan{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:10px}
.plan svg{display:block;width:100%;height:auto;background:#fff;border-radius:8px}
.plan polygon{cursor:pointer;transition:fill-opacity .15s} .plan polygon:hover{fill-opacity:.7}
.plan text{font:800 40px Figtree,sans-serif;fill:#2a1f17;paint-order:stroke;stroke:#fff;stroke-width:9px;pointer-events:none;text-anchor:middle;dominant-baseline:middle}
.plan text.sold{fill:#8a7f73;font-weight:600}
.legend{display:flex;gap:6px 14px;flex-wrap:wrap;font-size:12.5px;color:var(--muted);margin-top:8px}
.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:-1px;margin-right:5px}
.side{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:16px 18px;display:grid;gap:10px;position:sticky;top:10px}
.side h2{font-size:26px;color:var(--c)} .side .sub{color:var(--muted);font-size:14px} .side .sub b.av{color:var(--ok)}
.tiles{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}
.tile{background:var(--chip);border-radius:10px;padding:8px 10px} .tile b{display:block;font-family:Figtree,sans-serif;font-weight:700;font-size:24px;line-height:1} .tile span{font-size:12px;color:var(--muted);font-weight:700}
.tile.hot{background:var(--c);color:#fff} .tile.hot span{color:#fff}
.extra{background:var(--chip);color:var(--ink);border-left:3px solid var(--c);border-radius:10px;padding:8px 12px;font-weight:700;font-size:14px} .extra b{color:var(--gold)}
.links{display:flex;gap:8px;flex-wrap:wrap}
.btn{display:inline-flex;justify-content:center;align-items:center;border-radius:99px;padding:10px 16px;font-weight:800;text-decoration:none}
.btn.wa{background:var(--bronze);color:#fff;flex:1} .btn.gh{border:1px solid var(--line);color:inherit}
.hint{font-size:13px;color:var(--muted);margin:0}
.tbl{background:var(--surface);border:1px solid var(--line);border-top:2px solid var(--c);border-radius:14px;margin-block:14px 10px;overflow:hidden}
.tbl h3{font-size:22px;padding:12px 14px;border-bottom:1px solid var(--line)}
.scroll{overflow-x:auto} table{width:100%;border-collapse:collapse;font-size:14px}
th{text-align:start;font-size:11.5px;letter-spacing:.1em;color:var(--muted);font-weight:800;padding:9px 12px;white-space:nowrap;border-bottom:1px solid var(--line)}
td{padding:9px 12px;border-bottom:1px solid var(--line);white-space:nowrap} tr.u{cursor:pointer} tr.u:hover td{background:var(--chip)}
.r{text-align:end} .st{font-size:12px;font-weight:800;border-radius:99px;padding:2px 9px} .st.a{background:#e3f2e8;color:#1f5e37} .st.s{background:var(--chip);color:var(--muted)}
.foot{color:var(--muted);font-size:12.5px;padding-block:6px 30px} .foot b{color:var(--ink)}
dialog{border:0;border-radius:16px;padding:0;width:min(980px,96vw);max-height:92vh;background:var(--surface);color:var(--ink)}
dialog::backdrop{background:var(--shade)}
.dh{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line);gap:10px}
.dh h3{font-size:24px} .dh button{border:0;background:var(--chip);border-radius:99px;width:34px;height:34px;font-size:20px;flex:none}
.db{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:16px;padding:16px;overflow:auto;max-height:calc(92vh - 60px)}
.db img{width:100%;height:auto;background:#fff;border-radius:10px;border:1px solid var(--line)}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:8px 14px;margin:0} .facts dt{font-size:11px;letter-spacing:.12em;color:var(--muted);font-weight:800} .facts dd{margin:0;font-weight:700}
.price{border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin-top:12px}
.price .k{font-size:11.5px;letter-spacing:.12em;color:var(--bronze);font-weight:800} .price .v{font-family:Figtree,sans-serif;font-weight:700;font-size:30px;line-height:1.15} .price s{color:var(--muted);font-size:13px}
.sch{width:100%;margin-top:8px;font-size:13.5px;border-collapse:collapse} .sch td{padding:5px 0;border-bottom:1px solid var(--line)} .sch td:last-child{text-align:end;font-weight:700}
.bon{margin-top:10px;background:var(--chip);color:var(--ink);border-left:3px solid var(--c);border-radius:10px;padding:9px 12px;font-weight:700;font-size:14px} .bon b{color:var(--gold)}
.soldbox{margin-top:12px;background:var(--chip);border-radius:12px;padding:12px 14px;color:var(--muted);font-weight:600}
@media (max-width:860px){.main{grid-template-columns:1fr}.side{position:static}.db{grid-template-columns:1fr}.plan text{font-size:56px;stroke-width:12px}}
</style></head><body>
<header class=top><div class=wrap><b>SIERRA <span>RETAIL</span></b><small>by IMAN · Motor City</small></div></header>
<div class=band><div class=wrap><b>LIVE AVAILABILITY</b><span id=bandv></span></div></div>
<main class=wrap>
 <div class=main>
  <section class=plan><svg id=svg role=img aria-label="Ground floor retail plan"></svg>
   <div class=legend><span><i style="background:#5b6f4e;opacity:.6"></i>Available</span><span><i style="background:repeating-linear-gradient(45deg,#d9d2c8 0 3px,#b9aea0 3px 5px)"></i>Sold</span><span>Road 20.40 m at the top · parking at the front</span></div></section>
  <aside class=side id=side></aside>
 </div>
 <section class=tbl><h3>Retail units</h3><div class=scroll><table><thead><tr><th>UNIT</th><th>VIEW</th><th class=r>AREA SQ FT</th><th class=r>40/60 PRICE</th><th class=r>FULL CASH</th><th>STATUS</th></tr></thead><tbody id=tbody></tbody></table></div></section>
 <p class=foot id=foot></p>
</main>
<dialog id=dlg><div class=dh><h3 id=dt></h3><button type=button id=dx aria-label=Close>×</button></div><div class=db id=dbody></div></dialog>
<script>
const D=/*DATA*/;
const WA="971501752771",COL="#5b6f4e";
const fmt=n=>Math.round(n).toLocaleString("en-US");
const $=s=>document.querySelector(s);
const waHref=t=>"https://wa.me/"+WA+"?text="+encodeURIComponent(t);
const AV=D.units.filter(u=>u.avail);
const dp=Math.round(D.disc*100),cp=Math.round(D.cash*100);
const [y,mo,da]=D.date.split("-");const dateTxt=new Date(+y,mo-1,+da).toLocaleDateString("en-GB",{day:"numeric",month:"short",year:"numeric"});
$("#bandv").textContent=`${AV.length} of ${D.units.length} retail units available · ${dp}% off on 40/60 · ${cp}% off full cash · 7% commission · Updated ${dateTxt}`;
const [w,h]=D.size;
let s=`<defs><pattern id="hatch" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="16" height="16" fill="#d9d2c8"/><line x1="0" y1="0" x2="0" y2="16" stroke="#b9aea0" stroke-width="7"/></pattern></defs><image href="../assets/retail/sierra-ground.webp" width="${w}" height="${h}"/>`,lab="";
for(const u of D.units){const pts=u.poly.map(p=>p.join(",")).join(" ");
  const cx=u.poly.reduce((a,p)=>a+p[0],0)/u.poly.length,cy=u.poly.reduce((a,p)=>a+p[1],0)/u.poly.length;
  s+=`<polygon data-no="${u.no}" points="${pts}" fill="${u.avail?COL:"url(#hatch)"}" fill-opacity="${u.avail?.45:.6}" stroke="${u.avail?COL:"#a99d8f"}" stroke-width="${u.avail?6:3}"><title>${u.name} · ${u.avail?"Available":"Sold"}</title></polygon>`;
  lab+=`<text x="${cx}" y="${cy}" class="${u.avail?"":"sold"}">${u.name.replace("Retail ","R")}</text>`}
$("#svg").setAttribute("viewBox",`0 0 ${w} ${h}`);$("#svg").innerHTML=s+lab;
const lo=Math.min(...AV.map(u=>u.op*(1-D.disc)));
$("#side").innerHTML=`<div><h2>Ground Floor · Retail</h2><div class="sub"><b>${D.units.length}</b> retail units · <b class="av">${AV.length}</b> available · from AED ${fmt(lo)}</div></div>
 <div class="tiles"><div class="tile hot"><b>7%</b><span>Commission</span></div><div class="tile"><b>${dp}%</b><span>Off on 40/60</span></div><div class="tile"><b>40/60</b><span>Payment plan</span></div><div class="tile"><b>${cp}%</b><span>Off full cash</span></div></div>
 <div class="extra">Extra discount <b>subject to approval</b></div>
 <p class="hint">All on the ground floor, facing the main road. Tap a unit on the plan or in the table for its plan and prices.</p>
 <div class="links"><a class="btn wa" href="${waHref("Hi Sam, I'm interested in the Sierra retail units. Can you send me details?")}" target="_blank" rel="noopener">Ask Sam on WhatsApp</a><a class="btn gh" href="${D.map}" target="_blank" rel="noopener">Location ↗</a></div>`;
$("#tbody").innerHTML=D.units.map(u=>`<tr class="u" data-no="${u.no}"><td><b>${u.name}</b></td><td>${u.view}</td><td class="r">${fmt(u.area)}</td><td class="r">${u.avail?"AED "+fmt(u.op*(1-D.disc)):"–"}</td><td class="r">${u.avail?"AED "+fmt(u.op*(1-D.cash)):"–"}</td><td><span class="st ${u.avail?"a":"s"}">${u.avail?"Available":"Sold"}</span></td></tr>`).join("");
$("#foot").innerHTML=`Plans from IMAN's Sierra brochure; prices from IMAN's latest Sierra retail list. Prices, availability and offers are confirmed at booking; DLD and registration fees are extra.<br><b>Sam Jabr</b> · Senior Sales Manager · IMAN Developers · <a href="https://wa.me/${WA}">WhatsApp +971 50 175 2771</a>`;
function openUnit(no){const u=D.units.find(x=>x.no===no);if(!u)return;
  $("#dt").textContent=`${u.name} · Sierra by IMAN`;
  const facts=[["FLOOR","Ground Floor"],["VIEW",u.view],["AREA",`${fmt(u.area)} sq ft · ${fmt(u.area*.092903)} m²`],["STATUS",u.avail?"Available":"Sold"]];
  let money;
  if(u.avail){const o=u.op*(1-D.disc),c=u.op*(1-D.cash);
    money=`<div class="price"><div class="k">40/60 PAYMENT PLAN · ${dp}% OFF</div><div class="v">AED ${fmt(o)}</div><s>List price AED ${fmt(u.op)}</s>
      <table class="sch"><tr><td>40% · During construction</td><td>AED ${fmt(o*.4)}</td></tr><tr><td>60% · On handover</td><td>AED ${fmt(o*.6)}</td></tr></table></div>
      <div class="price"><div class="k">FULL CASH · ${cp}% OFF</div><div class="v">AED ${fmt(c)}</div></div>
      <div class="bon">Your 7% commission: <b>AED ${fmt(o*.07)}</b><br>Extra discount subject to approval</div>
      <p style="margin-top:12px"><a class="btn wa" href="${waHref(`Hi Sam, is ${u.name} at Sierra by IMAN, Motor City still available? I have a client for it.`)}" target="_blank" rel="noopener">Reserve ${u.name} with Sam</a></p>`}
  else money=`<div class="soldbox">${u.name} is sold. <a href="${waHref("Hi Sam, which Sierra retail units are still available?")}" target="_blank" rel="noopener">Ask Sam about the available ones</a></div>`;
  $("#dbody").innerHTML=`<div><img src="${u.plan}" alt="Plan of ${u.name}"></div><div><dl class="facts">${facts.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join("")}</dl>${money}</div>`;
  $("#dlg").showModal()}
$("#svg").addEventListener("click",e=>{const p=e.target.closest("polygon");if(p)openUnit(p.dataset.no)});
$("#tbody").addEventListener("click",e=>{const r=e.target.closest("tr[data-no]");if(r)openUnit(r.dataset.no)});
$("#dx").onclick=()=>$("#dlg").close();$("#dlg").addEventListener("click",e=>{if(e.target.id==="dlg")e.target.close()});
</script>
<script src="../ai/chat.js" data-project="sierra-by-iman" data-name="Sierra Retail" data-color="#5b6f4e" defer></script>
</body></html>
"""
os.makedirs(os.path.join(HERE, "sam-jabr-retail"), exist_ok=True)
open(os.path.join(HERE, "sam-jabr-retail", "index.html"), "w").write(page.replace("/*DATA*/", json.dumps(data, separators=(",", ":"))))
print("retail page:", len(avail), "available of", len(units))
