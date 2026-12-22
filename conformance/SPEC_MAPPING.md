# AAI conformance: clause-by-clause status

Every normative clause in the AAI "Conformance for ..." sections and the
GA4GH Visa Format, with the test that checks it and its status.

Source: the AAI v2.0 draft (`2.0-draft-agearh-tst`, `AAI/AAIConnectProfile.md`
and `AAI/ga4gh_passport_v1.md`). Clause text was extracted from that branch
only. The v1.2 text on `master` has the same sections; re-run the extraction
against `master` before treating v1.2 results as final.

Status key:

- **automated**: a test checks the clause as written.
- **partial**: a test checks part of the clause; the note says which part.
- **not yet automated**: testable, but no test is written yet.
- **not automated (process)** / **(not testable)**: needs a human, a multi-step process, or a deployment property.

Counts: 66 clauses (from the 2.0 draft). Passing and failing results are not recorded here; run `pytest` for those.

## Conformance for Clients/Applications

| Clause | Level | Requirement | Status | Test / note |
|---|---|---|---|---|
| Client-1.1 | MUST | Confidential clients implement OAuth2 Authorization Code flow | not automated (process) | Flow check; needs a browser login run |
| Client-1.2 | SHOULD | Public clients use Authorization Code flow with PKCE | not automated (process) | Flow check; needs a browser login run |
| Client-2.1 | MUST | Sensitive data (secrets, codes, tokens) sent only over encrypted channels | not automated (not testable) | Deployment property (TLS) |
| Client-2.2 | MUST | Responses containing tokens or secrets set Cache-Control no-cache, no-store and Pragma no-cache | automated | test_client_2_2_token_responses_are_not_cacheable |
| Client-3 | MUST | Protect against client attacks outlined in RFC 6819 | not automated (process) | RFC 6819 review |

## Conformance for Brokers

| Clause | Level | Requirement | Status | Test / note |
|---|---|---|---|---|
| Broker-1 | MUST | Broker is an OpenID Provider | partial | test_broker_1_2_discovery_metadata (discovery document served) |
| Broker-1.1 | MUST | Broker conforms to OIDC Core | not yet automated | Would need an OIDC Core conformance suite |
| Broker-1.2 | MUST | Broker supports OIDC Discovery with metadata including a reachable jwks_uri | automated | test_broker_1_2_discovery_metadata |
| Broker-1.3 | MUST | Broker issues Passport-Scoped Access Tokens | not yet automated | Needs a Passport-Scoped access token from an auth-code flow |
| Broker-1.4 | MUST | Access tokens are in JWS format | automated | test_broker_1_4_access_token_is_jws |
| Broker-1.4.1 | MUST | GA4GH access tokens are GA4GH JWTs in Passport-Scoped Access Token format | not yet automated | Needs broker JWKS signature check |
| Broker-1.4.2 | MUST NOT | Access tokens do not contain GA4GH claims directly | automated | test_broker_1_4_2_access_token_has_no_ga4gh_claims |
| Broker-1.4.3 | MAY | Access tokens may carry additional non-GA4GH claims | not automated (not testable) | MAY clause |
| Broker-2 | MUST | Broker supports a Token Endpoint and a UserInfo Endpoint | automated | test_broker_2_endpoints_present |
| Broker-2.1 | SHOULD | Token Exchange is preferred over UserInfo for obtaining Visas | not automated (process) | Preference between flows |
| Broker-2.2 | MUST | With a valid Passport-Scoped access token, UserInfo returns Visas | automated | test_broker_2_2_userinfo_returns_visas |
| Broker-4a | MAY | Broker may support Token Exchange | not automated (not testable) | MAY clause; informational only |
| Broker-4b | MUST | If Token Exchange is implemented, it behaves as specified for passport issuance | partial | test_passport_issuer_3_token_exchange_issues_passport (positive path) |
| Broker-5 | MUST | Broker protects against attacks outlined in RFC 6819 | not automated (process) | RFC 6819 review |
| Broker-6a | MUST | Tokens are generated only after the user agreed to release claims for the requested scopes | not automated (process) | Consent process |
| Broker-6b | MUST | Claim-release consent adheres to OIDC Core section 3.1.2.4 | not automated (process) | Consent process |
| Broker-6.1 | MUST | Researcher approves claim release with granularity suitable for applicable privacy regulations | not automated (process) | Consent process |
| Broker-6.2a | MUST | Users can remove a remembered consent setting and be prompted again | not automated (process) | Consent process |
| Broker-6.2b | MUST | Bypassing consent prompts by remembered settings is opt-in only, with explicit user controls | not automated (process) | Consent process |
| Broker-7 | MUST | A Broker acting as Visa Issuer adheres to Conformance for Visa Issuers | not automated (process) | Covered by the Visa Issuer tests when the broker is also a visa issuer |

