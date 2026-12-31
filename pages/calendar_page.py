from playwright.sync_api import Page, Locator, FrameLocator, expect


class CalendarPage:
    """Page Object for the authenticated OpenEMR Calendar."""

    def __init__(self, page: Page):
        self.page = page

        self.calendar_menu: Locator = page.get_by_role(
            "navigation"
        ).locator(
            "#mainMenu .appMenu > div:has(> .menuLabel:text-is('Calendar'))"
        )

        self.calendar: FrameLocator = page.frame_locator(
            'iframe[name="cal"]'
        )

        self.day_view: Locator = self.calendar.locator("#dayview")
        self.week_view: Locator = self.calendar.locator("#weekview")    
        self.month_view: Locator = self.calendar.locator("#monthview")
        

        self.previous_day = self.calendar.locator("#prevday")
        self.next_day = self.calendar.locator("#nextday")
        self.current_date = self.calendar.locator("#dateNAV")

    def get_current_date(self) -> str:
        return self.current_date.inner_text()

    def open_day_view(self):
        self.day_view.click()

    def open_week_view(self):
        self.week_view.click()

    def open_month_view(self):
        self.month_view.click()

    def go_to_next_day(self):
        self.next_day.click()

    def go_to_previous_day(self):
        self.previous_day.click()

    def verify_view_controls(self):
        return (
            self.day_view.is_visible()
            and self.week_view.is_visible()
            and self.month_view.is_visible()
        )