from flask import Blueprint, request, jsonify
import pandas as pd
import os

from algorithm.linear_regression import run_linear_regression
from algorithm.logistic_regression import run_logistic_regression
from algorithm.random_forest import run_random_forest
from algorithm.decision_tree import run_decision_tree
from algorithm.kmeans import run_kmeans
from algorithm.isolation_forest import run_isolation_forest
from algorithm.xgboost_model import run_xgboost


model_bp = Blueprint("model", __name__)


# ============================================================
# PROJECT PATH
# ============================================================

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
DATA_FILE = os.path.join(UPLOAD_FOLDER, "CustomerChurn.csv")


print("========== PATH DEBUG ==========")
print("model_runner.py:", __file__)
print("BASE_DIR:", BASE_DIR)
print("UPLOAD_FOLDER:", UPLOAD_FOLDER)
print("DATA_FILE:", DATA_FILE)
print("UPLOAD_FOLDER exists:", os.path.exists(UPLOAD_FOLDER))
print("DATA_FILE exists:", os.path.exists(DATA_FILE))
print("================================")


MODEL_MAP = {
    "Linear Regression": run_linear_regression,
    "Logistic Regression": run_logistic_regression,
    "Random Forest": run_random_forest,
    "Decision Tree": run_decision_tree,
    "K-Means": run_kmeans,
    "Isolation Forest": run_isolation_forest,
    "XGBoost": run_xgboost,
}


@model_bp.route("/run_model", methods=["POST"])
def run_model():

    try:

        data = request.get_json()

        print("run_model data:", data)

        features = data.get("features")
        target = data.get("target")
        algorithm = data.get("algorithm")

        print("features:", features)
        print("target:", target)
        print("algorithm:", algorithm)

        if not features:
            return jsonify({
                "error": "No features selected"
            }), 400

        if not algorithm:
            return jsonify({
                "error": "No algorithm selected"
            }), 400

        if not os.path.exists(DATA_FILE):

            print("❌ DATASET NOT FOUND")
            print("Expected:", DATA_FILE)

            return jsonify({
                "error": "Dataset not found",
                "expected_path": DATA_FILE
            }), 404

        print("✅ Dataset found:", DATA_FILE)

        df = pd.read_csv(DATA_FILE)

        if algorithm not in MODEL_MAP:
            return jsonify({
                "error": "Unsupported Algorithm"
            }), 400

        runner = MODEL_MAP[algorithm]

        result = runner(
            df=df,
            features=features,
            target=target
        )

        return jsonify(result), 200

    except Exception as e:

        print("❌ MODEL ERROR:", str(e))

        return jsonify({
            "error": str(e)
        }), 500