# OpenEMR API coverage

## Verified documentation, base URL, and authentication

- OpenAPI UI: <https://demo.openemr.io/a/openemr/swagger/>
- OpenAPI document: <https://demo.openemr.io/a/openemr/swagger/openemr-api.yaml>
- FHIR CapabilityStatement: <https://demo.openemr.io/a/openemr/apis/default/fhir/metadata>
- Live SMART discovery: <https://demo.openemr.io/a/openemr/apis/default/fhir/.well-known/smart-configuration>
- OpenEMR authentication guide: <https://github.com/openemr/openemr/blob/rel-860/Documentation/api/AUTHENTICATION.md>
- OpenEMR FHIR guide: <https://github.com/openemr/openemr/blob/rel-860/Documentation/api/FHIR_API.md>
- OpenAPI server base: `/a/openemr/apis/default/`
- FHIR base: `/a/openemr/apis/default/fhir`
- OAuth authorization endpoint: `/a/openemr/oauth2/default/authorize`
- OAuth token endpoint: `/a/openemr/oauth2/default/token`

The official OpenEMR guide recommends OAuth 2.0 Authorization Code for
interactive applications. Register the application first, authorize it in a
browser, and exchange its authorization code at the token endpoint. Public
clients must use PKCE; the live SMART discovery document advertises `S256`.
OpenEMR documents SMART app registration at
`/interface/smart/register-app.php`, followed by enabling/approving the app
under Administration → System → API Clients. The current live discovery
response does not advertise a `registration_endpoint`. Do not register an app
on the public demo without operator authorization.

The live discovery document currently advertises `authorization_code`,
`client_credentials`, and `password`. This does not make the latter flows
appropriate for these UI-backed tests: the official guide describes
client-credentials as a confidential `private_key_jwt` flow for backend
services, and says password grant is not recommended and must be enabled.
The framework does not request tokens, use password grant, or refresh tokens.
It only accepts an already-issued Bearer token through `OPENEMR_API_TOKEN`.

The live discovery document includes `api:fhir`, `openid`, and the
resource-specific `user/{Resource}.rs` scopes for Patient, Practitioner,
Encounter, and Observation. Configure only the scopes required by the
authorized test client. The UI login username/password are not API tokens.
At this run, no API token is configured, so protected resource behavior
cannot be claimed as verified.

The live CapabilityStatement reports FHIR R4 (`4.0.1`) and lists `Patient`,
`Practitioner`, `Encounter`, and `Observation` with `read` and `search-type`
interactions. It documents the `_id` search parameter for each resource.
The official FHIR guide shows `_count=10` in a read-only Observation search
example. The automated `_count=1` check below verifies the page-size cap when
an authorized token is configured; it does not claim that a next page was
followed.

## Coverage results

Results below describe the current run against the alternate-A demo. No
write request was sent. “Skipped” means the protected test was collected but
not executed because an authorized token and, where required, configured
synthetic resource IDs were unavailable.

