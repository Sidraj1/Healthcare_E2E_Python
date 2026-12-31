from playwright.sync_api import expect
from pages.login_page import LoginPage


def test_invalid_login(openemr_page, app_url):
    login_page = LoginPage(openemr_page, app_url)
    login_page.navigate()

    login_page.login("invalid_test_user", "WrongPassword123!")

    expect(login_page.get_error_message()).to_be_visible(timeout=10000)


def test_empty_login(openemr_page, app_url):
    login_page = LoginPage(openemr_page, app_url)
    login_page.navigate()

    login_page.click_login()

    expect(login_page.get_error_message()).to_be_visible(timeout=10000)