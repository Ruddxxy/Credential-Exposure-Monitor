import pytest


class TestGetRiskLevel:
    """Tests for the get_risk_level function in risk_levels.py"""

    def test_returns_low_for_zero(self):
        """Should return LOW for 0.0 risk score."""
        from utils.risk_levels import get_risk_level

        assert get_risk_level(0.0) == "LOW"

    def test_returns_low_for_under_threshold(self):
        """Should return LOW for scores under 0.3."""
        from utils.risk_levels import get_risk_level

        assert get_risk_level(0.1) == "LOW"
        assert get_risk_level(0.29) == "LOW"

    def test_returns_medium_for_middle_range(self):
        """Should return MEDIUM for scores between 0.3 and 0.7."""
        from utils.risk_levels import get_risk_level

        assert get_risk_level(0.31) == "MEDIUM"
        assert get_risk_level(0.5) == "MEDIUM"
        assert get_risk_level(0.69) == "MEDIUM"

    def test_returns_critical_for_high_scores(self):
        """Should return CRITICAL for scores above 0.7."""
        from utils.risk_levels import get_risk_level

        assert get_risk_level(0.71) == "CRITICAL"
        assert get_risk_level(0.9) == "CRITICAL"
        assert get_risk_level(1.0) == "CRITICAL"

    def test_boundary_at_low_threshold(self):
        """Should return LOW at exactly 0.3 (not above)."""
        from utils.risk_levels import get_risk_level

        assert get_risk_level(0.3) == "LOW"

    def test_boundary_at_high_threshold(self):
        """Should return MEDIUM at exactly 0.7 (not above)."""
        from utils.risk_levels import get_risk_level

        assert get_risk_level(0.7) == "MEDIUM"


class TestGetRiskColor:
    """Tests for the get_risk_color function in risk_levels.py"""

    def test_returns_green_for_low(self):
        """Should return green for low risk scores."""
        from utils.risk_levels import get_risk_color

        assert get_risk_color(0.0) == "green"
        assert get_risk_color(0.2) == "green"

    def test_returns_orange_for_medium(self):
        """Should return orange for medium risk scores."""
        from utils.risk_levels import get_risk_color

        assert get_risk_color(0.5) == "orange"

    def test_returns_darkred_for_high(self):
        """Should return darkred for high risk scores."""
        from utils.risk_levels import get_risk_color

        assert get_risk_color(0.9) == "darkred"


class TestIsCritical:
    """Tests for the is_critical function in risk_levels.py"""

    def test_returns_false_for_low_scores(self):
        """Should return False for scores at or below 0.7."""
        from utils.risk_levels import is_critical

        assert is_critical(0.0) is False
        assert is_critical(0.5) is False
        assert is_critical(0.7) is False

    def test_returns_true_for_high_scores(self):
        """Should return True for scores above 0.7."""
        from utils.risk_levels import is_critical

        assert is_critical(0.71) is True
        assert is_critical(0.9) is True
        assert is_critical(1.0) is True
