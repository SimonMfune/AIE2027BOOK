# Project 3: Recommendation system

Recommends books from the catalogue of Mpapa Books, a fictional Lusaka bookshop.
Built in Section 8.4 of the book.

- Data: `data/bookshop/` (`make_bookshop.py` rebuilds `books.csv` and
  `purchases.csv`; everything is invented)
- Content-based recommendations and cold start: `ch08/listing_08_07.py`
- Matrix factorisation: `ch08/listing_08_08.py`
- Precision and recall at k: `ch08/listing_08_09.py`
- An API: `uvicorn api:app --app-dir projects/recommender`, then
  `GET /recommend/C001` or `GET /recommend/new?genre=farming`
