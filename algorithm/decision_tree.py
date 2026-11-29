from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score


def run_decision_tree(df, features, target):

    X = df[features]
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    model = DecisionTreeClassifier(random_state=42)

    model.fit(X_train, y_train)

    prediction = model.predict(X_test)

    return {
        "algorithm": "Decision Tree",
        "accuracy": round(float(accuracy_score(y_test, prediction)), 4),
        "prediction_sample": prediction[:20].tolist()
    }