# Interview Guide: Healthcare E2E Automation Framework

This guide describes the implementation in this repository. Keep results honest: skipped authenticated tests are not passed tests.

## 1. 30-second introduction

> I built a Python test framework for the OpenEMR demo using Pytest and Playwright. It uses the Page Object Model for login, Calendar, and Patient Finder UI workflows, and a small Requests-based client for read-only FHIR API checks. Pytest fixtures provide shared setup, optional credentials, and API clients. The project generates an HTML report and captures masked screenshots when browser tests fail. Public-demo data is not modified, and credential-dependent scenarios are clearly skipped when authorized local configuration is unavailable.

## 2. Two-minute project explanation

> The project tests an electronic health record demo from both the browser and API sides. In the UI suite, a shared fixture opens OpenEMR. The tests use page objects to interact with the login screen, Calendar iframe, and Patient Finder iframe. Playwright role/label locators and web-first assertions make the checks easier to read and less dependent on fixed waits.
>
> In the API suite, `OpenEMRApiClient` sends read-only GET or HEAD requests to the FHIR API. Tests check the public FHIR CapabilityStatement and confirm protected searches and reads return an authorization error without a token. Additional positive read/search scenarios require an already authorized token and synthetic resource IDs; those tests skip when the values are missing.
>
> `conftest.py` contains common fixtures and a Pytest report hook. `pytest.ini` configures discovery and a self-contained `pytest-html` report. Optional secrets live in a local `.env`, which is excluded from Git. GitHub Actions installs the dependencies and browser, runs the suite without optional credentials, and uploads the HTML report.
>
> The latest local full run collected 40 cases: 15 passed, 25 skipped, and none failed or errored. The skips reflect missing authorized credentials, so I do not describe them as passing.

## 3. Five-minute detailed framework explanation

### Purpose and scope

This is a portfolio practice framework against the public OpenEMR alternate demo. The test scope includes UI loading and invalid-login behavior, authenticated Calendar and Finder flows, public FHIR metadata, and unauthenticated authorization checks. Protected FHIR read/search cases are implemented but require explicit local authorization. The suite does not create or alter public-demo records.

### Architecture and execution

Pytest discovers `tests/**/*.py` using `pytest.ini`. Its plugin supplies the browser `page` fixture. Project fixtures in `conftest.py` provide the app URL, navigate to the application, supply optional UI credentials, and create API clients. Each test either uses a page object or the API client, performs an interaction/request, and checks a result. The report hook can save a masked screenshot when a test fails. Pytest-html writes the final report to `reports/healthcare_report.html`.

### UI design

`LoginPage` provides labeled username/password controls and the Login button. `CalendarPage` scopes its controls to `iframe[name="cal"]`; `PatientSearchPage` scopes Finder fields and controls to `iframe[name="fin"]`. Tests do not search for or print patient records. Authenticated test functions request `demo_credentials`; missing values cause those functions to skip at fixture setup. If values are present but incorrect, the tests run and their existing title/content assertions can fail.

### API design

`OpenEMRApiClient` builds the FHIR base URL from the configured application URL. It optionally attaches an already-issued Bearer token and exposes only metadata/resource GETs and metadata HEAD. API metadata tests validate the live capability contract. The unauthenticated client is intentionally used to verify the server rejects protected resource requests with 401. Positive reads, searches, empty results, nonexistent IDs, and `_count` are separate token-gated tests; they are not evidence of live success until actually run with authorized configuration.

### Safety and reporting

`.env.example` documents variable names without values; `.gitignore` excludes local `.env` files, screenshots, reports, caches, and virtual environments. Screenshots mask iframe and common data-entry/result containers, and the CI workflow uploads the HTML report only, not screenshots. Review generated output before sharing it because masking cannot guarantee that every possible sensitive string is removed.

### CI and collaboration

The GitHub Actions workflow runs on push, pull request, or manual dispatch. It installs the declared requirements and Chromium, runs the same suite without secrets, then uploads the report artifact. The workspace currently has no `.git` metadata, so I cannot claim that commits or pushes were made from this copy. The workflow is present in source; commits, branches, and pull requests should be used when the project is initialized as a GitHub repository.

## 4. Important files

