from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score


def run_logistic_regression(df, features, target):

    X = df[features]
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    model = LogisticRegression(max_iter=1000)

    model.fit(X_train, y_train)

    prediction = model.predict(X_test)

    return {
        "algorithm": "Logistic Regression",
        "accuracy": round(float(accuracy_score(y_test, prediction)), 4),
        "precision": round(float(precision_score(y_test, prediction, average="weighted")), 4),
        "recall": round(float(recall_score(y_test, prediction, average="weighted")), 4),
        "f1_score": round(float(f1_score(y_test, prediction, average="weighted")), 4),
        "prediction_sample": prediction[:20].tolist()
    }