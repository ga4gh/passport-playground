"""Conformance for Visa Issuers (AAI spec, "Profile Requirements").

Target: AAI_ISSUER_URL. The playground issuer serves visas inside a
passport at AAI_PASSPORT_PATH.
"""

import pytest

from conftest import TIMEOUT, require, setting, split_jws


@pytest.fixture
def visas(http):
    """Every visa in the passport the issuer returns for the configured dataset."""
    base = require("issuer_url").rstrip("/")
    path = setting("passport_path").format(dataset_id=setting("dataset_id"))
    r = http.get(base + path, timeout=TIMEOUT)
    assert r.status_code == 200, f"issuer returned HTTP {r.status_code} for {path}"
    body = r.json()
    items = body.get("ga4gh_passport_v1") if isinstance(body, dict) else None
    assert items, "issuer response has no ga4gh_passport_v1 visa list"
    return items


def test_visa_issuer_1_1_1_visa_is_compact_jws(visas):
    """Clause 1.1.1 (Visa Document Token): a visa MUST conform to JWS format.

    Visa Document Tokens are signed JWTs. A JSON object is not one.
    """
    for i, visa in enumerate(visas):
        if isinstance(visa, dict):
            pytest.fail(f"visa {i} is a JSON object, not a signed JWS token")
        split_jws(visa)


def test_visa_issuer_1_1_2_visa_is_signed(visas):
    """Clause 1.1.2: the visa MUST be signed by a Visa Issuer (non-'none' alg)."""
    for i, visa in enumerate(visas):
        if isinstance(visa, dict):
            pytest.fail(f"visa {i} is a JSON object, not a signed JWS token")
        header, _ = split_jws(visa)
        assert header.get("alg", "none").lower() != "none", f"visa {i} is unsigned (alg=none)"


def test_visa_issuer_1_1_3_jku_header_present(visas):
    """Clause 1.1.3: the JWS header MUST contain jku pointing at the signing key."""
    for i, visa in enumerate(visas):
        if isinstance(visa, dict):
            pytest.fail(f"visa {i} is a JSON object, not a signed JWS token")
        header, _ = split_jws(visa)
        assert header.get("jku"), f"visa {i} header has no jku"


def test_visa_issuer_1_1_6_scope_has_no_openid(visas):
    """Clause 1.1.6: a visa's scope claim MUST NOT contain 'openid'."""
    for i, visa in enumerate(visas):
        if isinstance(visa, dict):
            pytest.fail(f"visa {i} is a JSON object, not a signed JWS token")
        _, payload = split_jws(visa)
        scope = payload.get("scope", "")
        assert "openid" not in scope.split(), f"visa {i} scope contains 'openid'"


def test_visa_issuer_1_1_7_visa_payload_claims(visas):
    """Clause 1.1.7: payload claims follow the Visa Format (ga4gh_visa_v1 object).

    Required visa object claims: type, asserted, value, source.
    """
    required = {"type", "asserted", "value", "source"}
    for i, visa in enumerate(visas):
        if isinstance(visa, str):
            _, payload = split_jws(visa)
            obj = payload.get("ga4gh_visa_v1", {})
        else:
            obj = visa.get("ga4gh_visa_v1", {})
        missing = required - set(obj)
        assert not missing, f"visa {i} is missing claims: {sorted(missing)}"


def test_passport_format_2_visa_has_standard_claims(visas):
    """Passport Format 2: a Visa payload MUST contain iss, sub, iat and exp.

    Checked on the claims of each visa. For a JSON-object visa the claims are
    read from the object itself, so this passes without proving the visa is signed.
    """
    for i, visa in enumerate(visas):
        claims = split_jws(visa)[1] if isinstance(visa, str) else visa
        missing = {"iss", "sub", "iat", "exp"} - set(claims)
        assert not missing, f"visa {i} is missing standard claims: {sorted(missing)}"
