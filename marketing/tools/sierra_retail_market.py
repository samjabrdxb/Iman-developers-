"""Sierra Retail · Motor City retail investment & rental market overview: two A4 pages as JPG + one PDF."""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "marketing", "2026-12-08")
os.makedirs(OUT, exist_ok=True)
T = f"{ROOT}/availability/tools"
IMG = f"{ROOT}/site/assets/sierra-by-iman-main.webp"
SAM = f"{ROOT}/site/img/sam-jabr.jpg"
NAME = "Sierra Retail - Motor City market overview - Sam Jabr"

comps = [("Kojak Building", "2,672", "668,000", "250"), ("The Community", "3,241", "1,134,430", "350"),
         ("The Community", "4,073", "1,425,763", "350"), ("Rabdan Building", "4,858", "1,370,000", "282")]
sizes = [2800, 3000, 3200, 3500, 4000]
why = [("Growing residential population", "New residential developments will support demand for retail and daily services."),
       ("Commercial expansion", "One District’s Grade A office development is expected to attract more businesses and professionals."),
       ("Established lifestyle destinations", "Proximity to First Avenue Mall and Dubai Autodrome supports commercial activity and footfall."),
       ("Diverse tenant opportunities", "Restaurants, premium cafés, supermarkets, clinics, wellness centers and other lifestyle businesses."),
       ("Long-term growth potential", "Continued residential and commercial development may support rental growth and capital appreciation.")]

comp_rows = "".join(f"<tr><td><b>{b}</b></td><td>{s}</td><td>AED {r}</td><td class=hl>AED {p}</td></tr>" for b, s, r, p in comps)
inc_rows = "".join(f"<tr><td><b>{s:,} sq ft</b></td><td>{s*250:,}</td><td>{s*300:,}</td><td class=hl>{s*350:,}</td></tr>" for s in sizes)
why_cards = "".join(f"<div class=w><i>{i+1:02d}</i><div><b>{h}</b><p>{t}</p></div></div>" for i, (h, t) in enumerate(why))

agent = f"""<div class=agent><img src="file://{SAM}" alt=""><div><div class=n>Sam Jabr</div><div class=r>Senior Sales Manager · IMAN Developers</div></div>
 <div class=p><small>WhatsApp</small><b>+971 50 175 2771</b></div></div>"""

css = f"""
@font-face{{font-family:Marcellus;src:url(file://{T}/marcellus.woff2)}}
@font-face{{font-family:Figtree;src:url(file://{T}/figtree.woff2);font-weight:300 900}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0}}
body{{font-family:Figtree,sans-serif;color:#1b2a20;background:#fff}}
.pg{{width:794px;height:1123px;overflow:hidden;position:relative;display:flex;flex-direction:column;background:#f7f4ee;page-break-after:always}}
h1,h2{{font-family:Marcellus,serif;font-weight:400;line-height:1.05}}
.eb{{color:#c0866d;font-weight:800;letter-spacing:.18em;text-transform:uppercase;font-size:11px}}
.hero{{height:360px;background:url(file://{IMG}) 62% 40%/cover;position:relative;flex:none}}
.hero:after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(22,48,31,.15) 30%,rgba(22,48,31,.92))}}
.hero .t{{position:absolute;left:44px;right:44px;bottom:30px;z-index:1;color:#f2f5f0}}
.hero h1{{font-size:44px;margin-top:8px}} .hero h1 span{{color:#e0a88f}}
.logo{{position:absolute;top:28px;left:44px;z-index:1;color:#fff;font-family:Marcellus,serif;font-size:22px;letter-spacing:.2em}}
.logo small{{font-family:Figtree;font-size:10px;letter-spacing:.2em;opacity:.85;margin-left:8px}}
.body{{padding:26px 44px 0;display:flex;flex-direction:column;gap:20px;flex:1}}
.sec h2{{font-size:24px;color:#16301f;margin:4px 0 10px}}
.lead{{display:flex;gap:18px;align-items:center;background:#16301f;color:#f2f5f0;border-radius:16px;padding:16px 20px}}
.lead b{{font-family:Marcellus,serif;font-weight:400;font-size:34px;color:#e0a88f;white-space:nowrap;line-height:1}}
.lead b small{{display:block;font-family:Figtree;font-size:11px;letter-spacing:.14em;color:#b9c9bd;font-weight:800;margin-top:6px}}
.lead p{{font-size:13.5px;line-height:1.5;color:#d5e0d7}}
table{{width:100%;border-collapse:collapse;font-size:13.5px;font-variant-numeric:tabular-nums;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 0 0 1px #e4ddd0}}
th{{background:#efe8dc;text-align:right;color:#6d5a48;font-size:10px;letter-spacing:.12em;text-transform:uppercase;padding:9px 12px;font-weight:800}}
td{{padding:9px 12px;border-top:1px solid #eee7da;text-align:right}}
th:first-child,td:first-child{{text-align:left}}
td.hl{{color:#a5684f;font-weight:800}}
.cap{{font-size:11px;color:#7d7466;margin-top:6px}}
.w{{display:flex;gap:16px;align-items:flex-start;background:#fff;border-radius:14px;padding:14px 20px;box-shadow:0 0 0 1px #e4ddd0}}
.w i{{font-style:normal;font-family:Marcellus,serif;font-size:26px;color:#c0866d;line-height:1;width:34px;flex:none}}
.w b{{display:block;font-size:16px;color:#16301f}} .w p{{font-size:13px;color:#5c574d;line-height:1.45;margin-top:2px}}
.why{{display:grid;gap:10px}}
.strip{{height:96px;border-radius:16px;background:url(file://{IMG}) 70% 78%/cover;flex:none}}
.offer{{background:#16301f;color:#f2f5f0;border-radius:18px;padding:22px 24px}}
.offer h2{{font-size:26px;margin:6px 0 16px}}
.os{{display:flex;gap:12px}}
.o{{flex:1;background:#1f3e2b;border:1px solid #3a5a45;border-radius:14px;padding:14px 16px}}
.o.hot{{background:#c0866d;border-color:#c0866d;color:#1b120d}}
.o b{{display:block;font-family:Marcellus,serif;font-weight:400;font-size:40px;line-height:1}}
.o span{{font-size:13px;font-weight:700;opacity:.9}}
.close{{font-family:Marcellus,serif;font-size:19px;line-height:1.4;color:#16301f}}
.note{{font-size:10.5px;color:#7d7466;line-height:1.45}}
.top2{{background:#16301f;color:#f2f5f0;padding:26px 44px 22px;flex:none}}
.top2 h1{{font-size:32px;margin-top:6px}} .top2 h1 span{{color:#e0a88f}}
.agent{{margin-top:auto;display:flex;align-items:center;gap:14px;border-top:1px solid #ddd4c4;padding:16px 0 22px}}
.agent img{{width:58px;height:58px;border-radius:50%;object-fit:cover;object-position:50% 12%;border:3px solid #c0866d}}
.agent .n{{font-weight:800;font-size:17px}} .agent .r{{color:#6d665a;font-size:12.5px}}
.agent .p{{margin-left:auto;text-align:right}} .agent .p small{{display:block;color:#c0866d;font-weight:800;letter-spacing:.12em;text-transform:uppercase;font-size:10px}}
.agent .p b{{font-size:19px}}
.pn{{position:absolute;right:44px;top:30px;color:#fff;font-size:11px;letter-spacing:.14em;font-weight:700;opacity:.8;z-index:2}}
"""

