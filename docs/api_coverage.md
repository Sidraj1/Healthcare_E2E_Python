# OpenEMR API Coverage

## Verified Documentation, Base URLs, and Authentication

- OpenAPI UI: https://demo.openemr.io/a/openemr/swagger/
- OpenAPI document: https://demo.openemr.io/a/openemr/swagger/openemr-api.yaml
- FHIR CapabilityStatement: https://demo.openemr.io/a/openemr/apis/default/fhir/metadata
- SMART discovery: https://demo.openemr.io/a/openemr/apis/default/fhir/.well-known/smart-configuration
- OpenEMR authentication guide: https://github.com/openemr/openemr/blob/rel-860/Documentation/api/AUTHENTICATION.md
- OpenEMR FHIR guide: https://github.com/openemr/openemr/blob/rel-860/Documentation/api/FHIR_API.md

**Base URLs**

- OpenAPI server base: `/a/openemr/apis/default/`
- FHIR base: `/a/openemr/apis/default/fhir`
- OAuth authorization endpoint: `/a/openemr/oauth2/default/authorize`
- OAuth token endpoint: `/a/openemr/oauth2/default/token`

The official OpenEMR guide recommends OAuth 2.0 Authorization Code flow for interactive applications. The application must be registered and approved before authorization. Public clients must use PKCE; the live SMART discovery document advertises the `S256` method.

OpenEMR documents application registration through `/interface/smart/register-app.php`, followed by enabling or approving the application under **Administration → System → API Clients**. The current live discovery response does not advertise a `registration_endpoint`. Do not register an application on the public demo without operator authorization.

The live discovery document advertises `authorization_code`, `client_credentials`, and `password` grant types. However, these flows are not interchangeable. The official guide describes client credentials as a confidential backend flow using `private_key_jwt`. Password grant is not recommended and must be enabled.

This framework does not obtain tokens, use password grant, or refresh tokens. It accepts an already-issued Bearer token through `OPENEMR_API_TOKEN`.

The live discovery document includes `api:fhir`, `openid`, and resource-specific `user/{Resource}.rs` scopes for Patient, Practitioner, Encounter, and Observation. Only the scopes required by an authorized test client should be configured.

The UI login username and password are not API credentials. No API token was configured during the latest test run, so successful access to protected FHIR resources has not been verified.

The live CapabilityStatement reports FHIR R4 (`4.0.1`) and lists Patient, Practitioner, Encounter, and Observation with `read` and `search-type` interactions. It also documents the `_id` search parameter for each resource.

The official FHIR guide includes `_count=10` in a read-only Observation search example. This project includes an automated `_count=1` check, but it remains skipped until an authorized token is configured. The test does not claim to verify pagination or next-page traversal.

## Coverage Results

The following results describe the latest run against the alternate-A OpenEMR demo. All executed requests were read-only. No write request was sent.

A skipped test was collected by pytest but not executed because the required authorized token and, where applicable, synthetic resource IDs were not configured.

