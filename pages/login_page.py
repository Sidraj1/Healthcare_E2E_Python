from playwright.sync_api import Page, Locator


class LoginPage:
    """Page Object for the OpenEMR login page."""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

        # Locators verified using Playwright MCP
        self.username: Locator = page.get_by_label("Username")
        self.password: Locator = page.get_by_label("Password")
        self.login_button: Locator = page.get_by_role(
            "button", name="Login", exact=True
        )

    def navigate(self):
        """Open the OpenEMR application."""
        self.page.goto(self.base_url)

    def enter_username(self, username: str):
        self.username.fill(username)

    def enter_password(self, password: str):
        self.password.fill(password)

    def click_login(self):
        self.login_button.click()

    def login(self, username: str, password: str):
        """Enter credentials and submit the login form."""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def get_error_message(self) -> Locator:
        return self.page.get_by_text(
            "Invalid username or password", exact=True
        )
