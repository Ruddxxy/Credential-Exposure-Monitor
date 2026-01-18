from io import BytesIO

import pytest


class TestCreatePdf:
    """Tests for the create_pdf function in report_generator.py"""

    def test_returns_bytesio_buffer(self):
        """Should return a BytesIO buffer."""
        from utils.report_generator import create_pdf

        result = create_pdf("test@example.com", [], [], 0.5)

        assert isinstance(result, BytesIO)

    def test_buffer_contains_pdf_data(self):
        """Buffer should contain valid PDF data."""
        from utils.report_generator import create_pdf

        result = create_pdf("test@example.com", [], [], 0.5)
        data = result.read()

        # PDF files start with %PDF
        assert data.startswith(b"%PDF")

    def test_handles_empty_breaches(self):
        """Should handle empty breaches list."""
        from utils.report_generator import create_pdf

        result = create_pdf("test.com", [], [], 0.0)

        assert isinstance(result, BytesIO)
        assert result.read().startswith(b"%PDF")

    def test_handles_empty_github_leaks(self):
        """Should handle empty github_leaks list."""
        from utils.report_generator import create_pdf

        result = create_pdf("test.com", [{"Name": "Test", "BreachDate": "2020-01-01"}], [], 0.5)

        assert isinstance(result, BytesIO)

    def test_handles_breaches_with_data(self):
        """Should include breach data in PDF."""
        from utils.report_generator import create_pdf

        breaches = [
            {"Name": "Adobe", "BreachDate": "2013-10-04"},
            {"Name": "LinkedIn", "BreachDate": "2012-05-05"},
        ]
        result = create_pdf("test@example.com", breaches, [], 0.7)

        assert isinstance(result, BytesIO)
        data = result.read()
        assert len(data) > 0

    def test_handles_github_leaks_with_data(self):
        """Should include GitHub leak data in PDF."""
        from utils.report_generator import create_pdf

        github_leaks = [
            {"repository": "user/repo1"},
            {"repository": "user/repo2"},
        ]
        result = create_pdf("test.com", [], github_leaks, 0.3)

        assert isinstance(result, BytesIO)

    def test_low_risk_score_text(self):
        """Should generate PDF with low risk score."""
        from utils.report_generator import create_pdf

        result = create_pdf("test.com", [], [], 0.1)
        assert isinstance(result, BytesIO)

    def test_medium_risk_score_text(self):
        """Should generate PDF with medium risk score."""
        from utils.report_generator import create_pdf

        result = create_pdf("test.com", [], [], 0.5)
        assert isinstance(result, BytesIO)

    def test_high_risk_score_text(self):
        """Should generate PDF with high/critical risk score."""
        from utils.report_generator import create_pdf

        result = create_pdf("test.com", [], [], 0.9)
        assert isinstance(result, BytesIO)

    def test_buffer_is_seeked_to_start(self):
        """Buffer should be positioned at the start for reading."""
        from utils.report_generator import create_pdf

        result = create_pdf("test.com", [], [], 0.5)

        # If buffer is at start, tell() should return 0
        assert result.tell() == 0

    def test_handles_many_breaches(self):
        """Should handle more than 10 breaches (limit)."""
        from utils.report_generator import create_pdf

        breaches = [
            {"Name": f"Breach{i}", "BreachDate": "2020-01-01"}
            for i in range(15)
        ]
        result = create_pdf("test@example.com", breaches, [], 0.8)

        assert isinstance(result, BytesIO)
