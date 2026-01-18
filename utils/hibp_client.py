import os
import time

import requests
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

# HIBP API URL
HIBP_URL = "https://haveibeenpwned.com/api/v3/breachedaccount"


# Custom Exception for Rate Limiting to handle graceful degrade if needed
class RateLimitException(Exception):
    pass


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(requests.exceptions.RequestException)
)
def check_breaches(email: str):
    """
    Queries HaveIBeenPwned API for an email.
    Returns a list of breach names or empty list if clean/error.
    """
    api_key = os.getenv("HIBP_API_KEY")
    # If no API key, return stub data for MVP testing if desired, or empty.
    # User requested robust handling.
    if not api_key:
        # Stub mode if key missing (for local dev without paid key)
        print("Warning: No HIBP_API_KEY found. Returning stub Data.")
        time.sleep(1.5)  # Simulate API delay
        if "test" in email:
            return [{"Name": "Adobe"}, {"Name": "LinkedIn"}, {"Name": "Canva"}]
        return []

    headers = {
        "hibp-api-key": api_key,
        "user-agent": "Credential-Exposure-Monitor-MVP"
    }

    try:
        # sleep 1.6s to respect rate limit (1 request per 1.5s)
        # In a real queue system, this would be handled by the worker.
        # For MVP synchronous:
        time.sleep(1.6)

        url = f"{HIBP_URL}/{email}?truncateResponse=false"
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            return []  # No breaches found
        elif response.status_code == 429:
            raise requests.exceptions.RequestException("Rate Limit Exceeded")
        else:
            print(f"HIBP Error: {response.status_code} - {response.text}")
            return []  # Fail safe

    except Exception as e:
        print(f"HIBP Check Failed: {e}")
        raise e  # Let retry handle it
