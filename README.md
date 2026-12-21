# Iman-developers-

Sam Jabr's IMAN Developers portfolio page: projects, prices and available units, in English and Arabic.

## Files

- `site/inventory.json`: all projects and available units. Prices are the original prices from IMAN's daily inventory lists.
- `site/sam-jabr.tpl.html`: page layout, styles, text and logic.
- `site/build.py`: puts the inventory into the page and writes `site/index.html` and `site/sam-jabr.html`.
- `site/img/`, `site/assets/`: photos, project images and floor plans.

- `site/finder.tpl.html`, `site/finder_build.py`: the unit finder for brokers (budget, location, payment plan), published as its own artifact: https://claude.ai/artifact/Eg5NZJCZRwriTRGYLCwTb7. Run `python3 site/finder_build.py` after updating the inventory and publish `site/finder.html` with its images.
- `site/hub.tpl.html`, `site/hub_build.py`: the one link for brokers, https://samjabrdxb.github.io/Iman-developers-/sam-jabr/ (short link https://samjabrdxb.github.io/Iman-developers-/a/ redirects there, `site/a/index.html`): every unit with price, payments, commission and bonus; search by unit, budget or bedrooms; "Send to client" makes a client page (no commission, the broker's own name and WhatsApp); "Hold with Sam". Add sold / new units to `site/news.json` on each new list (shown for 21 days).
- `site/retail_build.py`: Sierra retail live availability, like the 113 floor plans page (ground floor drawn from `site/retail.json` and `site/assets/retail/sierra-ground.webp`, traced from the brochure key plans; sold units listed in `SOLD` in the script): https://samjabrdxb.github.io/Iman-developers-/sam-jabr-retail/
- `site/floors_build.py`: floor-plan pages like the 113 one for other projects, from `site/fp113.tpl.html`, `site/floors/<id>.json` (available units outlined on the floor images in `site/assets/floors/<id>/`, only floors with available units). When a new unit comes on a list, add its floor image and outline. 15 Cascade: https://samjabrdxb.github.io/Iman-developers-/sam-jabr-15-cascade/
- `site/more_build.py`: page for the last units at 15 Cascade and One Sky Park: https://samjabrdxb.github.io/Iman-developers-/sam-jabr-15cc-osp/ (short link https://samjabrdxb.github.io/Iman-developers-/b/, `site/b/index.html`)
- The partner PDF also has a floor-by-floor page for each 113 floor (same drawings and colours as the floor plans page, from `site/fp113.json`; tap a coloured unit for its unit page).
- `site/fp113.tpl.html`, `site/fp113_build.py`: the 113 Residences floor plans page (every floor drawn, units coloured by type, sold units hatched, tap a unit for its plan and prices). Floor drawings and unit plans are in `site/assets/fp113/`, made once by `site/fp113_assets.py` from IMAN's brochure PDFs. Run `python3 site/fp113_build.py` after updating the inventory and publish `site/fp113.html` with its images: https://claude.ai/artifact/KU6Q5Wyz8Cp9gsmMk1ed4n
- `site/finder-ja.html`: the same unit finder in Japanese (with an English button), for brokers in Japan; prices in AED with a yen guide (1 AED ≈ ¥41.5, `JPY` in `site/finder.tpl.html`): https://claude.ai/artifact/T6RPFxW5jAsAzdhcXZzqXX. `site/finder_build.py` writes both pages; publish both after each update.

- `site/note.txt`: Sam's note of the day. It shows at the top of the unit finder and on the cover of the partner PDF; change it when Sam asks and rebuild both.
- `site/note.ja.txt`: the same note in Japanese, for the Japanese unit finder; update it together with `site/note.txt`.

## 113 Residences landing page (Yandex Direct and Google Ads)

- `site/landing.tpl.html`, `site/landing_build.py`: landing page about 113 Residences only (five layouts, 2BR to 3BR + maid, with "from" prices; no unit list), built into one folder per language, each with its own privacy policy:
  - `site/ru/`: Russian, for Yandex Direct: https://samjabrdxb.github.io/Iman-developers-/ru/
  - `site/en/`: English, for Google Ads: https://samjabrdxb.github.io/Iman-developers-/en/
  - `site/ar/`: Arabic, for Google Ads: https://samjabrdxb.github.io/Iman-developers-/ar/
  - `site/ja/`: Japanese, for Google Ads: https://samjabrdxb.github.io/Iman-developers-/ja/ (prices open in JPY). A page of its own: no language buttons, and the ru/en/ar pages do not link to it.
- GitHub Pages publishes the `site/` folder on every push to `main` (`.github/workflows/pages.yml`).
- Settings at the top of `site/landing_build.py`: Telegram username, lead e-mail, Web3Forms key, Yandex Metrica counter (114052212) and Google Ads tag and conversion labels (`gads`).
- Conversion events: `lead_form`, `lead_wa_fallback`, `click_whatsapp`, `click_telegram`, `click_email`, `call`, `open_plan`. Each goes to Metrica and, when a label is set in `gads`, to Google Ads.
- Run `python3 site/landing_build.py` after updating the inventory (step 2 of the daily update).

## Japanese partner brochure

