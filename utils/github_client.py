import os

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

GITHUB_API_URL = "https://api.github.com/search/code"


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=2))
def search_secrets(domain: str):
    """
    Searches GitHub for potential secrets exposed in code for the given domain.
    Query: "domain" AND "password" AND filename:.env (Example)
    """
    token = os.getenv("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github.v3+json"}
    if token:
        headers["Authorization"] = f"token {token}"

    # Construct a targeted query (tight scope to avoid huge noise)
    # We look for the domain string AND "password" keyword AND specific file types often leaked
    query = f'"{domain}" "password" filename:.env'

    params = {
        "q": query,
        "per_page": 5,  # Limit results for MVP
    }

    try:
        response = requests.get(GITHUB_API_URL, headers=headers, params=params, timeout=10)

        if response.status_code == 200:
            items = response.json().get("items", [])
            # Simplify output
            results = []
            for item in items:
                results.append({
                    "html_url": item.get("html_url"),
                    "name": item.get("name"),
                    "repository": item.get("repository", {}).get("full_name")
                })
            return results
        elif response.status_code == 403 or response.status_code == 429:
            print("GitHub Rate Limit Hit.")
            return []
        else:
            print(f"GitHub Error: {response.status_code}")
            return []

    except Exception as e:
        print(f"GitHub Search Failed: {e}")
        return []
