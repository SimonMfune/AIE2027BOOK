"""Build the Kulima Trust Field Guide PDF used in Chapter 6 and Lab 6.

The Kulima Trust is fictional, and this guide is teaching material for the book, not
farming advice. Its figures follow published sources (see README.md) but are simplified;
farmers should follow their local extension officer.
Released under CC BY 4.0, (c) 2026 S.S. Mfune. Run: python data/field_guide/build_guide.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Image as RLImage, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

HERE = Path(__file__).parent
GREEN = "#2F5D3A"

H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=14, leading=17,
                    textColor=GREEN, spaceAfter=6)
BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=9.2, leading=12.2,
                      spaceAfter=5)
NOTE = ParagraphStyle("note", parent=BODY, fontName="Helvetica-Oblique", fontSize=8.4)

# Each page: (heading, list of paragraphs or tables). One topic per page.
PAGES = [
    ("Kulima Trust Field Guide", [
        "<b>Growing, protecting and storing field crops on smallholder farms</b>",
        "Edition 3",
        "The Kulima Trust is a fictional agricultural extension charity. This guide was "
        "written as teaching material for the book <i>Become an AI Engineer in 2027</i>. "
        "It is not farming advice. Its figures follow published sources but are "
        "simplified. Always follow the advice of your local extension officer.",
        "Released under the Creative Commons Attribution 4.0 licence (CC BY 4.0).",
    ]),
    ("About this guide", [
        "This guide is for farmers and the trust's field officers. Each page covers one "
        "topic, so a field officer can photocopy a single page for a farmer group.",
        "The guide covers maize, legumes and cassava, from land preparation to storage. "
        "It does not cover vegetables, fruit trees, irrigation schemes or livestock. For "
        "those, ask your field officer to refer you to a specialist.",
        "Prices change every season, so this guide gives no prices for seed, fertiliser "
        "or grain. Ask at the trust's monthly market day for current prices.",
        "Kulima Trust field officers can be reached through the trust office in each "
        "district. The contacts page at the back lists the services the trust offers.",
    ]),
    ("Know your farming region", [
        "Zambia is divided into three agro-ecological regions, based mainly on rainfall. "
        "Knowing your region helps you choose crops and varieties.",
        "<b>Region I</b> covers the valleys and parts of the south, east and west. It "
        "receives about 600 to 800 mm of rain a year, and dry spells are frequent. Choose "
        "early-maturing varieties and drought-tolerant crops such as sorghum and millet.",
        "<b>Region II</b>, the central plateau, receives about 800 to 1,000 mm a year, "
        "with a growing season of about 100 to 140 days. Dry spells still occur. Most of "
        "the country's maize is grown here.",
        "<b>Region III</b>, the north, receives more than 1,000 mm a year. The long rains "
        "wash nutrients out of the soil, so many soils are acidic. See the page on soil "
        "acidity before planting maize in Region III.",
    ]),
    ("Preparing the land", [
        "Clear the field before the rains, but do not burn crop residues. Residues left on "
        "the surface protect the soil from heavy rain and keep moisture in.",
        "Conservation agriculture rests on three principles: disturb the soil as little "
        "as possible, keep the soil covered, and rotate crops. In practice, farmers dig "
        "permanent planting basins with a hoe, or rip lines with an ox-drawn ripper, "
        "instead of ploughing the whole field.",
        "Basins and rip lines can be prepared in the dry season, from August to October, "
        "which spreads the work and allows planting as soon as the rains arrive.",
        "Rotate cereals with legumes. Maize planted after groundnuts or soybeans usually "
        "grows better than maize planted after maize.",
    ]),
    ("Soil acidity and liming", [
        "Acidic soils, common in Region III, lock up nutrients so that fertiliser works "
        "poorly. Signs include poor growth even after fertiliser and yellowing that does "
        "not respond to top dressing.",
        "Ask your field officer for a soil test before you buy lime. The test shows the "
        "soil pH and how much lime is needed.",
        "Apply agricultural lime before planting and mix it into the planting basins or "
        "rip lines. Lime works slowly, so the full effect may take a season.",
        "Do not apply lime and urea at the same time, because some nitrogen is lost to "
        "the air when they are mixed.",
    ]),
    ("Maize: choosing seed and planting", [
        "Use certified hybrid or open-pollinated seed suited to your region. In Region I, "
        "choose early-maturing varieties.",
        "Plant with the first effective rains, usually in November or December, when the "
        "soil is moist to the depth of a hand. Early planting gives the best yields and "
        "helps the crop escape the worst of pest attacks.",
        "The aim is about 50,000 plants per hectare. A common spacing is 75 cm between "
        "rows and 25 cm between plants, with one seed per station. Plant 5 to 8 cm deep.",
        "One 25 kg bag of seed plants about one hectare at this spacing.",
    ]),
    ("Maize: fertiliser", [
        "Apply a basal fertiliser at planting. The usual basal fertiliser for smallholder "
        "maize is Compound D (10:20:10), at about 200 kg per hectare, which is four 50 kg "
        "bags. Place it beside the seed, not touching it.",
        "Top dress with urea when the maize is about knee-high, around four to six weeks "
        "after emergence. A common rate is 200 kg of urea per hectare. Apply it into moist "
        "soil about 10 cm from the plant and cover it.",
        "Where soil tests show plenty of potassium, a field officer may recommend a "
        "different basal fertiliser.",
        "Manure and compost improve the soil and can reduce the fertiliser needed, but "
        "they rarely supply enough nitrogen on their own.",
    ]),
    ("Maize: weeds and water", [
        "Weeds compete hardest in the first six weeks after emergence. Weed at least twice "
        "in this period: first two to three weeks after emergence, then again before top "
        "dressing.",
        "In conservation agriculture, a mulch of crop residues suppresses many weeds. "
        "Herbicides can reduce labour, but follow the label and wear protective clothing.",
        "During a dry spell, a mulch keeps moisture in the soil for longer. Planting basins "
        "also collect rainwater around the plant.",
        "Maize is most sensitive to drought at tasselling and silking. A dry spell at that "
        "stage cuts the yield more than at any other time.",
    ]),
    ("Fall armyworm: what it looks like", [
        "Fall armyworm is a caterpillar that feeds on maize and, less often, on sorghum "
        "and other crops. It arrived in Africa in 2016 and is now found across Zambia.",
        "Young caterpillars scrape the leaf surface, leaving pale windows. Older "
        "caterpillars eat ragged holes and leave sawdust-like droppings in the funnel "
        "(whorl) of the plant.",
        "To recognise a fall armyworm caterpillar, look for two marks: a pale upside-down "
        "Y on the head, and four large dark spots forming a square on the second-last "
        "segment of the body.",
        "The caterpillars feed mostly at night and hide deep in the whorl in the day. "
        "Look early in the morning or late in the afternoon.",
    ]),
    ("Fall armyworm: scouting and action", [
        "Scout every week from emergence until tasselling. Walk through the field in a W "
        "shape and stop at five points. At each point, check 10 plants in a row: 50 "
        "plants in all.",
        "Count the plants with fresh damage. If more than about one plant in five has "
        "fresh damage in the young crop, act. Older plants can tolerate more damage.",
        "First actions do not need chemicals: crush egg masses and young caterpillars by "
        "hand, and put a pinch of sand, ash or soil into the whorl of attacked plants.",
        "If you use a pesticide, use only one recommended by your field officer, follow "
        "the label exactly, and spray into the whorl. Never use a product banned in Zambia.",
    ]),
    ("Groundnuts", [
        "Groundnuts improve the soil for the next crop and are a valuable cash crop.",
        "Plant in rows 45 cm apart with 15 cm between plants, as soon as the rains are "
        "established. Groundnuts need calcium to fill their pods; gypsum is often applied "
        "at flowering on sandy soils.",
        "Harvest when most pods have dark marks inside the shell. Dry the plants with the "
        "pods facing up, off the ground, then remove the pods.",
        "Groundnuts are at high risk of aflatoxin. Sort out broken, shrivelled and mouldy "
        "nuts before storage and never eat or sell them.",
    ]),
    ("Soybeans", [
        "Soybeans fix nitrogen from the air with the help of rhizobium bacteria that live "
        "in nodules on the roots.",
        "In a field where soybeans have not been grown before, treat the seed with a "
        "rhizobium inoculant just before planting. Keep the inoculant cool and out of the "
        "sun, and plant the treated seed the same day.",
        "Plant in rows 45 cm apart with about 5 cm between seeds.",
        "Harvest when the pods are dry and rattle, but before they split. Thresh carefully "
        "to avoid cracking the beans.",
    ]),
    ("Cassava", [
        "Cassava survives drought better than maize and can stay in the ground for months, "
        "which makes it a reserve against hunger.",
        "Plant cuttings 20 to 25 cm long, taken from healthy, mature stems. Use only "
        "cuttings from plants with no sign of mosaic disease, which shows as yellow, "
        "twisted leaves.",
        "A common spacing is 1 m by 1 m, which gives 10,000 plants per hectare.",
        "Harvest as needed from about 12 months. Once harvested, the roots spoil within "
        "two or three days, so process or eat them quickly.",
    ]),
    ("Harvesting maize", [
        "Maize is mature when a black layer forms at the base of the grain, where it "
        "joins the cob. At this stage the grain has stopped filling, but it is still too "
        "wet to store.",
        "Leave the cobs to dry in the field only if the weather is dry and the field is "
        "safe from theft and animals. Otherwise harvest and dry them at home.",
        "Harvest damaged, rotten or insect-attacked cobs separately and do not mix them "
        "with the good grain.",
    ]),
    ("Drying and storing grain", [
        "Grain must be dry before storage. Dry maize to below 13.5 percent moisture. Ask "
        "your field officer to check it with a moisture meter if you are unsure.",
        "Dry grain on tarpaulins or a raised platform, never on bare soil, and cover it at "
        "night and when it rains.",
        "Hermetic (airtight) storage bags keep insects and mould from multiplying, because "
        "the air inside runs out of oxygen. Fill the bag, squeeze out the air, tie each "
        "layer separately and store the bags off the floor.",
        "Do not open hermetic bags often. Each opening lets fresh air in.",
    ]),
    ("Aflatoxin", [
        "Aflatoxin is a poison produced by certain moulds that grow on maize and "
        "groundnuts, especially when the crop is stressed by drought or stored damp. You "
        "cannot see, smell or taste it, and cooking does not destroy it.",
        "Eating aflatoxin over time damages the liver and stunts children's growth.",
        "To prevent it: harvest on time, dry the grain quickly and fully, sort out "
        "damaged and mouldy grain, and store in clean, dry, airtight conditions.",
        "Never feed mouldy grain to children, and do not feed it to livestock either.",
    ]),
    ("Storage pests", [
        "The larger grain borer is a small brown beetle that bores into stored maize and "
        "cassava chips and turns them to powder. Maize weevils are smaller beetles that "
        "breed inside the grain.",
        "Shelled, dry grain in hermetic bags is well protected against both. Grain stored "
        "on the cob is much harder to protect.",
        "Clean the store before the new harvest. Remove old grain, dust and husks, where "
        "pests survive between seasons.",
        "If you use a storage insecticide, use only a product recommended by your field "
        "officer and follow the label.",
    ]),
    ("Coping with drought", [
        "Dry spells during the season are becoming more common. Plan for them before "
        "planting.",
        "Grow at least one drought-tolerant crop, such as sorghum, millet or cassava, "
        "alongside maize. Choose early-maturing maize varieties in drier areas.",
        "Planting basins and mulch hold rainwater where the roots can reach it.",
        "Plant your fields over two or three weeks rather than all on one day. If a dry "
        "spell hits one planting at tasselling, another planting may escape it.",
    ]),
    ("Contacts and services", [
        "The trust's field officers visit each farmer group once a month in the growing "
        "season.",
        "The trust offers: soil testing for farmer groups; demonstration plots for "
        "conservation agriculture; and the loan of moisture meters to farmer groups.",
        "Market days are held on the first Saturday of each month at each district office.",
        "To report a new pest or disease, tell your field officer as soon as you can, and "
        "keep a sample of the damaged plant in a closed bag.",
    ]),
]

CALENDAR = [("August to October", "Prepare basins or rip lines; clean the grain store"),
            ("November to December", "Plant with the first effective rains"),
            ("December to January", "Weed twice; scout for fall armyworm every week"),
            ("Four to six weeks after emergence", "Top dress maize with urea"),
            ("April to May", "Harvest maize after the black layer forms"),
            ("May to June", "Dry grain below 13.5 percent moisture and store it")]


def calendar_image(path: Path) -> None:
    """Draw the planting calendar as a picture, as if the page had been scanned."""
    img = Image.new("RGB", (1240, 1650), "#F4F1E8")
    d = ImageDraw.Draw(img)
    try:
        big = ImageFont.truetype("DejaVuSans-Bold.ttf", 46)
        small = ImageFont.truetype("DejaVuSans.ttf", 30)
    except OSError:
        big = small = ImageFont.load_default()
    d.text((80, 90), "Planting calendar for maize", fill="#2F5D3A", font=big)
    y = 220
    for when, what in CALENDAR:
        d.text((80, y), when, fill="#222222", font=small)
        d.text((80, y + 44), "    " + what, fill="#444444", font=small)
        y += 160
    img = img.rotate(0.8, fillcolor="#F4F1E8")  # a slight tilt, like a real scan
    img.save(path)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor("#666666")
    canvas.drawString(14 * mm, 9 * mm, "Kulima Trust Field Guide")
    canvas.drawRightString(A5[0] - 14 * mm, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build(out: Path) -> None:
    doc = SimpleDocTemplate(str(out), pagesize=A5, leftMargin=14 * mm,
                            rightMargin=14 * mm, topMargin=14 * mm, bottomMargin=16 * mm,
                            title="Kulima Trust Field Guide", author="S.S. Mfune")
    story = []
    for i, (heading, paras) in enumerate(PAGES):
        story.append(Paragraph(heading, H1))
        for para in paras:
            story.append(Paragraph(para, BODY))
        if i == 0:
            story.append(Spacer(1, 8))
        story.append(PageBreak())
    scan = HERE / "calendar_scan.png"
    calendar_image(scan)
    story.append(RLImage(str(scan), width=A5[0] - 28 * mm, height=(A5[0] - 28 * mm) * 1.33))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    out = HERE / "kulima_field_guide.pdf"
    build(out)
    print(f"Wrote {out}")
