# Kulima Trust Field Guide (Lab 6 data)

The Kulima Trust is fictional. Its field guide is teaching material for Chapter 6 and
Lab 6, not farming advice. Released under CC BY 4.0, (c) 2026 S.S. Mfune.

| File | What it is |
|---|---|
| `build_guide.py` | Builds the PDF with reportlab. Run `python data/field_guide/build_guide.py` |
| `kulima_field_guide.pdf` | 20 A5 pages, one topic per page |
| `calendar_scan.png` | The picture used for page 20 |
| `questions.jsonl` | 30 test questions: 25 answerable, 5 not answerable from the guide |

## Things the lab relies on

- Pages 1 to 19 have a text layer. Page 20, the planting calendar, is a picture only,
  standing in for a scanned page. A plain text extractor returns nothing for it except
  the footer, so question Q25 cannot be answered until you add OCR or describe the page
  by hand. This is deliberate (see the Global and Local Lens box in Section 6.4).
- Each question lists the page or pages that hold the answer. Hit rate at k and MRR in
  Section 6.9 are computed against these pages.
- The five unanswerable questions (Q26 to Q30) ask about prices, vegetables, livestock,
  irrigation and sorghum varieties. The guide either says it does not cover them or
  mentions the topic without the answer. With the book's default settings, Q29
  (irrigation) is the one the similarity threshold lets through, because "hectare"
  and "system" match the maize planting page. The model's instruction to reply NOT IN
  GUIDE is the second line of defence.

## Where the figures come from

The farming figures were checked in December 2026 against published Zambian and FAO
extension material: rainfall by agro-ecological region; maize plant population and
spacing; Compound D as the basal fertiliser at about 200 kg per hectare; fall armyworm
identification marks and the W-shaped scouting walk of five stops of 10 plants; drying
maize below 13.5 percent moisture; and the benefit of hermetic storage against aflatoxin.
Other details (planting depths, legume spacing, cassava cutting length) are common
extension practice and are simplified for teaching.
