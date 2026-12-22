import sys, re
from pptx import Presentation
EN = """Retail units in Motor City
IMAN Developers, Dubai
01    DEVELOPER
10 years in the Dubai property market.
19 projects in the portfolio, 11 of them already completed.
Projects in Dubai Hills, JVC, Arjan, Motor City, Al Sufouh and Dubai Science Park.
homes in the IMAN Developers portfolio
Homes and commercial property in Motor City
Over 3.5 million m²
Master developer of the area
homes, including
16,534 apartments and 552 villas
and townhouses
824 offices and 600 shops
Source: Union Properties and DataDXB, based on the DLD register. Includes projects under construction.
What draws shoppers to Motor City
Dubai Autodrome visitors a year
Source: Union Properties, 2025
Family communities
Green Community villas and townhouses, including Casa Familia and Casa Flores
GEMS Metropole School
3,874 students in 2023/24, according to KHDA
Shops and restaurants
First Avenue Mall and The Ribbon Mall
Offices and hotel
Control Tower, Business Park and the 146-room Park Inn by Radisson
Medical centres
Emirates Hospital and Prime Medical Center
Sierra and neighbouring projects
Project
Developer
Apartments
Offices
≈ 4,340 apartments in six residential projects
As the neighbouring buildings fill up, residents’ daily shopping may bring more customers to Sierra’s shops.
Mosque and parking opposite Sierra
Mosque
Parking
Foot traffic
The DDA plan shows a mosque opposite Sierra. Daily prayers may bring people past the shop fronts several times a day.
Access by car
Parking is planned next to the mosque, making it easier for residents of nearby communities to drive in and shop.
Open the DDA map
Plots: Sierra 6740195, mosque 6740349, parking 6740208
03    PRICES IN MOTOR CITY
Price per square foot
Asking prices, AED per sq ft
Sierra list price
Sierra with 6% off
After the discount, Sierra is 13–20% cheaper than Monarch by Zane.
03    SALES IN MOTOR CITY
Shop sales at Sobha Orbis
AED per sq ft
Even the largest shop in this sample is 2.5 times smaller than Retail 02, so each deal is below the price of a Sierra unit.
Date
Tower
Area, sq ft
Price, AED
AED/sq ft
Dubai Land Department registered sales, via Property Finder.
Sierra retail units
Motor City views
Parking opposite, with a park and a mosque planned nearby.
Street entrance
Every unit opens directly onto the street.
Own parking
Each unit has its own parking spaces.
Sierra amenities
Owners can use the building’s amenities.
04    SIERRA UNITS
Size and price of each unit
Prices in AED, before fees and VAT
Unit
Area, m²
List price
With 6% off
Retail 02 has the lowest price. Retail 05 has the lowest price per square foot.
The developer confirms availability at booking.
04    FLOOR PLANS
Retail 02 and Retail 05
267.0 m² at AED 2,590 per sq ft with 6% off
365.4 m² at AED 2,409 per sq ft with 6% off
04    TECHNICAL DETAILS
What can open in Sierra’s units
No F&B
For RTA purposes, all units are designated as on-street shopping. Cafés and restaurants are not permitted.
Water and drainage
Every unit has a water supply to its toilet and a drainage outlet.
No kitchen systems
No kitchen extract ducts, gas supply or fresh air ducts (FAD).
Units are handed over shell and core. The owner’s fit-out consultant prepares the detailed MEP design as part of the fit-out.
Examples of permitted uses
•  Pharmacy
•  Optical shop
•  Cosmetics and skincare
•  Perfume shop
•  Salon and barber shop
•  Clothing boutique
•  Mobile phone shop
•  Electronics accessories
•  Computers and laptops
•  Smart home products
•  Books and stationery
•  Printing and copying
•  Florist
•  Gift shop
•  Packaged chocolates
•  Home décor
•  Pet supplies
•  Toys and kids’ products
•  Laundry drop-off
•  Tailoring and alterations
•  Travel agency
•  Real estate agency
•  Parcel collection point
•  Typing services
IMAN Developers’ answer, December 2026. The list gives examples of uses the developer suggests buyers consider.
05    PURCHASE TERMS
Standard 40/60 payment plan
standard discount
Retail 02 after discount
On booking
Within 90 days of booking
At 20% construction
On completion certificate
Amounts rounded to the dirham. VAT and fees are paid separately where they apply.
How the down payment raises the discount
Total discount off the list price
saved on Retail 02 by paying in full instead of the 40/60 plan
Paying in full gives a total discount of 18%.
Down payments of 40%, 50% and 60% add 2, 3 and 4 percentage points to the standard 6% discount.
Prices for every payment option
Price of each unit in AED, before fees and VAT
Terms
Discount
40/60 plan
40% down
50% down
60% down
100% payment
Discounts shown are totals. The buyer chooses one payment schedule.
06    RENTS IN MOTOR CITY
Retail rents in Motor City
16 listings
Property Finder has only 7 listings under Shops and 9 under Retail Spaces across the whole area.
per sq ft a year asked for a 2,188 sq ft unit in Kojak Building, completed in 2010.
Building
Annual rent, AED
AED/sq ft a year
Property Finder, December 2026. Listings may repeat. Actual contract rents may differ.
06    YIELD
Gross yield at 6% and 18% off
Annual rent per sq ft, AED. All scenarios assume 12 months of rent.
40/60 plan with 6% off
Unit
Full payment with 18% off
Gross yield is annual rent divided by the unit price after discount.
Excludes DLD fees, VAT, admin fees and service charges.
Why Sierra?
IMAN Developers’ track record
IMAN has completed 11 projects in 10 years. At Oxford Gardens the median price per sq ft rose 40% by handover. Studio 711 earned a gross yield of 8.7% a year on its purchase price.
What sets Sierra apart
Sierra stands out in Motor City for its striking architecture, extensive amenities and build quality.
A steady local customer base
Residents and office workers can become regular customers. The malls and Dubai Autodrome draw visitors from nearby areas.
Lowest price in the comparison
With 6% off, Sierra’s price per sq ft is below all four projects compared. The gap to the closest, Monarch by Zane, is 13–20%.
Spacious units
From 267 to 365 m², with room for a sales floor, display area and storage under one roof. Each unit has its own street entrance.
Payment plan and discounts
The 40/60 plan comes with 6% off, with most of the payment due on handover. A 40–60% down payment raises the discount to 8–10%; paying in full, to 18%.""".split("\n")
CATS = {'Sierra со скидкой 6%, от':'Sierra with 6% off, from','Sierra по прайсу, от':'Sierra list price, from','План 40/60':'40/60 plan','Аванс 40%':'40% down','Аванс 50%':'50% down','Аванс 60%':'60% down','Оплата 100%':'100% payment'}
cyr=lambda t:any('\u0400'<=c<='\u04ff' for c in t)
def num(t):
    t=re.sub(r'(?<=\d),(?=\d)','.',t)
    return re.sub(r'(?<=\d)[ \u00a0\u202f](?=\d{3}\b)',',',t)