p1 = f"""<section class=pg><div class=hero><div class=logo>SIERRA<small>BY IMAN · MOTOR CITY</small></div><div class=pn>1 / 2</div>
 <div class=t><div class=eb style="color:#e0a88f">Retail investment &amp; rental market overview</div><h1>Motor City retail:<br><span>rental income</span> &amp; growth</h1></div></div>
<div class=body>
 <div class=sec><div class=eb>01 · Current retail rental rates</div>
  <div class=lead style="margin-top:10px"><b>AED 250–350<small>PER SQ FT · ANNUALLY</small></b><p>Retail rental rates in Motor City for well-positioned commercial units, depending on location, visibility, accessibility and specifications.</p></div></div>
 <div class=sec><h2>Current market comparables</h2>
  <table><tr><th>Building</th><th>Size (sq ft)</th><th>Annual asking rent</th><th>Rent per sq ft</th></tr>{comp_rows}</table></div>
 <div class=sec><div class=eb>02 · Estimated annual rental income</div><h2>What a Sierra shop could earn</h2>
  <table><tr><th>Retail size</th><th>Conservative · AED 250</th><th>Moderate · AED 300</th><th>Premium · AED 350</th></tr>{inc_rows}</table>
  <div class=cap>Annual rent in AED, by rent per sq ft.</div></div>
 {agent}
</div></section>"""

p2 = f"""<section class=pg><div class=top2><div class=pn>2 / 2</div><div class=eb style="color:#e0a88f">03 · Sierra by IMAN · Motor City</div><h1>Why invest in <span>SIERRA Retail?</span></h1></div>
<div class=body>
 <div class="why">{why_cards}</div>
 <div class=offer><div class=eb style="color:#e0a88f">04 · Exclusive retail offer</div><h2>SIERRA by IMAN</h2>
  <div class=os><div class=o><b>6%</b><span>Discount</span></div><div class=o><b>40/60</b><span>Payment plan</span></div><div class="o hot"><b>7%</b><span>Broker commission</span></div></div></div>
 <div class=strip></div>
 <p class=close>Motor City is evolving into an integrated residential, commercial and lifestyle destination, creating a compelling opportunity for retail investors looking for long-term rental income and capital appreciation.</p>
 <p class=note><b>Note:</b> Rental figures are based on indicative market rates and current asking rents, not guaranteed rental income upon handover. All amounts are in AED.</p>
 {agent}
</div></section>"""

html = f"<!doctype html><html><head><meta charset=utf-8><style>{css}</style></head><body>{p1}{p2}</body></html>"
src = os.path.join(OUT, "_market.html")
open(src, "w").write(html)
# Rendered with the Node Playwright that ships with the environment.
js = """const {chromium}=require('playwright');(async()=>{const [src,out,name]=process.argv.slice(1);const b=await chromium.launch();
const pg=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:2});await pg.goto('file://'+src);await pg.waitForTimeout(800);
const els=await pg.$$('.pg');for(let i=0;i<els.length;i++)await els[i].screenshot({path:`${out}/${name} - page ${i+1}.jpg`,type:'jpeg',quality:92});
await pg.pdf({path:`${out}/${name}.pdf`,format:'A4',printBackground:true});await b.close()})();"""
subprocess.run(["node", "-e", js, src, OUT, NAME], check=True)
os.remove(src)
print("ok")