| File | Responsibility |
|---|---|
| `conftest.py` | Loads `.env`; defines app URL, browser-page, optional credential, authenticated API-client, and unauthenticated API-client fixtures; captures masked screenshots after failures |
| `pytest.ini` | Defines test discovery, verbose/short traceback options, report location/format, and default base URL |
| `requirements.txt` | Declares Pytest, Playwright, Requests, dotenv, and HTML-report dependencies |
| `.env.example` | Lists optional URL, UI credential, API token, and synthetic resource ID variables without secret values |
| `.gitignore` | Excludes secrets and local/generated files while permitting `.env.example` |
| `pages/login_page.py` | Login page locators and actions |
| `pages/calendar_page.py` | Calendar iframe locators and view/date actions |
| `pages/patient_search_page.py` | Finder navigation, iframe locators, search controls, and dropdown actions |
| `tests/ui/test_application.py` | Application load/title smoke test |
| `tests/ui/test_login.py` | Invalid and empty login validation |
| `tests/ui/test_calendar.py` | Authenticated Calendar smoke test |
| `tests/ui/test_calendar_views.py` | Authenticated Day/Week/Month and date navigation checks |
| `tests/ui/test_patient_search.py` | Authenticated Finder fields, filter controls, and dropdown checks |
| `tests/api/test_fhir_metadata.py` | Metadata contract, response checks, and no-token authorization behavior |
| `tests/api/test_fhir_resources.py` | Optional authorized, read-only FHIR scenarios |
| `utils/openemr_api_client.py` | Reusable read-only FHIR HTTP client |
| `docs/api_coverage.md` | Endpoint, scenario, and observed API coverage status |
| `docs/execution_flow.md` | Test lifecycle, fixture and reporting flow |
| `.github/workflows/tests.yml` | CI execution and report artifact upload |
| `.mcp.json`, `.vscode/mcp.json` | Playwright MCP server configuration at project and editor scope |

## 5. UI automation step by step

1. Pytest discovers a UI test under `tests/ui/`.
2. The test requests `openemr_page`; the Playwright plugin creates `page`, and `conftest.py` navigates it to `app_url`.
3. An authenticated test also requests `demo_credentials`. Missing username/password skips this test. Otherwise, the test passes the configured values to `LoginPage`.
4. The page object fills labeled inputs and clicks Login.
5. The test uses Playwright `expect` assertions to check the authenticated title or expected UI state.
6. Calendar/Finder page objects locate controls in their frames and perform the requested read-only UI interactions.
7. If a test fails and a page remains available, the report hook attempts a masked screenshot.

The login tests use an intentionally invalid synthetic username/password to verify error handling; those values are not usable credentials.

## 6. API automation step by step

1. Pytest requests `fhir_api_client` or `unauthenticated_fhir_api_client`.
2. `conftest.py` constructs `OpenEMRApiClient` with `app_url`; the authenticated fixture attaches `OPENEMR_API_TOKEN` only if supplied.
3. The API test calls `get_fhir_metadata`, `head_fhir_metadata`, or `get_fhir_resource`.
4. `OpenEMRApiClient` builds the FHIR URL, sets the FHIR JSON Accept header, optionally sets Bearer authorization, and applies a request timeout.
5. The test validates status, content type, timing, response fields, capability declarations, or authorization behavior.
6. The fixture closes the Requests session after the test.

No API test performs a write. `test_fhir_resources.py` skips each protected case when its required token and/or test ID is missing.

## 7. Pytest fixtures

- `app_url` is session-scoped and reads `OPENEMR_BASE_URL`, with the alternate demo as its default.
- `openemr_page` is function-scoped, depends on Playwright's `page`, navigates to the app, and returns the page.
- `demo_credentials` is session-scoped. It returns the username/password pair or skips tests that request it if either value is absent.
- `fhir_api_client` creates a client with an optional Bearer token and closes its session after the test.
- `unauthenticated_fhir_api_client` creates a client without credentials and closes it after the test.
- `pytest_runtest_makereport` is a hook, not a fixture. It checks the test report and attempts screenshot capture for failures.

## 8. Page Object Model

The page objects group page-specific locators and actions. Tests choose the workflow and assert the expected result; the objects encapsulate how a UI control is located or operated. Frame locators are part of the relevant page objects because Calendar and Finder are displayed inside iframes.

## 9. Locators and assertions

The implementation uses accessible locators such as `get_by_label` and `get_by_role`, plus verified CSS locators for controls in the OpenEMR navigation and frames. Scoping locators to the navigation landmark or an iframe avoids ambiguous page-wide matches. Playwright `expect` assertions wait for conditions such as visibility, title, or text instead of using hardcoded sleeps.

