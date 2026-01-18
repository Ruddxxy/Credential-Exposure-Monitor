import datetime
import os

import joblib
import numpy as np
from sklearn.ensemble import IsolationForest

# --- MVP Training Data (Synthetic) ---
# Features: [num_breaches, days_since_first, has_critical(0/1)]
# "Normal" behavior: 0-1 breaches, recent, non-critical
# "Anomaly" behavior: 5+ breaches, old, critical
X_train = np.array([
    [0, 0, 0], [0, 0, 0], [1, 30, 0], [1, 10, 0], [0, 5, 0],  # Normal
    [5, 1000, 1], [10, 2000, 1], [3, 500, 1], [20, 3000, 1],  # Anomalies
])

MODEL_PATH = "ml_model.pkl"


def get_or_train_model():
    if os.path.exists(MODEL_PATH):
        try:
            return joblib.load(MODEL_PATH)
        except Exception:
            pass

    # Train new model
    clf = IsolationForest(contamination=0.1, random_state=42)
    clf.fit(X_train)
    joblib.dump(clf, MODEL_PATH)
    return clf


model = get_or_train_model()


def calculate_risk(breaches: list) -> float:
    """
    Returns a Risk Score between 0.0 (Safe) and 1.0 (Critical).
    """
    if not breaches:
        return 0.0

    # 1. Feature Extraction
    num_breaches = len(breaches)

    # Find oldest breach date
    oldest_days = 0
    has_critical = 0

    today = datetime.date.today()
    for b in breaches:
        # Check criticality
        desc = b.get("Description", "").lower()
        if "password" in desc or "bank" in desc or "social security" in desc:
            has_critical = 1

        # Parse date (Format: YYYY-MM-DD)
        b_date_str = b.get("BreachDate", "")
        if b_date_str:
            try:
                b_date = datetime.datetime.strptime(b_date_str, "%Y-%m-%d").date()
                days = (today - b_date).days
                if days > oldest_days:
                    oldest_days = days
            except ValueError:
                pass

    features = np.array([[num_breaches, oldest_days, has_critical]])

    # 2. ML Score (Anomaly Detection)
    # IsolationForest returns -1 (anomaly) to 1 (normal).
    # We invert this logic for "Risk".
    # decision_function returns negative for anomalies.
    score = model.decision_function(features)[0]

    # Normalize score roughly to 0-1
    # Lower score = more anomalous = higher risk
    # Range of decision_function is roughly -0.5 to 0.5 depending on data
    # Let's map: < 0 is High Risk. > 0 is Low Risk.

    # Sigmoid-ish scaling for UI
    risk_score = 1 - (score + 0.5)  # heuristic normalization
    risk_score = max(0.0, min(1.0, risk_score))

    # 3. Critical Override
    # If explicit critical data found, ensure min score of 0.7
    if has_critical and risk_score < 0.7:
        risk_score = 0.7

    return round(risk_score, 2)
