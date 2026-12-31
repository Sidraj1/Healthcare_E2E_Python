# Test Execution Flow

This document follows the implemented path from a Pytest command to the HTML report.

## Flow diagram

```text
Pytest command
    -> pytest.ini configuration and test discovery
    -> fixtures in conftest.py
    -> test function in tests/ui/ or tests/api/
    -> page object in pages/ or OpenEMRApiClient in utils/
    -> OpenEMR demo UI or FHIR API
    -> Playwright expect/assert or API response assertions
    -> failure screenshot hook, when a browser page is available
    -> pytest-html report
```

## 1. Command and configuration

Examples:

```powershell
python -m pytest
python -m pytest tests\ui\
python -m pytest tests\api\
```

`pytest.ini` sets `testpaths = tests` and the `test_*.py` naming convention, enables verbose output with short tracebacks, and configures the self-contained report at `reports/healthcare_report.html`. It also supplies a default `base_url` for the Playwright plugin. The project fixture `app_url` separately reads `OPENEMR_BASE_URL` and otherwise uses the alternate OpenEMR demo URL.

Pytest discovers UI tests under `tests/ui/` and API tests under `tests/api/`. Parametrization in the API tests creates separate cases for each supported resource type.

## 2. Shared fixtures in `conftest.py`

- `app_url` is a session-scoped URL configuration fixture.
- `openemr_page` uses the Playwright plugin's `page`, navigates to `app_url`, and returns the page.
- `demo_credentials` returns `OPENEMR_USERNAME` and `OPENEMR_PASSWORD`. If either is missing, Pytest skips the test requesting this fixture. Invalid non-empty values are not skipped.
- `fhir_api_client` creates `OpenEMRApiClient` and supplies `OPENEMR_API_TOKEN` if configured.
- `unauthenticated_fhir_api_client` creates the same client without a token.
- Both API fixtures close the Requests session after the test.

`load_dotenv()` loads optional `.env` values when `conftest.py` is imported. Existing shell/CI environment configuration is also available to `os.getenv`.

## 3. UI test path

An authenticated Calendar test requests `openemr_page`, `app_url`, and `demo_credentials`. A missing credential makes Pytest report that test as skipped before its body runs. With credentials present:

1. The test creates `LoginPage(page, app_url)` and navigates to the app.
2. `LoginPage.login()` fills the labeled username and password inputs and clicks the Login button.
3. The test checks the authenticated page title with Playwright's `expect`.
4. The test creates `CalendarPage(page)`, whose `FrameLocator` scopes controls to `iframe[name="cal"]`.
5. The test checks Calendar controls/date or performs a view/date action and checks the resulting UI state.

Finder tests follow the same login path, then use `PatientSearchPage`. That page object waits for the Calendar frame, expands navigation if necessary, opens Finder, and scopes search fields and controls to `iframe[name="fin"]`.

The unauthenticated UI tests in `tests/ui/test_login.py` do not request `demo_credentials`; they can still verify empty/invalid login behavior without configured demo credentials.

## 4. API test path

The API tests request one of the API client fixtures:

1. `OpenEMRApiClient` combines `app_url` with `/apis/default/fhir`.
2. `get_fhir_metadata()`, `head_fhir_metadata()`, or `get_fhir_resource()` makes a Requests call with a timeout and FHIR JSON Accept header.
3. If an optional token is configured, the client adds a Bearer authorization header. The client does not obtain or refresh tokens.
4. `test_fhir_metadata.py` checks the public CapabilityStatement and checks that protected read/search calls without credentials return 401.
5. `test_fhir_resources.py` contains token-gated read-only resource tests. Per-resource search/read tests also require an environment-provided test ID. Missing prerequisites skip those tests; no skipped result is considered a pass.
6. The API fixture closes the session after the test.

The client exposes GET and HEAD only. The tests do not send API writes to the public demo.

## 5. Assertions and failure handling

UI checks use Playwright's web-first `expect` assertions for states such as visible elements, titles, and text. API checks inspect HTTP status, response headers, timing, JSON structure, or declared capabilities.

After a test phase, Pytest calls the `pytest_runtest_makereport` hook in `conftest.py`. When a report has failed and the item still has an open browser `page`, the hook attempts a full-page screenshot. It masks iframes, form controls, tables, grids, and dialogs and writes the file under `screenshots/`. A capture problem is reported by exception type; it does not replace the original test result. API tests without an open page do not produce screenshots.

## 6. HTML report

The `pytest-html` plugin reads the configured options from `pytest.ini` and writes `reports/healthcare_report.html`, including the run's passed, skipped, and failed results. `--self-contained-html` makes the report a standalone file. The repository `.gitignore` excludes generated reports and screenshots. GitHub Actions uploads the HTML report as a run artifact, not the screenshots.

## 7. Current CI behavior

`.github/workflows/tests.yml` installs the declared requirements and Chromium, then runs `python -m pytest` without optional credentials. Unauthenticated UI/API tests run; tests requiring UI credentials or a protected API token are reported as skipped. The artifact-upload step runs even when Pytest fails, so the report is available for diagnosis.

For local results and project details, see the [README](../README.md) and [API coverage](api_coverage.md).
