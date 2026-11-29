from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from xgboost import XGBClassifier


def run_xgboost(df, features, target):

    X = df[features]
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    model = XGBClassifier(
        random_state=42,
        eval_metric="logloss"
    )

    model.fit(X_train, y_train)

    prediction = model.predict(X_test)

    return {
        "algorithm": "XGBoost",
        "accuracy": round(float(accuracy_score(y_test, prediction)), 4),
        "prediction_sample": prediction[:20].tolist()
    }