# AAI conformance tests

Tests for the AAI "Conformance for ..." sections, one file per role:

| File | Spec section |
|---|---|
| `test_clients.py` | Conformance for Clients/Applications |
| `test_brokers.py` | Conformance for Brokers |
| `test_visa_issuers.py` | Conformance for Visa Issuers (and Passport Format) |
| `test_passport_issuers.py` | Conformance for Passport Issuers |
| `test_clearinghouses.py` | Conformance for Passport Clearinghouses |

Each test name carries the clause it checks, e.g. `test_clearinghouse_2_2_*` checks
clause 2.2 of "Conformance for Passport Clearinghouses". [SPEC_MAPPING.md](SPEC_MAPPING.md)
lists every clause, whether it is automated, and why the rest are not.

A test **fails** when the component it targets is configured and does not meet the clause.
A test **skips** when the setting it needs is missing. Skips are not passes.

## Run

```sh
cd conformance
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
AAI_ISSUER_URL=http://127.0.0.1:8080 python -m pytest -v
```

## Settings

| Variable | Used by | Meaning |
|---|---|---|
| `AAI_ISSUER_URL` | Visa and Passport Issuer tests | Base URL of the issuer that serves passports |
| `AAI_PASSPORT_PATH` | same | Path template for a passport; default `/api/passport/dataset/{dataset_id}` |
| `AAI_DATASET_ID` | same | Dataset to request; default `DUOS-000001` |
| `AAI_BROKER_URL` | Broker, Client, token-exchange tests | Base URL of the OpenID Provider (broker) |
| `AAI_ACCESS_TOKEN` | Broker tests, token exchange | A Passport-Scoped Access Token from the broker |
| `AAI_CLIENT_ID`, `AAI_CLIENT_SECRET` | Client and token-exchange tests | Client credentials registered with the broker |
| `AAI_CLEARINGHOUSE_URL` | Clearinghouse tests | Full URL of a data request that requires a passport |
| `AAI_PASSPORT_HEADER` | Clearinghouse tests | Header that carries the passport; default `Authorization` (sent as `Bearer`) |
| `AAI_TRUSTED_KEY_PEM` | Clearinghouse positive and expiry tests | Path to an RSA private key the clearinghouse trusts. Needed to make a valid passport and an expired one with a valid signature. |

## Results against the playground today

Against the playground issuer (`passport-playground-issuer`, port 8080) and the DRS mock
(`passport-playground-drs`, port 8090), with the broker and trusted-key settings unset:

- **9 fail**, each a real gap:
  - The issuer returns visas and passports as JSON objects, not signed JWTs (Visa 1.1.1, 1.1.2,
    1.1.3, 1.1.6; Passport Issuer 2). Visa 1.1.7 and Passport Format 2 pass for the JSON claims.
  - The issuer serves no OpenID discovery document, so it is not a Broker (Passport Issuer 1).
  - The DRS mock serves data with no passport, and with a passport signed by an untrusted key or with
    no signature (Clearinghouse 2.2). It is a data service, not a clearinghouse, so this is a
    gap in the playground, not a bug in the mock.
- **2 pass**: Visa 1.1.7 and Passport Format 2 (claims present).
- **10 skip**: the broker, client, token-exchange and trusted-key tests, until those settings are given.

With no settings at all, all 21 tests skip. Nothing is reported as a pass.

## Scope and limits

- The clause list is from the AAI v2.0 draft. The v1.2 `Conformance for` sections and the
  Visa Format text on `master` are identical to it (checked with `diff -w`), so the same
  clauses apply to v1.2.
- Signature checks use the JWT header only (`alg` is not `none`); JWKS-based signature
  verification is not written yet.
- No test covers Task-Specific Tokens (2.0 draft only). None of the 2.0 conformance clauses names them.
- Process clauses (consent, polling, RFC 6819 protection) are manual; see the mapping.
