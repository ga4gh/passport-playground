"""Conformance for Passport Issuers (AAI spec, "Profile Requirements").

Passport Issuers are Brokers that package Visas into signed Passports.
The playground issuer is tested at AAI_ISSUER_URL. Token exchange is tested
at AAI_BROKER_URL.
"""

import pytest

from conftest import TIMEOUT, broker_discovery, require, setting, split_jws

PASSPORT_TOKEN_TYPE = "urn:ga4gh:params:oauth:token-type:passport"
ACCESS_TOKEN_TYPE = "urn:ietf:params:oauth:token-type:access_token"
TOKEN_EXCHANGE = "urn:ietf:params:oauth:grant-type:token-exchange"


@pytest.fixture
def passport(http):
    base = require("issuer_url").rstrip("/")
    path = setting("passport_path").format(dataset_id=setting("dataset_id"))
    r = http.get(base + path, timeout=TIMEOUT)
    assert r.status_code == 200, f"issuer returned HTTP {r.status_code}"
    return r.json()


def test_passport_issuer_1_is_broker(http):
    """Clause 1 (Passport Issuers): a Passport Issuer MUST be a Broker.

    A Broker must publish an OpenID Provider discovery document.
    """
    base = require("issuer_url").rstrip("/")
    r = http.get(f"{base}/.well-known/openid-configuration", timeout=TIMEOUT)
    assert r.status_code == 200, (
        f"issuer has no OpenID discovery document (HTTP {r.status_code}), so it is not a Broker"
    )


def test_passport_issuer_2_passport_is_signed_jws(passport):
    """Clause 2: Passports MUST be signed with a conformant algorithm.

    A passport is a signed JWT whose payload holds the visas.
    """
    if isinstance(passport, dict):
        pytest.fail("passport is a JSON object, not a signed JWT")
    header, _ = split_jws(passport)
    assert header.get("alg", "none").lower() != "none", "passport is unsigned (alg=none)"


def test_passport_issuer_3_token_exchange_issues_passport(http):
    """Clause 3: a Token Endpoint MAY issue a Passport by Token Exchange, with the clarifications.

    Sends a token exchange with requested_token_type set to the passport
    token type and checks that a signed passport comes back. Needs
    AAI_BROKER_URL, AAI_ACCESS_TOKEN (a Passport-Scoped Access Token) and
    AAI_CLIENT_ID / AAI_CLIENT_SECRET.
    """
    disc = broker_discovery(http)
    token_endpoint = disc.get("token_endpoint")
    assert token_endpoint, "broker discovery has no token_endpoint"
    r = http.post(
        token_endpoint,
        data={
            "grant_type": TOKEN_EXCHANGE,
            "subject_token": require("access_token"),
            "subject_token_type": ACCESS_TOKEN_TYPE,
            "requested_token_type": PASSPORT_TOKEN_TYPE,
        },
        auth=(require("client_id"), require("client_secret")),
        timeout=TIMEOUT,
    )
    assert r.status_code == 200, f"token exchange returned HTTP {r.status_code}: {r.text[:200]}"
    issued = r.json().get("access_token")
    assert issued, "token exchange response has no token"
    split_jws(issued)


def test_passport_issuer_3_3_requested_token_type_is_required(http):
    """Clause 3.3: requested_token_type MUST be present with the passport token type.

    A token exchange that omits it must not return a passport.
    Needs the same settings as test_passport_issuer_3_token_exchange_issues_passport.
    """
    disc = broker_discovery(http)
    r = http.post(
        disc["token_endpoint"],
        data={
            "grant_type": TOKEN_EXCHANGE,
            "subject_token": require("access_token"),
            "subject_token_type": ACCESS_TOKEN_TYPE,
        },
        auth=(require("client_id"), require("client_secret")),
        timeout=TIMEOUT,
    )
    issued = r.json().get("access_token") if r.status_code == 200 else None
    assert issued is None or r.json().get("issued_token_type") != PASSPORT_TOKEN_TYPE, (
        "token exchange issued a passport without requested_token_type"
    )
