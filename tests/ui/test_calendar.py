from playwright.sync_api import expect
from pages.login_page import LoginPage
from pages.calendar_page import CalendarPage


def test_authenticated_user_can_view_calendar(
    openemr_page, app_url, demo_credentials
):
    login_page = LoginPage(openemr_page, app_url)
    login_page.navigate()

    login_page.login(*demo_credentials)

    expect(openemr_page).to_have_title("OpenEMR", timeout=15000)

    calendar_page = CalendarPage(openemr_page)

    expect(calendar_page.current_date).to_be_visible(timeout=15000)

    assert calendar_page.verify_view_controls(), (
        "Day, Week and Month controls should be visible"
    )

    print("Calendar date:", calendar_page.get_current_date())
