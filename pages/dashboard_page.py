"""
===============================================================================
DASHBOARD_PAGE.PY — ZEN PORTAL DASHBOARD PAGE OBJECT (PLAYWRIGHT)
===============================================================================
"""

from playwright.sync_api import TimeoutError as PlaywrightTimeout

from pages.base_page import BasePage
from utils.config_reader import Config


# ============================================================
# READ CONFIG VALUES
# ============================================================

config = Config()

# Small wait used for dropdown animation
DROPDOWN_WAIT = config.get_int("DEFAULT", "dropdown_wait")


class DashboardPage(BasePage):
    """
    Page Object Model for Zen Portal Dashboard Page.
    """

    # ============================================================
    # XPATH LOCATORS
    # ============================================================

    # Dashboard heading
    DASHBOARD_TEXT = "//p[contains(text(),'Dashboard')]"

    # Welcome message
    WELCOME_TEXT = "//p[contains(text(),'Welcome')]"

    # Profile dropdown
    PROFILE_DROPDOWN = "//p[contains(@class,'avatar-profile-name')]"

    # Logout button
    LOGOUT_BUTTON = "//div[contains(text(),'Log out')]"

    # New launch popup
    NEW_LAUNCH_POPUP = "//div[@class='mobile-app-promotion-main-div']"

    # Close popup button
    CLOSE_POPUP_BUTTON = "//button[@aria-label='Close popup']"

    # ============================================================
    # CONSTRUCTOR
    # ============================================================

    def __init__(self, page):
        """
        Initialize dashboard page.
        """
        super().__init__(page)

    # ============================================================
    # DASHBOARD VALIDATION METHODS
    # ============================================================

    def is_logged_in(self) -> bool:
        """
        Check whether the user is successfully logged in.

        Returns:
            True  -> Login successful
            False -> Login failed
        """

        try:
            # Check current URL
            current_url = self.get_current_url()

            # URL should NOT contain login
            url_valid = "login" not in current_url

            # Dashboard text should be visible
            dashboard_visible = self.is_element_visible(
                self.DASHBOARD_TEXT
            )

            # Welcome message should be visible
            welcome_visible = self.is_element_visible(
                self.WELCOME_TEXT
            )

            # Final result
            login_success = (
                url_valid and
                dashboard_visible and
                welcome_visible
            )

            self.log.info(
                f"Login Status: {login_success}"
            )

            return login_success

        except PlaywrightTimeout:
            self.log.warning(
                "Dashboard validation timed out."
            )
            return False

    def is_on_dashboard(self) -> bool:
        """
        Check whether current page is dashboard page.
        """

        current_url = self.get_current_url()

        return "dashboard" in current_url

    # ============================================================
    # POPUP METHODS
    # ============================================================

    def is_new_launch_alert_popup_displayed(self) -> bool:
        """
        Check whether popup is visible.
        """

        self.log.info(
            "Checking if new launch popup is displayed."
        )

        return self.is_element_visible(
            self.NEW_LAUNCH_POPUP
        )

    def close_new_launch_alert_popup(self) -> None:
        """
        Close the popup window.
        """

        self.log.info(
            "Closing new launch popup."
        )

        self.click(self.CLOSE_POPUP_BUTTON)

    # ============================================================
    # LOGOUT METHODS
    # ============================================================

    def click_profile_dropdown(self) -> None:
        """
        Click profile dropdown menu.
        """

        self.log.info(
            "Clicking profile dropdown."
        )

        self.click(self.PROFILE_DROPDOWN)

    def click_logout(self) -> None:
        """
        Click logout button.

        Steps:
        1. Open profile dropdown
        2. Wait for dropdown animation
        3. Click logout button
        """

        self.log.info(
            "Opening profile dropdown."
        )

        # Open dropdown
        self.click_profile_dropdown()

        # Wait for dropdown animation
        self.page.wait_for_timeout(DROPDOWN_WAIT)

        self.log.info(
            "Clicking logout button."
        )

        # Click logout
        self.click(self.LOGOUT_BUTTON)

    def logout(self) -> None:
        """
        Complete logout flow.
        """

        self.log.info(
            "Starting logout process."
        )

        # Click logout
        self.click_logout()

        # Wait until redirected to login page
        self.wait_for_url_contains("login")

        self.log.info(
            f"Logout successful. Current URL: "
            f"{self.get_current_url()}"
        )

    # ============================================================
    # POST LOGOUT VALIDATION
    # ============================================================

    def is_logged_out(self) -> bool:
        """
        Check whether user is logged out.

        Returns:
            True  -> User logged out
            False -> User still logged in
        """

        current_url = self.get_current_url()

        logout_success = "login" in current_url

        self.log.info(
            f"Logout Status: {logout_success}"
        )

        return logout_success