## Conformance for Visa Issuers

| Clause | Level | Requirement | Status | Test / note |
|---|---|---|---|---|
| VisaIssuer-1 | MUST | Visa Issuer provides one or more of the defined Visa types | partial | test_visa_issuer_1_1_1_visa_is_compact_jws (Document Token only) |
| VisaIssuer-1.1 | MAY | Visa Document Tokens may be issued without a revocation process | not automated (not testable) | MAY clause |
| VisaIssuer-1.1.1 | MUST | Visa Document Token conforms to JWS format (RFC 7515) | automated | test_visa_issuer_1_1_1_visa_is_compact_jws |
| VisaIssuer-1.1.2 | MUST | Visa Document Token is signed by the Visa Issuer | automated | test_visa_issuer_1_1_2_visa_is_signed (checks alg is not none; not the signature) |
| VisaIssuer-1.1.3a | MUST | JWS header contains jku per RFC 7515 section 4.1.2 | automated | test_visa_issuer_1_1_3_jku_header_present |
| VisaIssuer-1.1.3b | MUST | The jku endpoint serves the public key used to sign the token | not yet automated | Would GET the jku URL and check the key set |
| VisaIssuer-1.1.5 | MUST | Visas are signed with a conformant signing algorithm | partial | test_visa_issuer_1_1_2_visa_is_signed (not-none only; allowed list not checked) |
| VisaIssuer-1.1.6 | MUST NOT | Visa scope claim, if present, does not contain "openid" as a space-delimited value | automated | test_visa_issuer_1_1_6_scope_has_no_openid |

## Conformance for Passport Issuers

| Clause | Level | Requirement | Status | Test / note |
|---|---|---|---|---|
| PassportIssuer-1 | MUST | Passport Issuer is a Broker | automated | test_passport_issuer_1_is_broker |
| PassportIssuer-2 | MUST | Passports are signed with a conformant signing algorithm | partial | test_passport_issuer_2_passport_is_signed_jws (not-none only) |
| PassportIssuer-3 | MAY | Passports may be issued from the Token Endpoint via Token Exchange | partial | test_passport_issuer_3_token_exchange_issues_passport (positive path) |
| PassportIssuer-3.1 | MAY | Token Endpoint may support other OAuth2 grant types | not automated (not testable) | MAY clause; informational |
| PassportIssuer-3.2 | MUST | Client authentication is required for the Passport token exchange | not yet automated | Negative test: exchange without client credentials must be rejected |
| PassportIssuer-3.3 | MUST | requested_token_type is present with value urn:ga4gh:params:oauth:token-type:passport | partial | test_passport_issuer_3_3_requested_token_type_is_required (omitted case only) |
| PassportIssuer-3.4 | MUST | subject_token is a valid Passport-Scoped Access Token | not yet automated | Negative test: invalid subject_token must be rejected |
| PassportIssuer-3.5 | MUST | subject_token_type is urn:ietf:params:oauth:token-type:access_token | not yet automated | Negative test: wrong subject_token_type must be rejected |
| PassportIssuer-3.6 | MAY | Token Endpoint may accept or require other optional RFC 8693 parameters | not automated (not testable) | MAY clause |

## Conformance for Passport Clearinghouses