- `marketing/tools/japan_brochure.py` writes `marketing/japan/iman-japan-partner-guide.pdf`: a 2-page A4 guide in Japanese for brokers in Japan on how to sell IMAN (page 1: why Dubai, IMAN's track record, 113 Residences with prices; page 2: payment plan, how to talk to Japanese clients, buying steps, partner terms, tools with QR codes and contact). Prices come from `site/inventory.json`; rerun it after updating the inventory. It needs `pip install playwright pymupdf qrcode` and downloads Noto Sans JP once into `/tmp/iman-fonts-jp`.

- `marketing/tools/japan_strategy.py` writes `marketing/japan/iman-japan-sales-strategy.pdf`: Sam's sales strategy for Japanese brokers (affordable luxury, quality over quantity) in Japanese, 2 pages A4. The track record numbers (18 launched, 9 delivered, 2 more in December 2026, about 550 units in the 2026 boutique pipeline) are at the top of the script.
- `marketing/tools/strategy_en.py` writes `marketing/japan/iman-sales-strategy-en.pdf`: the same strategy in English, same layout and numbers (it reads them from `japan_strategy.py`).
- `marketing/tools/strategy_fr.py` writes `marketing/japan/iman-sales-strategy-fr.pdf`: the same strategy in French.
- `marketing/tools/strategy_ar.py` writes `marketing/japan/iman-sales-strategy-ar.pdf`: the same strategy in Arabic, right to left (downloads IBM Plex Sans Arabic once into `/tmp/iman-fonts-ar`).

- `site/featured.txt`: the "Best units" Sam picks, shown under the note on both unit finders (one line per bedroom count). The finders also search by unit number.

## Daily update

1. Update the units in `site/inventory.json` from the new inventory lists, and set `inventoryDate`.
2. Run `python3 site/build.py` and `python3 site/landing_build.py`.
3. Publish `site/sam-jabr.html` with its images, and commit.

## Availability lists and offers

`availability/` keeps every inventory list IMAN sends, one folder per date (`availability/YYYY-MM-DD/`), and `availability/OFFERS.md` holds the current offers and payment plans.

To make the PDF for partners, put the day's IMAN lists in `availability/YYYY-MM-DD/`, update the offers in `availability/tools/make_offers_pdf.py`, and run `python3 availability/tools/make_offers_pdf.py YYYY-MM-DD`. The PDF is landscape: a cover with Sam's photo, name, title (Senior Sales Manager) and WhatsApp number; an overview of every project's offer; one page per project with a unit table (offer price, each instalment, cash price, broker commission); and one page per unit with its payment schedule and floor plan. Every page carries Sam's name and number at the foot.

## Rules from Sam

- A unit that is missing from the newest IMAN list for its project is sold: remove it from `site/inventory.json` and from the PDF.
- When Sam says a unit is sold before IMAN sends a new list, remove it from `site/inventory.json` and add it to `availability/sold.txt`; the PDF leaves it out everywhere, including the attached IMAN lists (its row is blanked).

## Daily routine ("حدث كل الينكات وavailability")

When Sam asks to update all links and the availability:

1. `git fetch origin main` and start from the latest `main`.
2. Put any new IMAN lists in `availability/YYYY-MM-DD/`. If none came, copy the newest day's lists (113 RESIDENCES `.json` and `.pdf`, SIERRA RETAIL `.pdf`) into today's folder with today's date in the file names.
3. Update `site/inventory.json` (units and `inventoryDate`), `availability/sold.txt` and the offers if they changed.
4. Run `python3 site/hub_build.py`, `python3 site/build.py`, `python3 site/finder_build.py`, `python3 site/fp113_build.py`, `python3 site/more_build.py`, `python3 site/retail_build.py`, `python3 site/landing_build.py` (when prices change) and `python3 availability/tools/make_offers_pdf.py YYYY-MM-DD`.
5. Publish the three artifacts to their existing links:
   - Portfolio `site/sam-jabr.html`: https://claude.ai/artifact/L3BLfuLHr1aSWo6WKdnBmU
   - Unit finder `site/finder.html`: https://claude.ai/artifact/Eg5NZJCZRwriTRGYLCwTb7
   - Japanese unit finder `site/finder-ja.html`: https://claude.ai/artifact/T6RPFxW5jAsAzdhcXZzqXX
   - 113 floor plans `site/fp113.html`: https://claude.ai/artifact/KU6Q5Wyz8Cp9gsmMk1ed4n (also on GitHub Pages, with Sam's name in the link: https://samjabrdxb.github.io/Iman-developers-/sam-jabr-113/)
6. Commit, push to `main` (GitHub Pages), and send Sam `availability/YYYY-MM-DD/IMAN-Availability-Sam-Jabr-DD.MM.YYYY.pdf`.
7. Write the message of the day for broker groups: short, WhatsApp style (*bold*), with the unit finder link and the signature "*Sam Jabr* · IMAN Developers · +971 50 175 2771". Sam prefers short messages, and replies to him in Levantine Arabic.

PDF tools need `pip install pymupdf playwright qrcode pillow`.
- 113 Residences 802 is a 3 BR + Maid, the same type as 102 and 502 (Sam, 15 November 2026). IMAN's list calls it "Three Bedroom with Study": correct it whenever a new list is typed in.

## Ask AI button

Project pages (113, Sierra Retail, 15 Cascade, One Sky Park) load `site/ai/chat.js`, an "Ask AI" chat that answers from
`site/ai/<project>.json`. `python3 site/ai_build.py` builds those files from `site/inventory.json` plus Sam's notes in
`site/ai/notes/<project>.md`; run it after every availability update. The answers come from a Cloudflare Worker
(`ai-worker/worker.js`) that holds the Claude API key. The button stays hidden until `AI_URL` in `site/ai/chat.js`
is set to the Worker's address.
