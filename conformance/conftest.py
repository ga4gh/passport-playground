"""Shared configuration and helpers for AAI conformance tests.

Tests are grouped by the "Conformance for ..." sections of the AAI spec
(Clients/Applications, Brokers, Visa Issuers, Passport Issuers, Passport
Clearinghouses). Each test name carries the clause it checks, for example
test_clearinghouse_2_2_rejects_untrusted_passport checks clause 2.2 of
"Conformance for Passport Clearinghouses".

A test skips, rather than fails, when the component it needs is not
configured. A test fails when the component is configured and does not
meet the clause. See SPEC_MAPPING.md for clauses that are not automated.
"""

import base64
import json
import os
import time

import jwt
import pytest
import requests

TIMEOUT = 10

# Environment variables that configure the systems under test.
ENV = {
    "broker_url": "AAI_BROKER_URL",
    "issuer_url": "AAI_ISSUER_URL",
    "dataset_id": "AAI_DATASET_ID",
    "passport_path": "AAI_PASSPORT_PATH",
    "clearinghouse_url": "AAI_CLEARINGHOUSE_URL",
    "passport_header": "AAI_PASSPORT_HEADER",
    "access_token": "AAI_ACCESS_TOKEN",
    "client_id": "AAI_CLIENT_ID",
    "client_secret": "AAI_CLIENT_SECRET",
    "trusted_key_pem": "AAI_TRUSTED_KEY_PEM",
}

DEFAULTS = {
    "dataset_id": "DUOS-000001",
    "passport_path": "/api/passport/dataset/{dataset_id}",
    "passport_header": "Authorization",
}


def setting(key):
    return os.environ.get(ENV[key]) or DEFAULTS.get(key)


def require(key):
    value = setting(key)
    if not value:
        pytest.skip(f"{ENV[key]} is not set")
    return value


@pytest.fixture
def http():
    session = requests.Session()
    session.headers["User-Agent"] = "aai-conformance/0.1"
    yield session
    session.close()


def broker_discovery(http):
    """Fetch the broker's OIDC discovery document (clause Brokers 1.2)."""
    base = require("broker_url").rstrip("/")
    r = http.get(f"{base}/.well-known/openid-configuration", timeout=TIMEOUT)
    assert r.status_code == 200, f"discovery returned HTTP {r.status_code}"
    return r.json()


def b64url_decode(segment):
    return base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))


def split_jws(token):
    """Split a compact JWS into (header, payload). Raises AssertionError if it is not one."""
    assert isinstance(token, str), f"expected a compact JWS string, got {type(token).__name__}"
    parts = token.split(".")
    assert len(parts) == 3, "not a compact JWS: expected three dot-separated parts"
    header = json.loads(b64url_decode(parts[0]))
    payload = json.loads(b64url_decode(parts[1]))
    return header, payload


def passport_header_value(token):
    header = setting("passport_header")
    value = f"Bearer {token}" if header.lower() == "authorization" else token
    return {header: value}


def _now():
    return int(time.time())


def forged_passport(expires_in=3600):
    """A Passport-shaped JWT signed with a key no trusted broker holds."""
    now = _now()
    claims = {
        "iss": "https://untrusted.example",
        "sub": "conformance-test",
        "iat": now,
        "exp": now + expires_in,
        "ga4gh_passport_v1": [],
    }
    return jwt.encode(claims, "conformance-untrusted-key-0123456789", algorithm="HS256")


def unsigned_passport():
    """A Passport-shaped JWT with alg=none (no signature at all)."""
    now = _now()
    claims = {"iss": "https://untrusted.example", "sub": "conformance-test", "iat": now,
              "exp": now + 3600, "ga4gh_passport_v1": []}
    return jwt.encode(claims, key=None, algorithm="none")


def trusted_passport(expires_in=3600):
    """A Passport signed with the key the clearinghouse is configured to trust.

    Needs AAI_TRUSTED_KEY_PEM: the path to an RSA private key whose public half
    the clearinghouse trusts. Without it these tests skip.
    """
    path = require("trusted_key_pem")
    with open(path, "rb") as f:
        key = f.read()
    now = _now()
    claims = {
        "iss": "https://conformance.example",
        "sub": "conformance-test",
        "iat": now,
        "exp": now + expires_in,
        "ga4gh_passport_v1": [],
    }
    return jwt.encode(claims, key, algorithm="RS256")
