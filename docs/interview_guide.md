# Interview Guide: Healthcare E2E Automation Framework

This guide explains the implementation of the OpenEMR healthcare automation project. Test results are reported honestly: skipped authenticated tests are not counted as passed.

## 1. 30-Second Introduction

I built a Python automation framework for the OpenEMR demo using Pytest and Playwright. It covers browser-based UI testing and read-only FHIR API checks.

I used the Page Object Model for the Login, Calendar, and Patient Finder workflows. For API testing, I created a reusable Requests-based client. Pytest fixtures handle common setup, optional credentials, and API clients.

The framework also generates an HTML report and attempts to capture masked screenshots when UI tests fail. GitHub Actions runs the test suite automatically. The public demo is used for read-only testing, and scenarios requiring authorized credentials are skipped when those credentials are unavailable.

## 2. Two-Minute Project Explanation

The project is an end-to-end automation framework for an electronic health record application.

On the UI side, I used Playwright with Python and Pytest. The tests cover application loading, login validation, Calendar, and Patient Finder workflows. I created separate page objects to keep locators and actions organized. Since Calendar and Finder are displayed inside iframes, I used Playwright FrameLocator to interact with their controls.

On the API side, I created an `OpenEMRApiClient` using the Requests library. It sends read-only GET and HEAD requests to the FHIR API. The tests validate the public FHIR CapabilityStatement and check that protected resource requests return HTTP 401 when no authorization token is supplied.

I also implemented positive FHIR resource search and read tests. These require an already-authorized token and synthetic resource IDs, so they are skipped when the required configuration is unavailable.

The common fixtures are maintained in `conftest.py`. The `pytest.ini` file configures test discovery and HTML reporting. GitHub Actions installs the dependencies and Chromium, executes the suite, and uploads the report.

The latest full run collected 40 test cases: 15 passed, 25 skipped, and 0 failed. The skipped tests require additional authorized credentials and are not counted as successful executions.

## 3. Five-Minute Framework Explanation

### Purpose and Scope

This is a portfolio project built against the public OpenEMR alternate demo.

The framework covers:

- Application loading and page title validation.
- Empty and invalid login validation.
- Authenticated Calendar and Patient Finder workflows.
- FHIR metadata and CapabilityStatement validation.
- Authorization checks for protected FHIR resources.
- Optional authorized FHIR read and search scenarios.

The public demo is used for read-only testing. No patient records are created, updated, or deleted.

### Architecture and Execution

Pytest discovers tests under `tests/ui/` and `tests/api/`.

The framework uses:

- `pytest.ini` for test configuration and reporting.
- `conftest.py` for shared fixtures and failure handling.
- Page objects for UI interactions.
- `OpenEMRApiClient` for FHIR API requests.
- Playwright assertions for UI validation.
- Requests response assertions for API validation.

After execution, Pytest generates an HTML report. When a browser test fails and a page is available, the reporting hook attempts to capture a masked screenshot.

### UI Design

The UI framework has three main page objects:

- `LoginPage`: Handles username, password, and login actions.
- `CalendarPage`: Handles Calendar controls inside `iframe[name="cal"]`.
- `PatientSearchPage`: Handles Finder navigation and search controls inside `iframe[name="fin"]`.

The tests use accessible locators such as `get_by_label` and `get_by_role`, along with verified CSS selectors where needed.

Authenticated tests request the `demo_credentials` fixture. If credentials are missing, Pytest skips those tests. If credentials are present but invalid, the tests execute and their assertions can fail.

### API Design

`OpenEMRApiClient` builds the FHIR base URL from the configured application URL.

It supports read-only GET and HEAD requests and optionally adds an already-issued Bearer token.

The API tests cover:

- FHIR metadata availability.
- CapabilityStatement fields and resource declarations.
- Response status and content type.
- Authorization behavior without a token.
- Optional protected resource searches and reads.

The positive resource tests also require configured synthetic resource IDs. They remain unverified until executed with authorized configuration.

### Safety and Reporting

The project uses `.env.example` to document configuration variables without exposing credentials.

The `.gitignore` file excludes `.env`, virtual environments, caches, screenshots, and generated reports.

The screenshot hook masks common data-entry and result containers before capturing a failed UI test. Masking is not a guarantee that every sensitive value will be hidden, so artifacts should always be reviewed before sharing.

### CI

The GitHub Actions workflow runs on push, pull request, and manual dispatch.

