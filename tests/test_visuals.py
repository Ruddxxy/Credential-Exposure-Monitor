import pytest
import plotly.graph_objects as go


class TestPlotBreachTimeline:
    """Tests for the plot_breach_timeline function in visuals.py"""

    def test_returns_none_for_empty_breaches(self):
        """Should return None when breaches list is empty."""
        from utils.visuals import plot_breach_timeline

        result = plot_breach_timeline([])
        assert result is None

    def test_returns_none_for_none_breaches(self):
        """Should return None when breaches is None."""
        from utils.visuals import plot_breach_timeline

        result = plot_breach_timeline(None)
        assert result is None

    def test_returns_plotly_figure(self):
        """Should return a Plotly Figure object."""
        from utils.visuals import plot_breach_timeline

        breaches = [
            {"Name": "TestBreach", "BreachDate": "2020-01-01", "Domain": "test.com"}
        ]
        result = plot_breach_timeline(breaches)

        assert result is not None
        assert isinstance(result, go.Figure)

    def test_handles_missing_breach_date(self):
        """Should handle breaches with missing BreachDate using default."""
        from utils.visuals import plot_breach_timeline

        breaches = [{"Name": "TestBreach"}]
        result = plot_breach_timeline(breaches)

        assert result is not None

    def test_handles_multiple_breaches(self):
        """Should handle multiple breaches correctly."""
        from utils.visuals import plot_breach_timeline

        breaches = [
            {"Name": "Breach1", "BreachDate": "2020-01-01"},
            {"Name": "Breach2", "BreachDate": "2021-06-15"},
            {"Name": "Breach3", "BreachDate": "2022-12-31"},
        ]
        result = plot_breach_timeline(breaches)

        assert result is not None
        assert isinstance(result, go.Figure)


class TestPlotRiskGauge:
    """Tests for the plot_risk_gauge function in visuals.py"""

    def test_returns_plotly_figure(self):
        """Should return a Plotly Figure object."""
        from utils.visuals import plot_risk_gauge

        result = plot_risk_gauge(0.5)

        assert result is not None
        assert isinstance(result, go.Figure)

    def test_handles_zero_risk(self):
        """Should handle zero risk score."""
        from utils.visuals import plot_risk_gauge

        result = plot_risk_gauge(0.0)
        assert result is not None

    def test_handles_max_risk(self):
        """Should handle maximum risk score of 1.0."""
        from utils.visuals import plot_risk_gauge

        result = plot_risk_gauge(1.0)
        assert result is not None

    def test_handles_high_risk(self):
        """Should handle high risk (>0.7) correctly."""
        from utils.visuals import plot_risk_gauge

        result = plot_risk_gauge(0.85)
        assert result is not None

    def test_handles_medium_risk(self):
        """Should handle medium risk (0.3-0.7) correctly."""
        from utils.visuals import plot_risk_gauge

        result = plot_risk_gauge(0.5)
        assert result is not None

    def test_handles_low_risk(self):
        """Should handle low risk (<0.3) correctly."""
        from utils.visuals import plot_risk_gauge

        result = plot_risk_gauge(0.2)
        assert result is not None
