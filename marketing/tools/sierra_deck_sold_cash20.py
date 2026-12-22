"""Sierra deck: Retail 01 shown as sold, full cash discount 20%. Usage: fixdeck.py in.pptx out.pptx en|ru"""
import sys
from pptx import Presentation
src,out,lang=sys.argv[1:4]
RU=lang=='ru'
SOLD='Продано' if RU else 'Sold'
def money(v): s=f'{round(v):,}'; return s.replace(',','\u00a0') if RU else s
def pct(v): s=f'{v:.2f}%'; return s.replace('.',',') if RU else s
def put(cell,txt):
    para=cell.text_frame.paragraphs[0]; para.runs[0].text=txt
    for r in para.runs[1:]: r.text=''
A={2:2873.96,3:2987.42,4:3075.46,5:3933.35}; L={2:7919913,3:8261387,4:8484112,5:10079595}
CASH=0.80
p=Presentation(src)
tables=lambda i:[sh.table for sh in p.slides[i].shapes if sh.shape_type==19]
# slide 10: Retail 01 sold
t=tables(9)[0]; put(t.cell(1,3),SOLD); put(t.cell(1,4),SOLD)
# slide 15: Retail 01 column sold; 100% row at 20%
t=tables(14)[0]
for r in range(1,6): put(t.cell(r,2),SOLD)
put(t.cell(5,1),'20%')
for n in (2,3,4,5): put(t.cell(5,n+1),money(L[n]*CASH))
# slide 17: yields
t640,tcash=tables(16)
for t,k in ((t640,.94),(tcash,CASH)):
    put(t.cell(1,1),SOLD)
    for c in (2,3,4): put(t.cell(1,c),'–')
    for n in (2,3,4,5):
        price=L[n]*k
        if t is tcash: put(t.cell(n,1),money(price))
        for c,rent in zip((2,3,4),(280,300,320)): put(t.cell(n,c),pct(A[n]*rent/price*100))
# slide 14: chart bar and savings
for sh in p.slides[13].shapes:
    if sh.has_chart:
        for v in sh.chart.part._element.iter('{http://schemas.openxmlformats.org/drawingml/2006/chart}v'):
            if v.text in ('18','0.18'): v.text='20' if v.text=='18' else '0.2'
save=money(L[2]*.94-L[2]*CASH)
for i in (13,16,17):
    for sh in p.slides[i].shapes:
        if not sh.has_text_frame: continue
        for para in sh.text_frame.paragraphs:
            for r in para.runs:
                r.text=r.text.replace('18%','20%').replace('950,390',save).replace('950 390',save)
p.save(out)