It installs Python dependencies and Chromium, runs `python -m pytest`, and uploads the HTML report as a workflow artifact.

The workflow does not require optional demo credentials. Tests requiring those credentials are reported as skipped.

## 4. Important Project Files

| File | Responsibility |
|---|---|
| `conftest.py` | Loads environment variables, defines shared fixtures, and captures masked screenshots after failures |
| `pytest.ini` | Configures test discovery, execution options, base URL, and HTML reporting |
| `requirements.txt` | Lists project dependencies |
| `.env.example` | Documents optional environment variables |
| `.gitignore` | Excludes credentials and generated files |
| `pages/login_page.py` | Login page locators and actions |
| `pages/calendar_page.py` | Calendar iframe locators and actions |
| `pages/patient_search_page.py` | Finder navigation, iframe locators, and search controls |
| `tests/ui/test_application.py` | Application loading and title checks |
| `tests/ui/test_login.py` | Invalid and empty login tests |
| `tests/ui/test_calendar.py` | Calendar smoke test |
| `tests/ui/test_calendar_views.py` | Calendar view and date navigation tests |
| `tests/ui/test_patient_search.py` | Finder controls and dropdown tests |
| `tests/api/test_fhir_metadata.py` | Metadata validation and unauthenticated authorization checks |
| `tests/api/test_fhir_resources.py` | Optional authorized, read-only FHIR tests |
| `utils/openemr_api_client.py` | Reusable FHIR API client |
| `docs/api_coverage.md` | API endpoints and verified coverage results |
| `docs/execution_flow.md` | Test execution and reporting flow |
| `.github/workflows/tests.yml` | GitHub Actions workflow |
| `.vscode/mcp.json` | Playwright MCP configuration for VS Code |

## 5. UI Automation: Step by Step

1. Pytest discovers a test under `tests/ui/`.
2. The test requests `openemr_page`.
3. The Playwright plugin creates the browser page.
4. The fixture navigates to the configured application URL.
5. An authenticated test requests `demo_credentials`.
6. The test creates the required page object and performs the login.
7. Playwright assertions verify the expected title or UI state.
8. Calendar or Finder page objects interact with their respective iframes.
9. If the test fails and a browser page is available, the reporting hook attempts a masked screenshot.

The invalid login tests use synthetic invalid values to verify error handling. They do not use real account credentials.

## 6. API Automation: Step by Step

1. Pytest requests `fhir_api_client` or `unauthenticated_fhir_api_client`.
2. The fixture creates an `OpenEMRApiClient`.
3. The client builds the FHIR endpoint URL.
4. It sets the FHIR JSON Accept header and request timeout.
5. If configured, it adds the Bearer token to the request.
6. The API test calls the relevant GET or HEAD method.
7. Assertions validate the response status, headers, timing, or JSON structure.
8. The fixture closes the Requests session.

The framework does not obtain or refresh OAuth tokens. It accepts an already-issued token through `OPENEMR_API_TOKEN`.

No API write operations are performed.

## 7. Pytest Fixtures

- `app_url`: Session-scoped fixture that reads `OPENEMR_BASE_URL` or uses the alternate demo URL.
- `openemr_page`: Function-scoped fixture that uses Playwright's `page` fixture and navigates to the application.
- `demo_credentials`: Session-scoped fixture that returns the configured username and password or skips tests when either is missing.
- `fhir_api_client`: Creates an API client with an optional Bearer token and closes its Requests session after the test.
- `unauthenticated_fhir_api_client`: Creates an API client without a token and closes its session after the test.
- `pytest_runtest_makereport`: A Pytest hook, not a fixture. It checks test results and attempts screenshot capture when a test fails.

## 8. Page Object Model

The Page Object Model keeps UI locators and page-specific actions in separate classes.

The test functions focus on the workflow and expected results, while page objects handle how controls are located and operated.

For example, `LoginPage` handles login actions, while `CalendarPage` manages Calendar interactions.

This makes the framework easier to maintain when UI locators or workflows change.

## 9. Locators and Assertions

The framework uses accessible Playwright locators such as:

- `get_by_label`
- `get_by_role`

Verified CSS selectors are also used for controls where accessible locators are not suitable.

FrameLocator is used to interact with Calendar and Finder iframes.

Playwright's web-first `expect` assertions wait for the expected condition instead of relying on fixed `sleep` statements.

## 10. MCP-Assisted Development

