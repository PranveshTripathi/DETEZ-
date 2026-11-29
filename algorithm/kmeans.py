from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


def run_kmeans(df, features, target=None):

    X = df[features]

    model = KMeans(
        n_clusters=3,
        random_state=42,
        n_init="auto"
    )

    clusters = model.fit_predict(X)

    score = silhouette_score(X, clusters)

    return {
        "algorithm": "K-Means",
        "clusters": len(set(clusters)),
        "silhouette_score": round(float(score), 4),
        "cluster_sample": clusters[:20].tolist()
    }