p=Presentation(sys.argv[1])
def paras(sh):
    if sh.has_text_frame: yield from sh.text_frame.paragraphs
    if sh.shape_type==19:
        for r in sh.table.rows:
            for c in r.cells: yield from c.text_frame.paragraphs
orig=[]
for s in p.slides:
    for sh in s.shapes:
        for para in paras(sh):
            t=''.join(r.text for r in para.runs)
            if t.strip() and cyr(t) and t not in orig: orig.append(t)
assert len(orig)==len(EN),(len(orig),len(EN))
M=dict(zip(orig,EN))
for s in p.slides:
    for sh in s.shapes:
        for para in paras(sh):
            if not para.runs: continue
            t=''.join(r.text for r in para.runs)
            new=M.get(t) or (num(t) if t.strip() else t)
            if new!=t:
                para.runs[0].text=new
                for r in para.runs[1:]: r.text=''
        if sh.has_chart:
            for v in sh.chart.part._element.iter('{http://schemas.openxmlformats.org/drawingml/2006/chart}v'):
                if v.text in CATS: v.text=CATS[v.text]
left=[t for s in p.slides for sh in s.shapes for para in paras(sh) for t in [''.join(r.text for r in para.runs)] if cyr(t)]
print('cyrillic left:',left)
p.save(sys.argv[2])
