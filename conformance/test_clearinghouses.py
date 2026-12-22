"""Conformance for Passport Clearinghouses (AAI spec, "Profile Requirements").

Target: a data endpoint that accepts a Passport, for example a DRS access
URL. Set AAI_CLEARINGHOUSE_URL to a request that requires a passport.
"""

from conftest import (
    TIMEOUT,
    forged_passport,
    passport_header_value,
    require,
    trusted_passport,
    unsigned_passport,
)


def _present(http, token):
    url = require("clearinghouse_url")
    return http.get(url, headers=passport_header_value(token), timeout=TIMEOUT)


def test_clearinghouse_2_2_rejects_untrusted_passport(http):
    """Clause 2 (Passport flows): a Passport Clearinghouse MUST check the validity of the Passport.

    A Passport signed by an untrusted key must be refused.
    """
    r = _present(http, forged_passport())
    assert r.status_code in (401, 403), (
        f"clearinghouse accepted a passport signed by an untrusted key (HTTP {r.status_code})"
    )


def test_clearinghouse_2_2_rejects_unsigned_passport(http):
    """Clause 2.2: an unsigned Passport (alg=none) must be refused."""
    r = _present(http, unsigned_passport())
    assert r.status_code in (401, 403), (
        f"clearinghouse accepted an unsigned passport (HTTP {r.status_code})"
    )


def test_clearinghouse_2_2_rejects_request_without_passport(http):
    """Clause 2.2: a request that presents no passport must be refused."""
    url = require("clearinghouse_url")
    r = http.get(url, timeout=TIMEOUT)
    assert r.status_code in (401, 403), (
        f"clearinghouse served data with no passport (HTTP {r.status_code})"
    )


def test_clearinghouse_5_1_1_accepts_valid_passport(http):
    """Clause 5.1.1: a valid Passport is accepted. Positive control for the tests above.

    Needs AAI_TRUSTED_KEY_PEM. Without a passport the clearinghouse accepts,
    the refusal tests prove nothing.
    """
    r = _present(http, trusted_passport())
    assert 200 <= r.status_code < 300, (
        f"clearinghouse refused a valid passport (HTTP {r.status_code})"
    )


def test_clearinghouse_5_1_1_rejects_expired_passport(http):
    """Clause 5.1.1: JWT checks (such as expiry) MUST pass before access is granted.

    Needs AAI_TRUSTED_KEY_PEM so the signature is valid and only expiry is wrong.
    """
    r = _present(http, trusted_passport(expires_in=-60))
    assert r.status_code in (401, 403), (
        f"clearinghouse accepted an expired passport (HTTP {r.status_code})"
    )
