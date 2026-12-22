"""Conformance for Clients/Applications (AAI spec, "Profile Requirements").

Automated here: the protection of token responses (clause 2.2). Clauses
about the authorization flow (1.1, 1.2) and attack protection (3) are
manual or not testable; see SPEC_MAPPING.md.
"""

from conftest import TIMEOUT, broker_discovery, require


def test_client_2_2_token_responses_are_not_cacheable(http):
    """Clause 2.2: responses containing tokens MUST send Cache-Control: no-cache, no-store and Pragma: no-cache.

    Checked on a client_credentials token response from the broker.
    Needs AAI_BROKER_URL, AAI_CLIENT_ID and AAI_CLIENT_SECRET.
    """
    token_endpoint = broker_discovery(http)["token_endpoint"]
    r = http.post(
        token_endpoint,
        data={"grant_type": "client_credentials"},
        auth=(require("client_id"), require("client_secret")),
        timeout=TIMEOUT,
    )
    assert r.status_code == 200, f"token request returned HTTP {r.status_code}"
    cache = r.headers.get("Cache-Control", "")
    assert "no-store" in cache and "no-cache" in cache, f"Cache-Control is {cache!r}"
    assert "no-cache" in r.headers.get("Pragma", ""), "Pragma: no-cache is missing"
