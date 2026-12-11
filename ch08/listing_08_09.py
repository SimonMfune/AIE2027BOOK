# Listing 8.9  Precision and recall at k  (ch08/listing_08_09.py)
from listing_08_07 import ContentRecommender, books, cold_start, purchases, split
from listing_08_08 import FactorRecommender


def precision_recall_at_k(recommend, test, k=5):
    """precision: share of the k suggestions that were bought later;
    recall: share of the later purchases that were among the k suggestions."""
    precision = recall = 0.0
    customers = test.groupby("customer_id")["book_id"].apply(set)
    for customer, bought_later in customers.items():
        suggested = recommend(customer)[:k]
        hits = len(set(suggested) & bought_later)
        precision += hits / k
        recall += hits / len(bought_later)
    return precision / len(customers), recall / len(customers)


if __name__ == "__main__":
    train, test = split(purchases)
    owned = train.groupby("customer_id")["book_id"].apply(list)
    content = ContentRecommender(books)
    factors = FactorRecommender(train, books.index)
    best_sellers = cold_start(train, books, k=20)
    methods = {
        "best sellers (baseline)":
            lambda c: [b for b in best_sellers if b not in owned[c]],
        "content-based": lambda c: content.recommend(owned[c]),
        "matrix factorisation": factors.recommend,
    }
    print(f"{test.customer_id.nunique()} customers, 2 held-out purchases each")
    print(f"{'method':<26}{'precision@5':>12}{'recall@5':>10}")
    for name, recommend in methods.items():
        p, r = precision_recall_at_k(recommend, test)
        print(f"{name:<26}{p:>12.3f}{r:>10.3f}")
