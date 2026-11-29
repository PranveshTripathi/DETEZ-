from sklearn.ensemble import IsolationForest


def run_isolation_forest(df, features, target=None):

    X = df[features]

    model = IsolationForest(
        contamination=0.05,
        random_state=42
    )

    prediction = model.fit_predict(X)

    anomalies = (prediction == -1).sum()

    return {
        "algorithm": "Isolation Forest",
        "total_rows": len(df),
        "anomalies_found": int(anomalies),
        "prediction_sample": prediction[:20].tolist()
    }