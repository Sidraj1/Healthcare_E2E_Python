# Healthcare E2E Automation Framework

A Python automation framework for practicing UI and read-only FHIR API testing against the public OpenEMR demo. It demonstrates Pytest, Playwright, the Page Object Model (POM), environment-based configuration, and HTML test reporting.

**Application under test:** [OpenEMR Demo](https://demo.openemr.io/a/openemr)

## Purpose and healthcare context

Electronic health record (EHR) systems combine patient lookup, appointment scheduling, and clinical information. This project automates selected application navigation and calendar workflows and checks the OpenEMR FHIR API contract.

This is an educational portfolio project, not a clinical validation system. Tests do not create or modify patient records. Never use real patient information or commit credentials.

## Technology

| Technology | Use |
|---|---|
| Python | Test and framework implementation |
| Playwright | Browser automation, accessible locators, iframe interaction, and auto-waiting |
| Pytest | Test discovery, fixtures, parametrization, and execution |
| Page Object Model | Separates page locators and actions from test scenarios |
| Requests | HTTP client for FHIR API checks |
| FHIR R4 | Healthcare resource metadata and protected resource API scenarios |
| python-dotenv | Loads optional local environment settings |
| pytest-html | Generates an HTML test report |
| Playwright MCP | Assisted read-only browser exploration during development |

## Architecture

```mermaid
flowchart TD
    CMD["pytest command"] --> CFG["pytest.ini"]
    CFG --> FIX["conftest.py fixtures"]
    FIX --> UI["UI tests"]
    FIX --> API["API tests"]
    UI --> POM["Page Object Model"]
    POM --> PW["Playwright browser"]
    PW --> APP["OpenEMR demo"]
    API --> CLIENT["OpenEMRApiClient"]
    CLIENT --> FHIR["OpenEMR FHIR API"]
    UI --> ASSERT["Test assertions"]
    API --> ASSERT
    ASSERT --> HOOK["pytest failure hook"]
    HOOK --> SCREEN["Masked failure screenshot"]
    ASSERT --> REPORT["pytest-html report"]
```

## Project structure

```text
.
├── .github/
│   └── workflows/
│       └── tests.yml
├── .env.example
├── .gitignore
├── conftest.py
├── pytest.ini
├── requirements.txt
├── pages/
│   ├── login_page.py
│   ├── calendar_page.py
│   └── patient_search_page.py
├── tests/
│   ├── api/
│   │   ├── test_fhir_metadata.py
│   │   └── test_fhir_resources.py
│   └── ui/
│       ├── test_application.py
│       ├── test_login.py
│       ├── test_calendar.py
│       ├── test_calendar_views.py
│       └── test_patient_search.py
├── utils/
│   └── openemr_api_client.py
└── docs/
    ├── api_coverage.md
    ├── execution_flow.md
    └── interview_guide.md
```

The `__init__.py` files mark the page, test, API, and utility directories as Python packages. `test_data/` currently has no checked-in test data.

## Page Object Model

Each page class receives a Playwright `Page` object and provides locators and user actions.

For example, `CalendarPage` scopes calendar controls to its iframe, while `LoginPage` manages the username, password, and Login button locators.

The tests contain the scenario and expected outcomes, while page objects handle reusable UI interactions.

## Test coverage

### UI scenarios

- Open the OpenEMR application and check that a page title is available.
- Validate empty and invalid login attempts.
- With authorized UI credentials, open Calendar and check Day, Week, and Month views and date navigation.
- With authorized UI credentials, inspect Patient Finder search fields and filter controls.

### API scenarios

- Read the FHIR metadata endpoint and validate the response status, JSON response, response time, CapabilityStatement fields, supported resources, and search declarations.
- Check behavior for an unsupported `Accept` value and an unsupported `HEAD` request.
- Verify that Patient, Practitioner, Encounter, and Observation resource searches and reads reject requests without a token.
- Prepare token-gated tests for read-only resource search and read, empty results, a synthetic nonexistent ID, and `_count` pagination.

Protected resource scenarios require an authorized API token and, where applicable, configured test resource IDs. They are skipped when the required configuration is absent. Skipped tests are not counted as passed.

No public-demo write operations are tested.

## Configuration

The default application URL is the alternate OpenEMR demo. `OPENEMR_BASE_URL` can override it.

For local configuration, copy `.env.example` to `.env`.

Authenticated UI tests require:

- `OPENEMR_USERNAME`
- `OPENEMR_PASSWORD`

If the required credentials are missing, tests that request the `demo_credentials` fixture are skipped.

Protected API scenarios require:

- `OPENEMR_API_TOKEN`
- Synthetic test resource IDs where applicable

The framework uses an already-issued API token. It does not obtain or refresh OAuth tokens.

Do not commit credentials, tokens, real patient identifiers, or real patient data. The `.env` file and generated local files are excluded through `.gitignore`.

## Installation and execution

From PowerShell in the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python -m playwright install chromium

# Run the complete suite
python -m pytest

# Run API tests
python -m pytest tests/api/

# Run UI tests
python -m pytest tests/ui/
```

The public demo must be reachable for live UI and API checks.

## Reports and failure screenshots

The project uses `pytest-html` to generate a self-contained HTML report at:

```text
reports/healthcare_report.html
```

A Pytest hook captures a full-page screenshot when a test fails and a browser page is available. It masks iframes, form controls, tables, grids, and dialogs.

Masking reduces exposure but does not guarantee that sensitive information is removed. Review artifacts before sharing them.

Generated reports and screenshots are excluded from Git. GitHub Actions uploads the HTML report as a workflow artifact; it does not upload failure screenshots.

## GitHub Actions

The workflow is configured in `.github/workflows/tests.yml`.

It:

- Runs on pushes, pull requests, and manual dispatch.
- Uses Python 3.12 on an Ubuntu runner.
- Installs project dependencies and Chromium.
- Runs the complete Pytest suite.
- Uploads the HTML report even when tests fail.

No optional UI credentials or API tokens are supplied in the public CI workflow. Therefore, authenticated UI and protected API scenarios are skipped in that environment.

[View GitHub Actions runs](https://github.com/Sidraj1/Healthcare_E2E_Python/actions)

## Latest verified test results

| Execution | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Local full-suite run | 15 | 25 | 0 |
| GitHub Actions run | 15 | 25 | 0 |

**Total collected:** 40 tests.

The skipped scenarios require authorized credentials or API configuration and have not been validated as successful.

One third-party `pytest-playwright` deprecation warning remains for its session-scoped `base_url` fixture. It does not cause the current test suite to fail.

## Additional documentation

- [API coverage](docs/api_coverage.md)
- [Execution flow](docs/execution_flow.md)
- [Interview guide](docs/interview_guide.md)
