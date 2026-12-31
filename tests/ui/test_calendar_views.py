
from playwright.sync_api import expect
from pages.login_page import LoginPage
from pages.calendar_page import CalendarPage


def login_and_open_calendar(page, app_url, demo_credentials):
    login_page = LoginPage(page, app_url)
    login_page.navigate()
    login_page.login(*demo_credentials)

    expect(page).to_have_title("OpenEMR", timeout=15000)

    return CalendarPage(page)


def test_calendar_day_view(openemr_page, app_url, demo_credentials):
    calendar = login_and_open_calendar(
        openemr_page, app_url, demo_credentials
    )

    calendar.open_day_view()

    expect(calendar.current_date).to_contain_text("Wednesday")
    expect(calendar.current_date).to_contain_text("December 30, 2026")





def test_calendar_week_view(openemr_page, app_url, demo_credentials):
    calendar = login_and_open_calendar(
        openemr_page, app_url, demo_credentials
    )

    calendar.open_week_view()

    # Verify that the weekly schedule is displayed
    expect(
        calendar.calendar.get_by_role("link", name="Week", exact=True)
    ).to_be_visible(timeout=10000)

    expect(
        calendar.calendar.get_by_text("Billy Smith", exact=True)
    ).to_be_visible(timeout=10000)

    print("Week view schedule is visible.")





def test_calendar_month_view(openemr_page, app_url, demo_credentials):
    calendar = login_and_open_calendar(
        openemr_page, app_url, demo_credentials
    )

    calendar.open_month_view()

    month_header = calendar.calendar.locator(
        "td.tdMonthName-small[colspan='5']"
    )

    expect(month_header).to_contain_text(
        "December 2026",
        timeout=10000
    )

    print("Month view is displaying December 2026.")


def test_calendar_next_and_previous_day(
    openemr_page, app_url, demo_credentials
):
    calendar = login_and_open_calendar(
        openemr_page, app_url, demo_credentials
    )

    calendar.open_day_view()

    calendar.go_to_next_day()

    expect(calendar.current_date).to_contain_text(
        "Thursday, December 31, 2026"
    )

    calendar.go_to_previous_day()

    expect(calendar.current_date).to_contain_text(
        "Wednesday, December 30, 2026"
    )
