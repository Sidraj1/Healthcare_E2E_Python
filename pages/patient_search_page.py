
from playwright.sync_api import Page, Locator, FrameLocator


class PatientSearchPage:
    """Page Object for the OpenEMR Patient Finder."""

    def __init__(self, page: Page):
        self.page = page

        # Main navigation
        self.finder_menu: Locator = page.get_by_role(
            "navigation"
        ).locator(
            "#mainMenu .appMenu > div:has(> .menuLabel:text-is('Finder'))"
        )
        self.navigation_toggle: Locator = page.get_by_role(
            "button", name="Toggle navigation", exact=True
        )

        # Patient Finder iframe
        self.finder: FrameLocator = page.frame_locator(
            'iframe[name="fin"]'
        )

        # Search fields
        self.search_all = self.finder.get_by_role(
            "searchbox", name="Search:", exact=True
        )

        self.search_name = self.finder.get_by_role(
            "textbox", name="Search by Name", exact=True
        )

        self.search_phone = self.finder.get_by_role(
            "textbox", name="Search by Home Phone", exact=True
        )

        self.search_ssn = self.finder.get_by_role(
            "textbox", name="Search by SSN", exact=True
        )

        self.search_dob = self.finder.get_by_role(
            "textbox", name="Search by Date of Birth", exact=True
        )

        self.search_external_id = self.finder.get_by_role(
            "textbox", name="Search by External ID", exact=True
        )

        # Filter controls
        self.filter_button = self.finder.get_by_role(
            "button", name="Filter", exact=True
        )

        self.choose_search_button = self.finder.get_by_role(
            "button", name="Choose what to search", exact=True
        )

        # Search mode dropdown
        self.search_mode_menu = self.finder.locator(
            '.dropdown-menu[aria-labelledby="finder-search-mode"]'
        )

        # Dropdown options
        self.search_options = {
            "Search All": self.search_mode_menu.get_by_role(
                "button", name="Search All", exact=True
            ),
            "Search Name": self.search_mode_menu.get_by_role(
                "button", name="Search Name", exact=True
            ),
            "Search Date of Birth": self.search_mode_menu.get_by_role(
                "button", name="Search Date of Birth", exact=True
            ),
            "Search Phone": self.search_mode_menu.get_by_role(
                "button", name="Search Phone", exact=True
            ),
            "Search Address": self.search_mode_menu.get_by_role(
                "button", name="Search Address", exact=True
            ),
            "Search ZIP": self.search_mode_menu.get_by_role(
                "button", name="Search ZIP", exact=True
            ),
            "Search Email": self.search_mode_menu.get_by_role(
                "button", name="Search Email", exact=True
            ),
            "Search External ID": self.search_mode_menu.get_by_role(
                "button", name="Search External ID", exact=True
            ),
            "Search SSN (Last 4)": self.search_mode_menu.get_by_role(
                "button", name="Search SSN (Last 4)", exact=True
            ),
        }

    def open_finder(self):
        """Wait for the authenticated dashboard and open Patient Finder."""

        self.page.frame_locator('iframe[name="cal"]').locator(
            "#dateNAV"
        ).wait_for(state="visible", timeout=20000)

        if not self.finder_menu.is_visible():
            self.navigation_toggle.click()

        self.finder_menu.wait_for(state="visible", timeout=10000)
        self.finder_menu.click()

    def verify_search_fields(self) -> bool:
        """Verify that all patient search fields are visible."""

        fields = [
            self.search_all,
            self.search_name,
            self.search_phone,
            self.search_ssn,
            self.search_dob,
            self.search_external_id,
        ]

        return all(field.is_visible() for field in fields)

    def open_search_options(self):
        """Open the search mode dropdown."""
        self.choose_search_button.click()

    def close_search_options(self):
        """Close the dropdown using Escape."""
        self.page.keyboard.press("Escape")
