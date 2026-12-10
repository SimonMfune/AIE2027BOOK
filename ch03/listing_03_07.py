# Listing 3.7  k-means on the wine data  (ch03/listing_03_07.py)
from sklearn.cluster import KMeans
from sklearn.datasets import load_wine
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

X = StandardScaler().fit_transform(load_wine().data)  # scale before clustering

for k in range(2, 7):
    labels = KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(X)
    print(f"k = {k}  silhouette = {silhouette_score(X, labels):.3f}")