| Clause | Level | Requirement | Status | Test / note |
|---|---|---|---|---|
| Clearinghouse-1 | MUST | Clearinghouse trusts at least one Broker | not automated (process) | Trust configuration |
| Clearinghouse-1.1 | MAY | Clearinghouse may trust more than one Broker | not automated (not testable) | MAY clause |
| Clearinghouse-2 | MUST | Clearinghouse processes access tokens (via Broker endpoints) for Visas, or processes Passports directly | partial | test_clearinghouse_2_2_* (passport flow only) |
| Clearinghouse-2.1 | MUST | For access-token flows, Clearinghouse checks token validity or treats the token as opaque | not yet automated | Needs an access-token endpoint and a revoked token |
| Clearinghouse-2.2 | MUST | For Passport flows, Clearinghouse checks Passport validity | automated | test_clearinghouse_2_2_rejects_untrusted_passport, _unsigned_passport, _request_without_passport |
| Clearinghouse-4 | MUST | Clearinghouse protects against attacks outlined in RFC 6819 | not automated (process) | RFC 6819 review |
| Clearinghouse-4.1 | SHOULD | Client applications avoid spreading tokens to third-party services | not automated (process) | Client-side practice |
| Clearinghouse-5.1 | MUST | Visas pass all JWT checks (e.g. expiry) per this spec and the OIDC specs | automated | test_clearinghouse_5_1_1_rejects_expired_passport (with positive control test_clearinghouse_5_1_1_accepts_valid_passport) |
| Clearinghouse-5.2.1 | MUST | Visa Access Tokens undergo token checks per the access-token specification | not yet automated | Visa Access Token checks; needs an access-token visa |
| Clearinghouse-5.3.2a | MUST | Visa Document Token jku is verified as trusted for the iss in trusted-issuer configuration | not automated (process) | Trusted-issuer configuration |
| Clearinghouse-5.3.2b | MUST | The jku trust check is performed before the jku endpoint is called | not automated (process) | Requires instrumenting outbound requests |
| Clearinghouse-6 | MAY | Clients may use access tokens to poll which Visas remain valid | not automated (not testable) | MAY clause |
| Clearinghouse-6a | MUST NOT | Access token polling happens more than once per hour per Clearinghouse | not automated (process) | Polling scheduler behaviour |
| Clearinghouse-6b | MUST | Polling retries include exponential backoff with jitter | not automated (process) | Polling retry behaviour |
| Clearinghouse-6c | MUST | Polling stops when access is no longer needed, the token expires or is revoked, or a non-retryable status is returned | not automated (process) | Polling stop conditions |
| Clearinghouse-6.5a | MUST | If the endpoint returns updated Visas, use them and ignore the original GA4GH claim values | not automated (process) | Updated-visa handling |
| Clearinghouse-6.5b | MUST | If updated Visas cannot be applied, act as though the token was revoked | not automated (process) | Updated-visa handling |

## GA4GH JWT / Visa Format (ga4gh_passport_v1)

| Clause | Level | Requirement | Status | Test / note |
|---|---|---|---|---|
| Passport-Format-1 | MAY | Visa typ header may be JWT instead of vnd.ga4gh.visa+jwt | not automated (not testable) | MAY clause |
| Passport-Format-2 | MUST | Visa payload contains iss, sub, iat and exp claims | automated | test_passport_format_2_visa_has_standard_claims |
| Passport-Format-3 | MUST | Visa contains scope or jku | not yet automated | scope or jku presence |
| Passport-Format-4 | MUST | Visa header contains alg (REQUIRED) | not yet automated | alg header present (partly covered by VisaIssuer-1.1.2) |
| Passport-Format-5 | MUST | Visa exp claim is present (REQUIRED) | not yet automated | exp numeric (partly covered by Passport-Format-2) |
| Passport-Format-6 | MAY | Visa Assertion Source may make assertions very long-lived | not automated (not testable) | MAY clause |
| Passport-Format-7 | MAY | Visa Issuer may choose an earlier exp than the assertion source | not automated (not testable) | MAY clause |

## Totals

| Status | Clauses |
|---|---|
| not automated (process) | 21 |
| automated | 14 |
| not yet automated | 12 |
| not automated (not testable) | 11 |
| partial | 8 |