| Endpoint | Method | Authentication requirement | Scenario | Expected result | Actual result | Coverage |
|---|---|---|---|---|---|---|
| `/apis/default/fhir/metadata` | GET | None | Availability, JSON content type, response under the project 10-second target | 200 | Passed; 200 | Covered |
| `/apis/default/fhir/metadata` | GET | None | CapabilityStatement required fields/types and four resource read/search declarations | 200 | Passed; assertions matched | Covered |
| `/apis/default/fhir/metadata` | GET with `Accept: application/xml` | None | Metadata content-type fallback | 200 with JSON content type | Passed; 200 and JSON | Covered |
| `/apis/default/fhir/metadata` | HEAD | None | Undocumented method behavior; OpenAPI lists GET only | 404 | Passed; 404 | Covered for current demo behavior |
| `/apis/default/fhir/Patient?_id={synthetic-id}` | GET | Patient search scope required; omitted in this test | Authorization guard without a token | 401 | Passed; 401 without a token | Covered |
| `/apis/default/fhir/Practitioner?_id={synthetic-id}` | GET | Practitioner search scope required; omitted in this test | Authorization guard without a token | 401 | Passed; 401 without a token | Covered |
| `/apis/default/fhir/Encounter?_id={synthetic-id}` | GET | Encounter search scope required; omitted in this test | Authorization guard without a token | 401 | Passed; 401 without a token | Covered |
| `/apis/default/fhir/Observation?_id={synthetic-id}` | GET | Observation search scope required; omitted in this test | Authorization guard without a token | 401 | Passed; 401 without a token | Covered |
| `/apis/default/fhir/Patient/{uuid}` | GET | Patient read scope required; omitted in this test | Authorization guard without a token | 401 | Passed; 401 without a token | Covered |
| `/apis/default/fhir/Practitioner/{uuid}` | GET | Practitioner read scope required; omitted in this test | Authorization guard without a token | 401 | Passed; 401 without a token | Covered |
| `/apis/default/fhir/Encounter/{uuid}` | GET | Encounter read scope required; omitted in this test | Authorization guard without a token | 401 | Passed; 401 without a token | Covered |
| `/apis/default/fhir/Observation/{uuid}` | GET | Observation read scope required; omitted in this test | Authorization guard without a token | 401 | Passed; 401 without a token | Covered |
| `/apis/default/fhir/Patient?_id={configured-id}` | GET | Authorized Bearer token and configured synthetic Patient ID | Search Bundle structure, resource type, and matching ID | 200; one matching Patient | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Patient/{configured-id}` | GET | Authorized Bearer token and configured synthetic Patient ID | Read resource type and matching ID | 200; Patient with matching ID | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Practitioner?_id={configured-id}` | GET | Authorized Bearer token and configured synthetic Practitioner ID | Search Bundle structure, resource type, and matching ID | 200; one matching Practitioner | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Practitioner/{configured-id}` | GET | Authorized Bearer token and configured synthetic Practitioner ID | Read resource type and matching ID | 200; Practitioner with matching ID | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Encounter?_id={configured-id}` | GET | Authorized Bearer token and configured synthetic Encounter ID | Search Bundle structure, resource type, and matching ID | 200; one matching Encounter | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Encounter/{configured-id}` | GET | Authorized Bearer token and configured synthetic Encounter ID | Read resource type and matching ID | 200; Encounter with matching ID | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Observation?_id={configured-id}` | GET | Authorized Bearer token and configured synthetic Observation ID | Search Bundle structure, resource type, and matching ID | 200; one matching Observation | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/Observation/{configured-id}` | GET | Authorized Bearer token and configured synthetic Observation ID | Read resource type and matching ID | 200; Observation with matching ID | Skipped; token and ID not configured | Untested |
| `/apis/default/fhir/{Resource}?_id={nonexistent-uuid}` | GET | Authorized Bearer token with the resource's search scope | Empty search result for each of the four resources | 200; empty searchset Bundle | Skipped; token not configured | Untested |
| `/apis/default/fhir/{Resource}/{nonexistent-uuid}` | GET | Authorized Bearer token with the resource's read scope | Invalid/nonexistent resource ID for each of the four resources | 404 per OpenAPI | Skipped; token not configured | Untested |
| `/apis/default/fhir/Patient?_count=1` | GET | Authorized Bearer token with Patient search scope | Verify `_count` page-size cap | 200; searchset Bundle with at most one entry | Skipped; token not configured | Untested; next-page traversal not covered |
| Protected write operations | POST/PUT/PATCH/DELETE | Not applicable | Write behavior against the public demo | Not sent | Not run by design | Excluded |

`{nonexistent-uuid}` is an all-zero UUID, not a real record identifier. The
unauthorized tests return 401 before resource-existence behavior can be
assessed. The new authorized tests use IDs supplied locally via environment
variables and do not print response bodies or tokens.

The live metadata endpoint returned `application/json` for `Accept:
application/fhir+xml`, `application/xml`, and `text/plain` during a read-only
probe. Only the existing `application/xml` fallback is part of the automated
suite; that observation is not a claim that resource endpoints support or
reject those formats.

## Test execution

`tests/api/test_fhir_metadata.py` and `tests/api/test_fhir_resources.py` run
independently from UI tests. The metadata/authorization suite has 12 passing
cases. The resource suite adds 8 positive search/read cases, 4 empty-search
cases, 4 invalid-ID cases, and 1 `_count` case; all 17 are skipped until
authorized test configuration is supplied. Skipped cases are untested, not
passed.

Set `OPENEMR_API_TOKEN` and the four `OPENEMR_FHIR_TEST_*_ID` values in a local
`.env` file using synthetic demo resources before running positive resource
tests. `.env` is ignored by Git. Never place tokens or resource IDs in this
document or test output.

Latest independent regression runs:

- API: 12 passed, 17 skipped.
- UI: 3 passed, 8 skipped because `OPENEMR_USERNAME` and
  `OPENEMR_PASSWORD` are not configured.
- Full suite: 15 passed, 25 skipped.

The full run also reports one existing pytest-playwright deprecation warning
for its session-scoped `base_url` fixture.
