import sys
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
src,out=sys.argv[1],sys.argv[2]
p=Presentation(src)
BR,INK,MUT,BG,DK,GOLD=RGBColor(0xA6,0x5C,0x32),RGBColor(0x19,0x1B,0x20),RGBColor(0x58,0x57,0x54),RGBColor(0xFC,0xF8,0xF1),RGBColor(0x19,0x1B,0x20),RGBColor(0xED,0xBE,0x88)
s=p.slides.add_slide(p.slides[9].slide_layout)
for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
s.background.fill.solid(); s.background.fill.fore_color.rgb=BG
def tb(x,y,w,h,paras,anchor=MSO_ANCHOR.TOP):
    t=s.shapes.add_textbox(Emu(x),Emu(y),Emu(w),Emu(h)); tf=t.text_frame; tf.word_wrap=True; tf.vertical_anchor=anchor
    for m in ('margin_left','margin_right','margin_top','margin_bottom'): setattr(tf,m,0)
    for i,(txt,size,bold,col,after) in enumerate(paras):
        para=tf.paragraphs[0] if i==0 else tf.add_paragraph(); para.space_after=Pt(after)
        r=para.add_run(); r.text=txt; f=r.font; f.name='Arial'; f.size=Pt(size); f.bold=bold; f.color.rgb=col
    return t
tb(571500,381000,6000000,304800,[("04    ТЕХНИЧЕСКОЕ ОПИСАНИЕ",13.5,True,BR,0)])
tb(571500,838200,11144250,762000,[("Что можно открыть в помещениях Sierra",34.5,True,INK,0)])
blocks=[("Без общепита","Для RTA все помещения оформлены как on-street shopping (уличная торговля). Кафе и рестораны в них не предусмотрены."),
 ("Вода и канализация","В каждое помещение подведена вода к санузлу, есть выпуск в канализацию."),
 ("Без кухонных систем","Кухонная вытяжка, газ и приток свежего воздуха (FAD) не предусмотрены."),
 ("Shell & core","Помещения передаются без отделки. Детальный проект инженерных систем (MEP) готовит консультант владельца в рамках отделочных работ.")]
y=1800000
for h,t in blocks:
    tb(571500,y,5250000,1050000,[(h,18,True,BR,4),(t,13.5,False,MUT,0)]); y+=1110000
box=s.shapes.add_shape(1,Emu(6250000),Emu(1800000),Emu(5370000),Emu(4330000))
box.fill.solid(); box.fill.fore_color.rgb=DK; box.line.fill.background(); box.shadow.inherit=False
tb(6550000,2000000,4800000,420000,[("Примеры разрешённой деятельности",18,True,GOLD,0)])
items=["Аптека","Оптика","Косметика и уход за кожей","Парфюмерия","Салон красоты и барбершоп","Магазин одежды","Мобильные телефоны","Аксессуары для электроники","Компьютеры и ноутбуки","Товары для умного дома","Книги и канцтовары","Печать и копирование",
 "Цветочный магазин","Магазин подарков","Шоколад и сладости","Товары для дома и декор","Зоотовары","Игрушки и детские товары","Приём в химчистку","Ателье и ремонт одежды","Турагентство","Агентство недвижимости","Пункт выдачи посылок","Оформление документов"]
for c in range(2):
    tb(6550000+c*2450000,2560000,2400000,3450000,[("•  "+it,12.5,False,BG,5.5) for it in items[c*12:(c+1)*12]])
tb(571500,6330000,11049000,320000,[("Ответ застройщика IMAN Developers, декабрь 2026 года. Список содержит примеры видов деятельности, которые застройщик предлагает рассмотреть покупателю.",10.5,False,MUT,0)])
# move new slide to position 12 (after floor plans)
lst=p.slides._sldIdLst; el=lst[-1]; lst.remove(el); lst.insert(11,el)
p.save(out)
