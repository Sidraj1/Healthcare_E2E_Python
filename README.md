# Healthcare E2E Automation Framework

A Python test framework for practicing safe, maintainable UI and read-only FHIR API automation against the public OpenEMR demo. It demonstrates Pytest, Playwright, the Page Object Model (POM), environment-based configuration, and HTML test reporting.

## Purpose and healthcare context

Electronic health record workflows combine patient lookup, scheduling, and clinical information. This project automates selected navigation and calendar workflows and checks the OpenEMR FHIR API contract. It is an educational portfolio project, not a clinical validation system. Tests do not create or modify patient records. Never use real patient information or commit credentials.

**Application under test:** [OpenEMR alternate demo](https://demo.openemr.io/a/openemr)

## Technology

| Technology | Use |
|---|---|
| Python | Test and framework implementation |
| Playwright | Browser automation, accessible locators, iframe interaction, and auto-waiting assertions |
| Pytest | Test discovery, fixtures, parametrization, skip behavior, and execution |
| Page Object Model | Keeps UI locators and actions in page classes, separate from test intent |
| Requests | HTTP client used by the read-only FHIR API client |
| FHIR R4 | Healthcare resource metadata and protected resource API contract |
| python-dotenv | Loads optional local environment configuration |
| pytest-html | Generates a standalone HTML test report |
| Playwright MCP | Assisted read-only browser exploration during development |

## Architecture

```mermaid
flowchart TD
    CMD["pytest command"] --> CFG["pytest.ini"]
    CFG --> FIX["conftest.py fixtures"]
    FIX --> UI["UI tests"]
    FIX --> API["API tests"]
    UI --> POM["LoginPage / CalendarPage / PatientSearchPage"]
    POM --> PW["Playwright browser"]
    PW --> APP["OpenEMR demo"]
    API --> CLIENT["OpenEMRApiClient"]
    CLIENT --> FHIR["OpenEMR FHIR API"]
    UI --> ASSERT["Playwright assertions"]
    API --> ASSERT
    ASSERT --> HOOK["pytest failure hook"]
    HOOK --> SCREEN["Masked failure screenshot when a browser page is available"]
    ASSERT --> REPORT["pytest-html report"]
```

## Project layout

```text
.
├── .github/workflows/tests.yml     # GitHub Actions test and report artifact
├── .env.example                    # Safe template for optional local settings
├── .gitignore                      # Excludes .env and generated/local files
├── conftest.py                     # Shared URL, credential, API, and screenshot fixtures
├── pytest.ini                      # Pytest discovery, options, HTML report path, base URL
├── requirements.txt                # Direct Python dependencies
├── pages/
│   ├── login_page.py               # OpenEMR login locators and actions
│   ├── calendar_page.py            # Calendar iframe controls and actions
│   └── patient_search_page.py      # Finder navigation and search controls
├── tests/
│   ├── api/
│   │   ├── test_fhir_metadata.py   # Public metadata and no-token authorization checks
│   │   └── test_fhir_resources.py  # Token-gated, read-only resource scenarios
│   └── ui/
│       ├── test_application.py     # Application availability/title smoke check
│       ├── test_login.py            # Invalid and empty login validation
│       ├── test_calendar.py         # Authenticated Calendar smoke check
│       ├── test_calendar_views.py   # Calendar views and date navigation
│       └── test_patient_search.py   # Authenticated Patient Finder controls
├── utils/
│   └── openemr_api_client.py       # GET/HEAD-only FHIR API client
└── docs/
    ├── api_coverage.md              # API coverage and observed status
    ├── execution_flow.md            # Test execution lifecycle
    └── interview_guide.md           # Interview preparation notes
```

The package `__init__.py` files mark the page, test, API, and utility directories as Python packages. `test_data/` currently has no checked-in test data.

## Page Object Model

Each page class receives a Playwright `Page` and exposes locators and user actions. For example, `CalendarPage` scopes calendar controls to its iframe, while tests express the expected date or visible view. `LoginPage` owns the username, password, and Login button locators. This keeps selectors reusable without putting assertions into the page objects.

## Test coverage

**UI scenarios**

- Open the application and check that a title is available.
- Check validation for empty and invalid login attempts.
- With configured authorized UI credentials: open Calendar, check Day/Week/Month views and date navigation, and inspect Patient Finder search fields and controls.

**API scenarios**

- Read the FHIR metadata endpoint and validate status, JSON response, response time, CapabilityStatement fields, supported resources, and search declarations.
- Check documented behavior for an unsupported `Accept` value and an undocumented `HEAD` request.
- Verify that searches and reads for Patient, Practitioner, Encounter, and Observation reject requests without a token.
- Token-gated tests are prepared for read-only resource search/read, empty results, a synthetic nonexistent ID, and `_count`. They require an authorized API token and (for resource reads/searches) configured test IDs. They are skipped—not counted as passed—when configuration is absent.

No public-demo write operations are tested.

## Configuration

The default app URL is the alternate OpenEMR demo; `OPENEMR_BASE_URL` can override it. Copy `.env.example` to `.env` for local use. `.env` and `.env.*` are ignored, while `.env.example` remains eligible for source control.

Authenticated UI tests require an authorized `OPENEMR_USERNAME` and `OPENEMR_PASSWORD`. If either is missing, only tests that request the `demo_credentials` fixture are skipped. Invalid configured credentials are submitted normally and should fail the existing login assertions.

Protected API scenarios use an already-issued `OPENEMR_API_TOKEN` and synthetic test resource IDs. This framework does not obtain or refresh API tokens. Do not place tokens, real patient identifiers, or real patient data in Git, test output, or screenshots.

## Install and run

From PowerShell in the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium

# All tests
python -m pytest

# Suites independently
python -m pytest tests\api\
python -m pytest tests\ui\
```

The public demo must be reachable for live UI/API checks. In CI, no optional credentials are supplied, so authenticated UI and protected API scenarios skip; unauthenticated checks still run.

## Reports and failure screenshots

`pytest.ini` enables `pytest-html` and writes a self-contained report to `reports/healthcare_report.html`. The report is generated locally and by GitHub Actions; CI uploads only that HTML report as an artifact. Generated reports and screenshots are ignored by Git.

`conftest.py` captures a full-page screenshot when a test report fails and a browser page is available. It masks iframes, form controls, tables, grids, and dialogs. Masking reduces exposure but is not a substitute for reviewing artifacts before sharing them. The CI workflow does not upload screenshots.

## GitHub Actions

`.github/workflows/tests.yml` runs the full Pytest suite on pushes, pull requests, or manual dispatch, installs Chromium, and uploads the HTML report even if tests fail. It does not require optional UI credentials or an API token.

## Latest verified results

Latest local full-suite run: **15 passed, 25 skipped, 0 failed, 0 errors** (40 collected). The 25 skips are credential/token-gated scenarios; they are untested, not passes. An existing pytest-playwright deprecation warning for its session-scoped `base_url` fixture remains.

See [API coverage](docs/api_coverage.md), [execution flow](docs/execution_flow.md), and the [interview guide](docs/interview_guide.md) for details.