Playwright MCP was used during development to explore the OpenEMR demo and inspect its navigation, visible controls, iframe structure, and API documentation.

This helped verify UI behavior and selectors before implementing them in page objects and tests.

The generated and assisted code was reviewed and adjusted as part of framework development. MCP-assisted exploration was read-only and did not modify patient records.

## 11. Environment Variables

The framework uses `python-dotenv` to load values from a local `.env` file.

Important variables include:

- `OPENEMR_BASE_URL`
- `OPENEMR_USERNAME`
- `OPENEMR_PASSWORD`
- `OPENEMR_API_TOKEN`
- `OPENEMR_FHIR_TEST_PATIENT_ID`
- `OPENEMR_FHIR_TEST_PRACTITIONER_ID`
- `OPENEMR_FHIR_TEST_ENCOUNTER_ID`
- `OPENEMR_FHIR_TEST_OBSERVATION_ID`

The `.env.example` file contains placeholder variable names. Actual credentials and tokens should remain in the local ignored `.env` file or an approved CI secret store.

## 12. Screenshots and Reports

The `pytest-html` plugin generates a standalone report at:

`reports/healthcare_report.html`

The failure hook in `conftest.py` attempts to capture a full-page screenshot when a browser test fails.

It masks common form controls, iframes, tables, grids, and dialogs before saving the screenshot under `screenshots/`.

Generated reports and screenshots are excluded from Git. GitHub Actions uploads the HTML report but not screenshots.

Artifacts should be reviewed before being shared.

## 13. Git and GitHub

The project is maintained in a public GitHub repository:

https://github.com/Sidraj1/Healthcare_E2E_Python

The repository includes the automation framework, documentation, and GitHub Actions workflow.

The workflow executes the test suite on push, pull request, or manual dispatch. Generated reports, screenshots, local environments, and credentials are excluded from source control.

## 14. Common Interview Questions

**Why did you use Pytest?**

Pytest provides test discovery, fixtures, parametrization, and plugin support. It integrates well with Playwright and pytest-html.

**Why use the Page Object Model?**

It keeps UI locators and actions separate from test logic. This improves readability and makes maintenance easier.

**How do you handle iframes?**

I use Playwright's `FrameLocator` to locate and interact with elements inside the Calendar and Finder frames.

**How do you avoid flaky fixed waits?**

I use Playwright locators and web-first `expect` assertions, which wait for the required condition instead of using hardcoded sleeps.

**How do you handle optional credentials?**

Authenticated tests request the credential fixture. If credentials are missing, Pytest skips those tests. If credentials are present, the tests execute normally.

**How do you test API authorization?**

I use the unauthenticated API client to call protected FHIR endpoints and verify that the server returns HTTP 401.

**Are the protected FHIR resource tests passing?**

They are implemented but skipped in the latest run because an authorized token and synthetic resource IDs were not configured. I report them as untested, not passed.

**How do you protect credentials?**

I keep credentials in environment variables or a local `.env` file, which is excluded from Git. Only placeholder names are maintained in `.env.example`.

**What happens when a UI test fails?**

The Pytest reporting hook attempts to capture a screenshot with common form and data containers masked. The HTML report also records the test result.

**Does the framework modify patient data?**

No. The public demo tests are read-only. API tests use GET and HEAD, and the UI login validation uses invalid synthetic credentials.

**What are the current test results?**

The latest full run collected 40 cases: 15 passed, 25 skipped, and 0 failed. The skipped tests require additional authorized configuration.

**What is the role of GitHub Actions?**

It installs dependencies and Chromium, executes the Pytest suite, and uploads the HTML report as a workflow artifact.

## 15. Challenges and Resolutions

- **OpenEMR uses iframes:** Used named FrameLocator instances for Calendar and Finder.
- **Some navigation controls have ambiguous labels:** Scoped locators to the relevant navigation area and used verified selectors.
- **Demo credentials may not be available:** Added optional credential handling so authenticated tests skip when credentials are missing.
- **FHIR resources require authorization:** Added unauthenticated authorization checks and token-gated positive resource tests.
- **Sensitive information in screenshots:** Added masking for common form and data containers and excluded screenshots from Git.
- **CI should run without secrets:** Configured the workflow to run public and unauthenticated checks while reporting credential-dependent tests as skipped.

For the complete execution sequence, see [execution_flow.md](execution_flow.md).

For endpoint-level results, see [api_coverage.md](api_coverage.md).
