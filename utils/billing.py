import os

import stripe


def create_checkout_session(email: str, price_id: str = None):
    """
    Creates a Stripe Checkout Session for Subscription.
    Returns the URL to redirect the user to.
    """
    api_key = os.getenv("STRIPE_API_KEY")
    if not api_key:
        return None  # Graceful fail if no key

    stripe.api_key = api_key

    # Use provided price_id or fallback to env var
    if not price_id:
        price_id = os.getenv("STRIPE_PRICE_ID")

    if not price_id:
        return None

    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                {
                    'price': price_id,
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url='https://your-app-url.fly.dev/?success=true',
            cancel_url='https://your-app-url.fly.dev/?canceled=true',
            customer_email=email,
        )
        return checkout_session.url
    except Exception as e:
        print(f"Stripe Error: {e}")
        return None
