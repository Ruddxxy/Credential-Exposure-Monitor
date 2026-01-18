import datetime
from unittest.mock import patch, MagicMock

import numpy as np
import pytest


class TestCalculateRisk:
    """Tests for the calculate_risk function in ml_score.py"""

    def test_empty_breaches_returns_zero(self):
        """Empty breach list should return 0.0 risk score."""
        from utils.ml_score import calculate_risk

        result = calculate_risk([])
        assert result == 0.0

    def test_none_breaches_returns_zero(self):
        """None or falsy breach list should return 0.0 risk score."""
        from utils.ml_score import calculate_risk

        result = calculate_risk(None)
        assert result == 0.0

    def test_single_breach_returns_valid_score(self):
        """A single breach should return a valid risk score between 0 and 1."""
        from utils.ml_score import calculate_risk

        breaches = [{"Name": "TestBreach", "BreachDate": "2020-01-01"}]
        result = calculate_risk(breaches)

        assert 0.0 <= result <= 1.0

    def test_critical_data_raises_risk_score(self):
        """Breaches with critical data (password/bank) should have higher risk."""
        from utils.ml_score import calculate_risk

        # Non-critical breach
        non_critical = [{"Name": "Test", "Description": "Some data leaked"}]
        non_critical_score = calculate_risk(non_critical)

        # Critical breach with password mention
        critical = [{"Name": "Test", "Description": "Password and bank details leaked"}]
        critical_score = calculate_risk(critical)

        # Critical breach should have at least 0.7 score
        assert critical_score >= 0.7

    def test_multiple_breaches_increase_risk(self):
        """Multiple breaches should generally result in higher risk."""
        from utils.ml_score import calculate_risk

        single_breach = [{"Name": "Breach1", "BreachDate": "2023-01-01"}]
        multiple_breaches = [
            {"Name": "Breach1", "BreachDate": "2023-01-01"},
            {"Name": "Breach2", "BreachDate": "2022-01-01"},
            {"Name": "Breach3", "BreachDate": "2021-01-01"},
            {"Name": "Breach4", "BreachDate": "2020-01-01"},
            {"Name": "Breach5", "BreachDate": "2019-01-01"},
        ]

        single_score = calculate_risk(single_breach)
        multiple_score = calculate_risk(multiple_breaches)

        assert multiple_score >= single_score

    def test_invalid_date_format_handled(self):
        """Invalid date format should not crash the function."""
        from utils.ml_score import calculate_risk

        breaches = [{"Name": "Test", "BreachDate": "invalid-date"}]
        result = calculate_risk(breaches)

        assert 0.0 <= result <= 1.0

    def test_missing_breach_date_handled(self):
        """Missing BreachDate should not crash the function."""
        from utils.ml_score import calculate_risk

        breaches = [{"Name": "Test"}]
        result = calculate_risk(breaches)

        assert 0.0 <= result <= 1.0

    def test_result_is_rounded(self):
        """Result should be rounded to 2 decimal places."""
        from utils.ml_score import calculate_risk

        breaches = [{"Name": "Test", "BreachDate": "2020-01-01"}]
        result = calculate_risk(breaches)

        # Check that result has at most 2 decimal places
        assert result == round(result, 2)


class TestGetOrTrainModel:
    """Tests for the get_or_train_model function in ml_score.py"""

    def test_model_is_isolation_forest(self):
        """Model should be an IsolationForest instance."""
        from utils.ml_score import model
        from sklearn.ensemble import IsolationForest

        assert isinstance(model, IsolationForest)

    def test_model_can_predict(self):
        """Model should be able to make predictions."""
        from utils.ml_score import model

        test_features = np.array([[1, 100, 0]])
        score = model.decision_function(test_features)

        assert len(score) == 1
        assert isinstance(score[0], (float, np.floating))