| Endpoint | Method | Authentication | Scenario | Expected result | Actual result | Status |
|---|---|---|---|---|---|---|
| `/apis/default/fhir/metadata` | GET | None | Availability, JSON content type, response within the 10-second project target | 200 | Passed; 200 | Covered |
| `/apis/default/fhir/metadata` | GET | None | CapabilityStatement required fields, types, and four resource read/search declarations | 200 | Passed; assertions matched | Covered |
| `/apis/default/fhir/metadata` | GET | None | Request with `Accept: application/xml` | 200 with JSON content type | Passed; 200 and JSON | Covered |
| `/apis/default/fhir/metadata` | HEAD | None | Undocumented method behavior; OpenAPI lists GET only | 404 | Passed; 404 | Covered for current demo behavior |
| `/apis/default/fhir/Patient?_id={synthetic-id}` | GET | No token supplied | Patient search authorization guard | 401 | Passed; 401 | Covered |
| `/apis/default/fhir/Practitioner?_id={synthetic-id}` | GET | No token supplied | Practitioner search authorization guard | 401 | Passed; 401 | Covered |
| `/apis/default/fhir/Encounter?_id={synthetic-id}` | GET | No token supplied | Encounter search authorization guard | 401 | Passed; 401 | Covered |
| `/apis/default/fhir/Observation?_id={synthetic-id}` | GET | No token supplied | Observation search authorization guard | 401 | Passed; 401 | Covered |
| `/apis/default/fhir/Patient/{uuid}` | GET | No token supplied | Patient read authorization guard | 401 | Passed; 401 | Covered |
| `/apis/default/fhir/Practitioner/{uuid}` | GET | No token supplied | Practitioner read authorization guard | 401 | Passed; 401 | Covered |
| `/apis/default/fhir/Encounter/{uuid}` | GET | No token supplied | Encounter read authorization guard | 401 | Passed; 401 | Covered |
| `/apis/default/fhir/Observation/{uuid}` | GET | No token supplied | Observation read authorization guard | 401 | Passed; 401 | Covered |
| `/apis/default/fhir/Patient?_id={configured-id}` | GET | Authorized Bearer token and configured synthetic Patient ID | Search Bundle structure, resource type, and matching ID | 200; one matching Patient | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Patient/{configured-id}` | GET | Authorized Bearer token and configured synthetic Patient ID | Read resource type and matching ID | 200; Patient with matching ID | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Practitioner?_id={configured-id}` | GET | Authorized Bearer token and configured synthetic Practitioner ID | Search Bundle structure, resource type, and matching ID | 200; one matching Practitioner | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Practitioner/{configured-id}` | GET | Authorized Bearer token and configured synthetic Practitioner ID | Read resource type and matching ID | 200; Practitioner with matching ID | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Encounter?_id={configured-id}` | GET | Authorized Bearer token and configured synthetic Encounter ID | Search Bundle structure, resource type, and matching ID | 200; one matching Encounter | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Encounter/{configured-id}` | GET | Authorized Bearer token and configured synthetic Encounter ID | Read resource type and matching ID | 200; Encounter with matching ID | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Observation?_id={configured-id}` | GET | Authorized Bearer token and configured synthetic Observation ID | Search Bundle structure, resource type, and matching ID | 200; one matching Observation | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Observation/{configured-id}` | GET | Authorized Bearer token and configured synthetic Observation ID | Read resource type and matching ID | 200; Observation with matching ID | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/{Resource}?_id={nonexistent-uuid}` | GET | Authorized Bearer token with the resource's search scope | Empty search result for each of the four resources | 200; empty searchset Bundle | Skipped; token not configured | Untested |
| `/apis/default/fhir/{Resource}/{nonexistent-uuid}` | GET | Authorized Bearer token with the resource's read scope | Invalid or nonexistent resource ID for each of the four resources | 404, as documented in OpenAPI | Skipped; token not configured | Untested |
| `/apis/default/fhir/Patient?_count=1` | GET | Authorized Bearer token with Patient search scope | Verify `_count` page-size limit | 200; searchset Bundle with at most one entry | Skipped; token not configured | Untested; pagination not covered |
| Protected write operations | POST/PUT/PATCH/DELETE | Not applicable | Write behavior against the public demo | Not sent | Not run by design | Excluded |

`{nonexistent-uuid}` represents an all-zero UUID, not a real resource identifier. The unauthorized tests return 401 before resource existence can be assessed.

The authorized resource tests use IDs supplied locally through environment variables. The test implementation does not print API tokens or response bodies.

During a separate read-only probe, the live metadata endpoint returned `application/json` for requests using `Accept: application/fhir+xml`, `application/xml`, and `text/plain`. Only the `application/xml` fallback is covered by the automated suite. This observation does not establish how resource endpoints handle those formats.

## Test Execution

The API tests are maintained separately from the UI tests:

- `tests/api/test_fhir_metadata.py`
- `tests/api/test_fhir_resources.py`

The metadata and authorization tests contain 12 passing cases.

The resource test module contains 17 protected test cases:

- 8 positive search and read cases
- 4 empty-search cases
- 4 invalid-resource-ID cases
- 1 `_count` page-size case

All 17 resource tests were skipped in the latest run because the required authorized API token was not configured. These tests are collected but remain unverified.

To run the protected resource tests, configure the following values in a local `.env` file using authorized synthetic demo resources:

- `OPENEMR_API_TOKEN`
- `OPENEMR_FHIR_TEST_PATIENT_ID`
- `OPENEMR_FHIR_TEST_PRACTITIONER_ID`
- `OPENEMR_FHIR_TEST_ENCOUNTER_ID`
- `OPENEMR_FHIR_TEST_OBSERVATION_ID`

The `.env` file is excluded from Git. Never commit API tokens or real patient information, and do not place credentials or resource IDs in this document or test output.

## Latest Regression Results

The latest independent test runs produced the following results:

| Test suite | Passed | Skipped | Failed |
|---|---:|---:|---:|
| API | 12 | 17 | 0 |
| UI | 3 | 8 | 0 |
| Full suite | 15 | 25 | 0 |

The full test run completed with **15 passed, 25 skipped, and 0 failed**.

One existing `pytest-playwright` deprecation warning was reported for its session-scoped `base_url` fixture. The warning originates from the installed third-party package, not from a project-defined fixture.

Skipped tests are reported separately and are not counted as passed tests.
