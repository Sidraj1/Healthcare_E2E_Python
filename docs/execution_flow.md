# Test Execution Flow

This document explains how the automation framework runs from a Pytest command through test execution and HTML report generation.

## Flow Diagram

```text
Pytest command
    -> pytest.ini configuration and test discovery
    -> Fixtures in conftest.py
    -> Test function in tests/ui/ or tests/api/
    -> Page object in pages/ or OpenEMRApiClient in utils/
    -> OpenEMR demo UI or FHIR API
    -> Playwright assertions or API response assertions
    -> Failure screenshot hook (when a browser page is available)
    -> pytest-html report
```

## 1. Command and Configuration

The framework supports running the complete test suite or individual test modules.

```powershell
python -m pytest
python -m pytest tests/ui/
python -m pytest tests/api/
```

The `pytest.ini` file configures:

- `testpaths = tests` for test discovery.
- `test_*.py` as the test file naming convention.
- Verbose output with short tracebacks.
- The HTML report path: `reports/healthcare_report.html`.
- A default `base_url` for the Playwright plugin.

The project-level `app_url` fixture separately reads `OPENEMR_BASE_URL` and uses the alternate OpenEMR demo URL when the variable is not configured.

Pytest discovers UI tests under `tests/ui/` and API tests under `tests/api/`. Parametrized API tests generate separate test cases for the supported FHIR resource types.

## 2. Shared Fixtures in `conftest.py`

The shared fixtures provide configuration and reusable test resources.

- `app_url`: Session-scoped fixture that provides the application URL.
- `openemr_page`: Uses the Playwright plugin's `page` fixture, navigates to `app_url`, and returns the browser page.
- `demo_credentials`: Reads `OPENEMR_USERNAME` and `OPENEMR_PASSWORD`. If either value is missing, Pytest skips tests that request this fixture. Invalid non-empty credentials are not automatically skipped.
- `fhir_api_client`: Creates an `OpenEMRApiClient` instance and supplies `OPENEMR_API_TOKEN` when configured.
- `unauthenticated_fhir_api_client`: Creates the same API client without an authorization token.

Both API fixtures close their Requests session after the test finishes.

`load_dotenv()` loads optional values from the local `.env` file when `conftest.py` is imported. Environment variables already configured in the shell or CI environment can also be accessed through `os.getenv()`.

## 3. UI Test Execution

Authenticated Calendar tests request the `openemr_page`, `app_url`, and `demo_credentials` fixtures.

If the required credentials are missing, Pytest skips the test before its test body executes.

When credentials are available, the execution flow is:

1. The test creates `LoginPage(page, app_url)` and navigates to the application.
2. `LoginPage.login()` fills the username and password fields and clicks the Login button.
3. The test verifies the authenticated page title using Playwright's `expect` assertions.
4. The test creates `CalendarPage(page)`.
5. `CalendarPage` uses a `FrameLocator` to access controls inside `iframe[name="cal"]`.
6. The test checks Calendar controls and date information or performs a view/date action and verifies the resulting UI state.

Patient Finder tests follow the same login process and then use `PatientSearchPage`.

The Patient Search page object waits for the Calendar frame, expands navigation when required, opens Finder, and accesses the search fields and controls inside `iframe[name="fin"]`.

The unauthenticated tests in `tests/ui/test_login.py` do not request `demo_credentials`. They can therefore verify empty and invalid login behavior without configured demo credentials.

## 4. API Test Execution

API tests use the shared API client fixtures.

The execution flow is:

1. `OpenEMRApiClient` combines the application URL with the `/apis/default/fhir` endpoint.
2. Methods such as `get_fhir_metadata()`, `head_fhir_metadata()`, and `get_fhir_resource()` make Requests calls using a configured timeout and FHIR JSON Accept header.
3. If an API token is configured, the client adds a Bearer authorization header.
4. The client does not obtain, refresh, or manage OAuth tokens.
5. `test_fhir_metadata.py` validates the public FHIR CapabilityStatement and checks that protected read/search requests without credentials return HTTP 401.
6. `test_fhir_resources.py` contains protected, read-only resource tests. Positive search and read tests require an authorized token and configured synthetic resource IDs.
7. Tests with missing prerequisites are skipped rather than treated as successful.
8. The API fixture closes the Requests session after execution.

The API client exposes GET and HEAD operations only. No POST, PUT, PATCH, or DELETE requests are sent to the public demo.

## 5. Assertions and Failure Handling

UI and API tests use different assertion methods.

**UI assertions**

Playwright's web-first `expect` assertions verify conditions such as:

- Element visibility.
- Page title.
- Expected text.
- UI state after an interaction.

**API assertions**

API tests validate:

- HTTP status codes.
- Response headers and content type.
- Response time against the configured target.
- JSON response structure.
- FHIR resource and CapabilityStatement details.

After a test finishes, Pytest invokes the `pytest_runtest_makereport` hook defined in `conftest.py`.

When a test fails and an open browser page is available, the hook attempts to capture a full-page screenshot.

Before saving the screenshot, it masks iframes, form controls, tables, grids, and dialogs. Screenshots are stored under `screenshots/`.

If screenshot capture fails, the hook reports the exception type without replacing the original test result.

API tests that do not have an open browser page do not generate screenshots.

## 6. HTML Report

The `pytest-html` plugin uses the configuration in `pytest.ini` to generate:

`reports/healthcare_report.html`

The report includes the test execution results, including passed, skipped, and failed tests.

The `--self-contained-html` option generates a standalone HTML report.

Generated reports and screenshots are excluded from Git through `.gitignore`.

GitHub Actions uploads the HTML report as a workflow artifact. Screenshots are not included in the artifact upload.

## 7. Current CI Behavior

The workflow in `.github/workflows/tests.yml` performs the following steps:

1. Checks out the repository.
2. Sets up Python.
3. Installs the dependencies listed in `requirements.txt`.
4. Installs Chromium and its required dependencies.
5. Runs the complete test suite using `python -m pytest`.
6. Uploads the HTML report as a workflow artifact.

The CI workflow runs without optional demo credentials or protected API tokens.

As a result, tests that do not require authentication execute normally, while tests requiring UI credentials or an authorized FHIR API token are reported as skipped.

The report-upload step uses `if: always()`, allowing the workflow to upload the HTML report even when the test step fails, provided the report was generated.

For project details and actual test results, see:

- [README](../README.md)
- [API Coverage](api_coverage.md)
