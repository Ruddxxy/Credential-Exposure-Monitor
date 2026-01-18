from unittest.mock import patch, MagicMock

import pytest


class TestCreateCheckoutSession:
    """Tests for the create_checkout_session function in billing.py"""

    @patch.dict("os.environ", {"STRIPE_API_KEY": ""}, clear=True)
    def test_returns_none_without_api_key(self):
        """Should return None when no Stripe API key is set."""
        from utils.billing import create_checkout_session

        result = create_checkout_session("user@example.com")

        assert result is None

    @patch.dict("os.environ", {"STRIPE_API_KEY": "sk_test_xxx", "STRIPE_PRICE_ID": ""}, clear=True)
    def test_returns_none_without_price_id(self):
        """Should return None when no price ID is set."""
        from utils.billing import create_checkout_session

        result = create_checkout_session("user@example.com")

        assert result is None

    @patch("utils.billing.stripe.checkout.Session.create")
    @patch.dict("os.environ", {"STRIPE_API_KEY": "sk_test_xxx", "STRIPE_PRICE_ID": "price_xxx"})
    def test_returns_checkout_url_on_success(self, mock_create):
        """Should return checkout URL on successful session creation."""
        from utils.billing import create_checkout_session

        mock_session = MagicMock()
        mock_session.url = "https://checkout.stripe.com/session/xxx"
        mock_create.return_value = mock_session

        result = create_checkout_session("user@example.com")

        assert result == "https://checkout.stripe.com/session/xxx"

    @patch("utils.billing.stripe.checkout.Session.create")
    @patch.dict("os.environ", {"STRIPE_API_KEY": "sk_test_xxx", "STRIPE_PRICE_ID": "price_xxx"})
    def test_uses_provided_price_id(self, mock_create):
        """Should use provided price_id over environment variable."""
        from utils.billing import create_checkout_session

        mock_session = MagicMock()
        mock_session.url = "https://checkout.stripe.com/session/xxx"
        mock_create.return_value = mock_session

        create_checkout_session("user@example.com", price_id="price_custom")

        call_args = mock_create.call_args
        line_items = call_args.kwargs.get("line_items", [])

        assert line_items[0]["price"] == "price_custom"

    @patch("utils.billing.stripe.checkout.Session.create")
    @patch.dict("os.environ", {"STRIPE_API_KEY": "sk_test_xxx", "STRIPE_PRICE_ID": "price_xxx"})
    def test_sets_subscription_mode(self, mock_create):
        """Should set mode to subscription."""
        from utils.billing import create_checkout_session

        mock_session = MagicMock()
        mock_session.url = "https://checkout.stripe.com/session/xxx"
        mock_create.return_value = mock_session

        create_checkout_session("user@example.com")

        call_args = mock_create.call_args
        assert call_args.kwargs.get("mode") == "subscription"

    @patch("utils.billing.stripe.checkout.Session.create")
    @patch.dict("os.environ", {"STRIPE_API_KEY": "sk_test_xxx", "STRIPE_PRICE_ID": "price_xxx"})
    def test_includes_customer_email(self, mock_create):
        """Should include customer email in session."""
        from utils.billing import create_checkout_session

        mock_session = MagicMock()
        mock_session.url = "https://checkout.stripe.com/session/xxx"
        mock_create.return_value = mock_session

        create_checkout_session("customer@example.com")

        call_args = mock_create.call_args
        assert call_args.kwargs.get("customer_email") == "customer@example.com"

    @patch("utils.billing.stripe.checkout.Session.create")
    @patch.dict("os.environ", {"STRIPE_API_KEY": "sk_test_xxx", "STRIPE_PRICE_ID": "price_xxx"})
    def test_returns_none_on_stripe_error(self, mock_create):
        """Should return None on Stripe API error."""
        from utils.billing import create_checkout_session

        mock_create.side_effect = Exception("Stripe API error")

        result = create_checkout_session("user@example.com")

        assert result is None

    @patch("utils.billing.stripe.checkout.Session.create")
    @patch.dict("os.environ", {"STRIPE_API_KEY": "sk_test_xxx", "STRIPE_PRICE_ID": "price_xxx"})
    def test_sets_payment_method_types(self, mock_create):
        """Should set payment method types to card."""
        from utils.billing import create_checkout_session

        mock_session = MagicMock()
        mock_session.url = "https://checkout.stripe.com/session/xxx"
        mock_create.return_value = mock_session

        create_checkout_session("user@example.com")

        call_args = mock_create.call_args
        assert call_args.kwargs.get("payment_method_types") == ["card"]
