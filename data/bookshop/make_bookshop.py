"""Build the catalogue and purchase history of Mpapa Books, a fictional Lusaka
bookshop, for Project 3. Titles, authors, customers and purchases are all invented.
Released under CC BY 4.0, (c) 2026 S.S. Mfune.  Run: python data/bookshop/make_bookshop.py
"""
import csv
import random
from pathlib import Path

HERE = Path(__file__).parent
rng = random.Random(3)
GENRES = {
    "farming": ("maize soil harvest crops livestock poultry irrigation seed season "
                "smallholder farm fertiliser drought market vegetables"),
    "history": ("independence colonial copper mine railway kingdom chief war archive "
                "nation Lusaka Kabwe Barotseland century letters"),
    "fiction": ("family love secret village city journey betrayal friendship "
                "rain river mystery wedding return dream"),
    "children": ("animals school adventure friends counting colours stories bedtime "
                 "lion hare tortoise picture rhymes"),
    "business": ("money savings small business market customers budget loan profit "
                 "entrepreneur shop accounts investment trade"),
    "technology": ("computers programming data internet phone Python software code "
                   "networks digital apps artificial intelligence"),
    "health": ("nutrition exercise mothers babies malaria clinic water hygiene food "
               "healthy cooking mind sleep"),
    "faith": ("prayer church hope scripture devotion grace family community psalms "
              "sermons faith peace"),
}
FIRST = ["Mwila", "Chipo", "Bwalya", "Natasha", "Kunda", "Thandiwe", "Mutale", "Chanda",
         "Nalucha", "Mapalo", "Kondwani", "Luyando", "Chisomo", "Mubanga"]
LAST = ["Phiri", "Banda", "Tembo", "Mwale", "Lungu", "Zulu", "Sakala", "Mulenga",
        "Kapata", "Siame", "Hamoonga", "Nkhoma", "Chirwa", "Malama"]
PATTERNS = ["The {a} of {b}", "{a} and {b}", "A Guide to {a}", "{a} in {b}",
            "Learning {a}", "{a}: A Practical Handbook", "Stories of {a}", "Beyond {a}"]


TAKEN = set()
NOT_NOUNS = {"artificial", "digital", "healthy", "small", "colonial", "smallholder"}


def book(book_id, genre):
    words = GENRES[genre].split()
    nouns = [w for w in words if w not in NOT_NOUNS]  # titles read better with nouns
    title = None
    while title is None or title in TAKEN:  # every title different
        a, b = (w.title() for w in rng.sample(nouns, 2))
        title = rng.choice(PATTERNS).format(a=a, b=b)
    TAKEN.add(title)
    about = ", ".join(rng.sample(words, 6))
    desc = f"A {genre} book about {about}."
    author = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
    return {"book_id": book_id, "title": title, "author": author, "genre": genre,
            "description": desc, "price_zmw": rng.choice([120, 180, 250, 320, 450])}


def main():
    books = [book(f"B{n:03d}", g) for n, g in enumerate(
        [g for g in GENRES for _ in range(18)], start=1)]  # 144 books, 18 per genre
    appeal = {b["book_id"]: rng.paretovariate(2.0) for b in books}  # some sell more
    # Hidden tastes the catalogue does not record (a style, a reading level): each
    # book belongs to one of three groups within its genre, and readers stick to one.
    group = {b["book_id"]: rng.randrange(3) for b in books}
    rows = []
    for c in range(1, 301):  # 300 customers with one or two favourite genres
        likes = rng.sample(list(GENRES), rng.choice([1, 2]))
        taste = rng.randrange(3)
        weight = {}
        for b in books:
            boost = (8 if b["genre"] in likes else 1) * (6 if group[b["book_id"]] == taste
                                                         else 1)
            weight[b["book_id"]] = appeal[b["book_id"]] * boost
        bought = set()
        for step in range(rng.randint(5, 16)):
            pool = [k for k in weight if k not in bought]
            choice = rng.choices(pool, [weight[k] for k in pool])[0]
            bought.add(choice)
            rows.append({"customer_id": f"C{c:03d}", "book_id": choice, "order": step})
    with open(HERE / "books.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=books[0])
        w.writeheader()
        w.writerows(books)
    with open(HERE / "purchases.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(books)} books, {len(rows)} purchases by 300 customers")


if __name__ == "__main__":
    main()
