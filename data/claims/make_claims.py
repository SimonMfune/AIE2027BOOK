"""Write the 20 fictional Linga Insure claim emails used in Chapter 5 and Lab 5.

Every person, policy number and event here is invented for the book.
Released under CC BY 4.0, (c) 2026 S.S. Mfune. Run: python data/claims/make_claims.py
"""
import json
from pathlib import Path

HERE = Path(__file__).parent

# Each claim: the email text, then the fields a correct extraction returns.
# A field the email does not state is None: a model must not invent it.
CLAIMS = [
    ("""Good morning,
I was involved in an accident on Great East Road near Arcades on 3 November 2026 at about
7:40 am. A minibus pulled out without indicating and hit the front left side of my Toyota.
My policy number is LI-MTR-204518. The panel beater at Kafue Road has quoted K18,750 for
the bumper, headlamp and wing. Police report attached.
Regards, Chanda Mulenga""",
     dict(policy_number="LI-MTR-204518", claimant_name="Chanda Mulenga", claim_type="motor",
          incident_date="2026-11-03", amount_zmw=18750.0, location="Great East Road, Lusaka")),
    ("""Dear Sir/Madam
A pipe burst in the ceiling of our house in Kabulonga on 28 October 2026 while we were away.
Water damaged the lounge carpet, a sofa and the TV cabinet. Total estimate from the
contractor is K42,300. Policy LI-HH-118204.
Mutale Banda""",
     dict(policy_number="LI-HH-118204", claimant_name="Mutale Banda", claim_type="household",
          incident_date="2026-10-28", amount_zmw=42300.0, location="Kabulonga, Lusaka")),
    ("""Hello Linga team,
My laptop bag was stolen from my hotel room in Johannesburg on 12 Nov 2026. It had my laptop
and camera, value around K31,000 together. I have a police case number from Sandton.
I'm on the family travel cover but I can't find the policy number, can you look it up
under my name? Natasha Phiri""",
     dict(policy_number=None, claimant_name="Natasha Phiri", claim_type="travel",
          incident_date="2026-11-12", amount_zmw=31000.0, location="Johannesburg")),
    ("""To claims
Fire at our shop in Kamwala market on the night of 5 November 2026. Electrical fault
according to the fire brigade. Stock of fabric and two sewing machines destroyed. We
estimate the loss at K96,500 and we have been closed since. Business policy LI-BUS-300871.
Joseph Mwansa, Mwansa Tailoring""",
     dict(policy_number="LI-BUS-300871", claimant_name="Joseph Mwansa", claim_type="business",
          incident_date="2026-11-05", amount_zmw=96500.0, location="Kamwala market, Lusaka")),
    ("""Hi,
Someone reversed into my parked car at Manda Hill yesterday and drove off. Rear bumper is
cracked. I haven't got a quote yet. Policy no. LI-MTR-209933.
Thanks, Bupe Chileshe""",
     dict(policy_number="LI-MTR-209933", claimant_name="Bupe Chileshe", claim_type="motor",
          incident_date=None, amount_zmw=None, location="Manda Hill, Lusaka")),
    ("""Good day
Thieves broke into our house in Chelston on 19/10/2026 and took a fridge, a microwave and
a 55-inch TV. Replacement cost is about K27,800 from Game. Our household policy is
LI-HH-120557. A police report was filed at Chelston Police Station.
Kind regards
Grace Zulu""",
     dict(policy_number="LI-HH-120557", claimant_name="Grace Zulu", claim_type="household",
          incident_date="2026-10-19", amount_zmw=27800.0, location="Chelston, Lusaka")),
    ("""Dear Linga Insure,
My flight from Lusaka to Dubai on 8 November 2026 was cancelled and I had to pay for a
hotel and a new ticket, K14,200 in total. Receipts attached. I bought travel insurance
through you in September.
Yours faithfully, Musonda Kapwepwe""",
     dict(policy_number=None, claimant_name="Musonda Kapwepwe", claim_type="travel",
          incident_date="2026-11-08", amount_zmw=14200.0, location="Lusaka")),
    ("""Claim for motor accident
Date: 15 October 2026
Place: Ndola-Kitwe dual carriageway, near Chingola turn-off
My car was hit from behind by a truck. Damage to boot and rear lights. Quote K23,450.
Policy: LI-MTR-198871
Name: Kelvin Siame""",
     dict(policy_number="LI-MTR-198871", claimant_name="Kelvin Siame", claim_type="motor",
          incident_date="2026-10-15", amount_zmw=23450.0,
          location="Ndola-Kitwe dual carriageway")),
    ("""Hello
Lightning struck our house in Chipata on 2 November 2026 and destroyed the DSTV decoder,
the fridge and the inverter. The electrician estimates K19,600 to replace everything.
Please advise what documents you need.
Ruth Tembo""",
     dict(policy_number=None, claimant_name="Ruth Tembo", claim_type="household",
          incident_date="2026-11-02", amount_zmw=19600.0, location="Chipata")),
    ("""Dear Claims,
Our bakery in Kitwe lost power for four days after a transformer failure from 21 to 24
October 2026 and all our stock in the freezers spoilt. We lost about K38,900 in stock and
sales. Policy number LI-BUS-301246.
Peter Mumba, Mumba Bakeries""",
     dict(policy_number="LI-BUS-301246", claimant_name="Peter Mumba", claim_type="business",
          incident_date="2026-10-21", amount_zmw=38900.0, location="Kitwe")),
    ("""Hi Linga,
While on holiday in Livingstone on 30 Oct 2026 my son fell at the falls and broke his
wrist. Hospital bill was K8,350. We are on travel policy LI-TRV-450113.
Thank you, Esther Lungu""",
     dict(policy_number="LI-TRV-450113", claimant_name="Esther Lungu", claim_type="travel",
          incident_date="2026-10-30", amount_zmw=8350.0, location="Livingstone")),
    ("""Good afternoon
My windscreen was cracked by a stone from a truck on the Kafue Road on Saturday 7
November 2026. Auto glass quote is K6,900. Motor policy LI-MTR-211408.
Regards
Daniel Ngoma""",
     dict(policy_number="LI-MTR-211408", claimant_name="Daniel Ngoma", claim_type="motor",
          incident_date="2026-11-07", amount_zmw=6900.0, location="Kafue Road")),
    ("""To whom it may concern,
I wish to report water damage to my flat in Rhodes Park. The neighbour upstairs left a tap
running. My bed and wardrobe are ruined. I don't have a figure yet. Policy LI-HH-121930.
Sincerely, Lombe Sakala""",
     dict(policy_number="LI-HH-121930", claimant_name="Lombe Sakala", claim_type="household",
          incident_date=None, amount_zmw=None, location="Rhodes Park, Lusaka")),
    ("""Claims dept,
Two of our delivery motorbikes were stolen from our yard in Matero overnight on
9 November 2026. Each was worth K21,000, so K42,000 in total. Our business cover is
LI-BUS-302018.
Agness Mwale, QuickDrop Couriers""",
     dict(policy_number="LI-BUS-302018", claimant_name="Agness Mwale", claim_type="business",
          incident_date="2026-11-09", amount_zmw=42000.0, location="Matero, Lusaka")),
    ("""Hello,
I hit a pothole on the Mumbwa road on 26 October 2026 and burst two tyres and bent a rim.
Tyre shop quote is K9,480. I'm insured with you but I'm writing from my phone and don't
have the documents with me.
Yours, Chilufya Mwila""",
     dict(policy_number=None, claimant_name="Chilufya Mwila", claim_type="motor",
          incident_date="2026-10-26", amount_zmw=9480.0, location="Mumbwa road")),
    ("""Dear Linga Insure
My luggage did not arrive when I landed in Lusaka from Nairobi on 4 November 2026. It has
now been missing for over a week. Value of the contents is about K16,700. My travel
policy is LI-TRV-451870.
Best regards, Victor Hamoonga""",
     dict(policy_number="LI-TRV-451870", claimant_name="Victor Hamoonga", claim_type="travel",
          incident_date="2026-11-04", amount_zmw=16700.0, location="Lusaka")),
    ("""Hi there
Strong winds on 1 November 2026 blew part of the roof off our house in Kalingalinga.
Roofer says K33,250 to repair sheets and trusses. Household policy LI-HH-119645.
Thanks
Memory Nyirenda""",
     dict(policy_number="LI-HH-119645", claimant_name="Memory Nyirenda",
          claim_type="household", incident_date="2026-11-01", amount_zmw=33250.0,
          location="Kalingalinga, Lusaka")),
    ("""Dear team,
A customer slipped on a wet floor in our pharmacy in Woodlands on 13 October 2026 and is
now claiming medical costs from us. Her lawyer's letter mentions K55,000. We have public
liability on our business policy, number LI-BUS-299514.
Regards, Dr Mwaka Simukonda, Woodlands Pharmacy""",
     dict(policy_number="LI-BUS-299514", claimant_name="Mwaka Simukonda", claim_type="business",
          incident_date="2026-10-13", amount_zmw=55000.0, location="Woodlands, Lusaka")),
    ("""Good morning
My car was broken into outside the Levy mall on 10 November 2026 and the radio and a
laptop were taken. Repairs to the window and radio about K12,100. Laptop is separate.
I can't remember my policy number, sorry.
Frank Kabwe""",
     dict(policy_number=None, claimant_name="Frank Kabwe", claim_type="motor",
          incident_date="2026-11-10", amount_zmw=12100.0, location="Levy mall, Lusaka")),
    ("""Hello Linga,
I'm claiming for medical treatment during my trip to Lilongwe. I got malaria and was
admitted on 22 October 2026 for three days. Total bill K11,650. Travel policy
LI-TRV-449902.
Mapalo Chibwe""",
     dict(policy_number="LI-TRV-449902", claimant_name="Mapalo Chibwe", claim_type="travel",
          incident_date="2026-10-22", amount_zmw=11650.0, location="Lilongwe")),
]


def main() -> None:
    with open(HERE / "claims.jsonl", "w", encoding="utf-8") as f:
        for i, (email, gold) in enumerate(CLAIMS, start=1):
            f.write(json.dumps({"id": f"C{i:02d}", "email": email, "gold": gold}) + "\n")
    print(f"Wrote {len(CLAIMS)} claims")


if __name__ == "__main__":
    main()