## 10. MCP-assisted development

Project/editor MCP configuration starts the Playwright MCP server. During development, MCP-assisted browser exploration was used to inspect the live demo's navigation, accessible controls, iframe structure, and visible API documentation. This supported verification of locators and behavior before encoding them in page objects and tests. Exploration was read-only; it did not create or edit patient records.

## 11. Environment variables

`python-dotenv` loads `.env` from the working directory when `conftest.py` is imported. Values can also be provided by the shell/CI environment. UI tests use `OPENEMR_USERNAME` and `OPENEMR_PASSWORD`; the API client optionally reads `OPENEMR_API_TOKEN`. The API resource tests use `OPENEMR_FHIR_TEST_{RESOURCE}_ID` variables. `.env.example` is a template, not a credential source. Secrets are not written to test logs intentionally.

## 12. Screenshots and reports

`pytest.ini` enables the `pytest-html` plugin's self-contained report at `reports/healthcare_report.html`. On failure, the hook in `conftest.py` masks iframes, inputs, textareas, selects, tables, grids, and dialogs before saving a full-page screenshot to `screenshots/`. Capture errors are reported by exception type without dumping page contents. Reports and screenshots are in `.gitignore`; the workflow uploads only the report. Always review artifacts before distributing them.

## 13. Git and GitHub

The project configures `.gitignore` and now has a GitHub Actions workflow, but this workspace copy contains no `.git` directory. Therefore, no local commit history, remote, or push can be verified. In an initialized repository, use feature branches, review changes, commit the source/docs/workflow (not `.env`, reports, or screenshots), and open a pull request. CI will run the suite and attach the HTML report to the workflow run.

## 14. Common interview questions

**Why use Pytest?**  
It discovers tests, provides fixtures and parametrization, and integrates with plugins such as Playwright and pytest-html.

**Why use Page Object Model?**  
It keeps UI selectors and actions in reusable classes, leaving test functions focused on behavior.

**How do you handle iframes?**  
The page object creates a `FrameLocator` for the named iframe and locates controls within that frame.

**How do you avoid flaky fixed waits?**  
Use Playwright locators and auto-waiting `expect` assertions for the expected state instead of `sleep`.

**How do you handle optional credentials?**  
Authenticated tests request the credential fixture, which skips when values are missing. When values are present, tests execute and validate login normally.

**How do you test API authorization?**  
The unauthenticated client calls protected read/search endpoints and the tests assert HTTP 401.

**Are the protected FHIR read tests passing?**  
They are implemented but skipped without an authorized token and synthetic IDs. I report them as untested, not passed.

**How do you protect credentials?**  
Use environment variables or a local ignored `.env`; only placeholder keys are in `.env.example`. Do not put secrets into source control or logs.

**What happens on UI failure?**  
The Pytest report hook attempts a screenshot with common form and data containers masked. Pytest-html records the run in a standalone report.

**Does the suite modify patient data?**  
No. The public demo tests are read-only. Login validation submits only invalid synthetic values; API tests use GET/HEAD.

**What is the current test result?**  
The latest full run collected 40 cases: 15 passed and 25 skipped, with no failures or errors. The skipped cases need authorized configuration.

**What GitHub workflow is implemented?**  
GitHub Actions installs dependencies and Chromium, runs Pytest without optional credentials, and uploads the HTML report. This workspace itself has no Git metadata, so I cannot claim that it has been committed or pushed.

## 15. Challenges and resolutions

- **OpenEMR uses iframes:** scoped Calendar and Finder locators through named frame locators.
- **Navigation labels can be ambiguous:** page objects scope navigation locators to the navigation landmark and use verified selectors.
- **Public demo credentials can be unavailable:** missing optional UI credentials now skip only tests that require them; invalid configured values still cause test assertions to run.
- **FHIR resource access is protected:** test unauthenticated behavior directly and gate positive resource scenarios on an authorized token and synthetic IDs.
- **Patient privacy matters in artifacts:** tests avoid write operations, screenshot masking covers common data regions, and generated artifacts are ignored by Git; review remains necessary.
- **CI needs to work without secrets:** run public/unauthenticated checks and report protected scenarios as skipped rather than injecting credentials.

For the exact sequence from command to HTML report, see [execution_flow.md](execution_flow.md).
