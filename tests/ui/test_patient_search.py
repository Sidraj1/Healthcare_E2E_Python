from playwright.sync_api import expect
from pages.login_page import LoginPage
from pages.patient_search_page import PatientSearchPage


def test_patient_finder_search_fields_are_visible(
    openemr_page, app_url, demo_credentials
):
    # Login
    login_page = LoginPage(openemr_page, app_url)
    login_page.navigate()
    login_page.login(*demo_credentials)

    # Wait for authenticated dashboard
    expect(openemr_page).to_have_title("OpenEMR", timeout=15000)

    # Open Patient Finder
    patient_search = PatientSearchPage(openemr_page)
    patient_search.open_finder()

    # Verify all search fields
    expect(patient_search.search_all).to_be_visible(timeout=15000)
    expect(patient_search.search_name).to_be_visible()
    expect(patient_search.search_phone).to_be_visible()
    expect(patient_search.search_ssn).to_be_visible()
    expect(patient_search.search_dob).to_be_visible()
    expect(patient_search.search_external_id).to_be_visible()

    assert patient_search.verify_search_fields()

    print("Patient Finder search fields are visible.")

def test_patient_finder_filter_controls_are_visible(
    openemr_page, app_url, demo_credentials
):
    login_page = LoginPage(openemr_page, app_url)
    login_page.navigate()
    login_page.login(*demo_credentials)

    expect(openemr_page).to_have_title("OpenEMR", timeout=15000)

    patient_search = PatientSearchPage(openemr_page)
    patient_search.open_finder()

    expect(patient_search.filter_button).to_be_visible(timeout=15000)
    expect(patient_search.choose_search_button).to_be_visible()

    expect(patient_search.filter_button).to_be_enabled()
    expect(patient_search.choose_search_button).to_be_enabled()

    print("Patient Finder filter controls are visible and enabled.")

def test_patient_finder_search_options_dropdown(
    openemr_page, app_url, demo_credentials
):
    login_page = LoginPage(openemr_page, app_url)
    login_page.navigate()
    login_page.login(*demo_credentials)

    expect(openemr_page).to_have_title("OpenEMR", timeout=15000)

    patient_search = PatientSearchPage(openemr_page)
    patient_search.open_finder()

    # Open dropdown
    patient_search.open_search_options()

    expect(patient_search.search_mode_menu).to_be_visible()

    # Verify all nine search options
    for name, locator in patient_search.search_options.items():
        expect(locator).to_be_visible(timeout=10000)
        print(f"Verified dropdown option: {name}")

    # Close dropdown without selecting an option
    patient_search.close_search_options()

    expect(patient_search.search_mode_menu).to_be_hidden()

    print("Search mode dropdown closed successfully.")