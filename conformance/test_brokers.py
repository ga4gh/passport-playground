"""Conformance for Brokers (AAI spec, "Profile Requirements").

Target: AAI_BROKER_URL, an OpenID Provider such as the playground Hydra broker
or the starter kit passport broker.
"""

from conftest import TIMEOUT, broker_discovery, require, split_jws

GA4GH_CLAIMS = ("ga4gh_passport_v1", "ga4gh_visa_v1")


def test_broker_1_2_discovery_metadata(http):
    """Clause 1.2: a Broker MUST support OIDC Discovery with the required metadata.

    The metadata must include jwks_uri, reachable by a Passport Clearinghouse.
    """
    disc = broker_discovery(http)
    for key in ("issuer", "authorization_endpoint", "token_endpoint", "userinfo_endpoint", "jwks_uri"):
        assert disc.get(key), f"discovery metadata is missing {key}"
    r = http.get(disc["jwks_uri"], timeout=TIMEOUT)
    assert r.status_code == 200 and r.json().get("keys"), "jwks_uri does not serve a key set"


def test_broker_2_endpoints_present(http):
    """Clause 2: a Broker MUST support a Token Endpoint and a UserInfo Endpoint."""
    disc = broker_discovery(http)
    assert disc.get("token_endpoint"), "no token_endpoint in discovery metadata"
    assert disc.get("userinfo_endpoint"), "no userinfo_endpoint in discovery metadata"


def test_broker_2_2_userinfo_returns_visas(http):
    """Clause 2.2: with a valid Passport-Scoped Access Token, UserInfo MUST provide visas.

    Needs AAI_ACCESS_TOKEN.
    """
    disc = broker_discovery(http)
    token = require("access_token")
    r = http.get(
        disc["userinfo_endpoint"],
        headers={"Authorization": f"Bearer {token}"},
        timeout=TIMEOUT,
    )
    assert r.status_code == 200, f"userinfo returned HTTP {r.status_code}"
    assert "ga4gh_passport_v1" in r.json(), "userinfo response has no visas (ga4gh_passport_v1)"


def test_broker_1_4_access_token_is_jws():
    """Clause 1.4: access tokens MUST be JWS (GA4GH access tokens use the PSAT format).

    Needs AAI_ACCESS_TOKEN, a Passport-Scoped Access Token from this broker.
    """
    header, _ = split_jws(require("access_token"))
    assert header.get("alg", "none").lower() != "none", "access token is unsigned (alg=none)"


def test_broker_1_4_2_access_token_has_no_ga4gh_claims():
    """Clause 1.4.2: access tokens MUST NOT contain GA4GH claims directly.

    Visas belong in a passport or in UserInfo, not in the access token itself.
    """
    _, payload = split_jws(require("access_token"))
    found = [c for c in GA4GH_CLAIMS if c in payload]
    assert not found, f"access token carries GA4GH claims directly: {found}"
