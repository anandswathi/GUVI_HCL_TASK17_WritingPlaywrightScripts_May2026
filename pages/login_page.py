"""
===============================================================================
LOGIN_PAGE.PY — ZEN PORTAL LOGIN PAGE OBJECT (PLAYWRIGHT)
===============================================================================

Page Object Model (POM) class for Zen Portal Login Page
Framework : Playwright + Pytest

URL: https://www.zenclass.in/login/
===============================================================================
"""

# =============================================================================
# IMPORTS
# =============================================================================

# Playwright timeout exception
from playwright.sync_api import TimeoutError as PlaywrightTimeout

# Base page class
from pages.base_page import BasePage

# Config reader
from utils.config_reader import Config


# =============================================================================
# LOGIN PAGE CLASS
# =============================================================================

class LoginPage(BasePage):
    """
    Page Object for Zen Portal Login Page.
    """

    # =========================================================================
    # PAGE URL
    # =========================================================================

    # Read login URL from config.json
    URL = Config().get("URL", "login_url")

    # =========================================================================
    # LOCATORS (XPath Only)
    # =========================================================================

    # Email input field
    EMAIL_FIELD = "//input[@placeholder='Enter your mail']"

    # Password input field
    PASSWORD_FIELD = "//input[@placeholder='Enter your password ']"

    # Sign In button
    SIGNIN_BUTTON = "//button[contains(text(),'Sign in')]"

    # Email error message
    EMAIL_ERROR = (
        "//p[contains(text(),'Incorrect email!') "
        "or contains(text(),'Invalid email!') "
        "or contains(text(),'Email required!')]"
    )

    # Password error message
    PASSWORD_ERROR = (
        "//p[contains(text(),'Incorrect password!') "
        "or contains(text(),'Password required!') "
        "or contains(text(),'Email and password required!')]"
    )

    # =========================================================================
    # CONSTRUCTOR
    # =========================================================================

    def __init__(self, page):
        """
        Constructor

        Args:
            page : Playwright page object
        """

        # Call parent class constructor
        super().__init__(page)

    # =========================================================================
    # PAGE ACTION METHODS
    # =========================================================================

    def open_login_page(self):
        """
        Open login page and wait until page loads completely.
        """

        self.log.info("Opening Zen Portal login page.")

        # Open URL
        self.open(self.URL)

        # Wait until email field becomes visible
        self.wait_for_visible(self.EMAIL_FIELD)

        self.log.info("Login page opened successfully.")

        return self

    def enter_email(self, email):
        """
        Enter email in email field.

        Args:
            email : User email
        """

        self.log.info(f"Entering email: {email}")

        # Type email
        self.type_text(self.EMAIL_FIELD, email)

        return self

    def enter_password(self, password):
        """
        Enter password in password field.

        Args:
            password : User password
        """

        # Do not print password in logs
        self.log.info("Entering password: ******")

        # Type password
        self.type_text(self.PASSWORD_FIELD, password)

        return self

    def click_signin_button(self):
        """
        Click Sign In button.
        """

        self.log.info("Clicking Sign In button.")

        # Click button
        self.click(self.SIGNIN_BUTTON)

    def login(self, email, password):
        """
        Complete login flow.

        Steps:
        1. Enter email
        2. Enter password
        3. Click Sign In

        Args:
            email    : User email
            password : User password
        """

        self.log.info("Starting login process.")

        # Enter email
        self.enter_email(email)

        # Enter password
        self.enter_password(password)

        # Click Sign In
        self.click_signin_button()

        self.log.info("Login form submitted.")

    # =========================================================================
    # EMAIL FIELD VALIDATION METHODS
    # =========================================================================

    def is_email_field_displayed(self):
        """
        Check whether email field is visible.
        """

        self.log.debug("Checking email field visibility.")

        return self.is_element_visible(self.EMAIL_FIELD)

    def is_email_field_enabled(self):
        """
        Check whether email field is enabled.
        """

        self.log.debug("Checking email field enabled state.")

        return self.is_element_enabled(self.EMAIL_FIELD)

    def get_email_field_value(self):
        """
        Get current value from email field.
        """

        return self.get_input_value(self.EMAIL_FIELD)

    # =========================================================================
    # PASSWORD FIELD VALIDATION METHODS
    # =========================================================================

    def is_password_field_displayed(self):
        """
        Check whether password field is visible.
        """

        self.log.debug("Checking password field visibility.")

        return self.is_element_visible(self.PASSWORD_FIELD)

    def is_password_field_enabled(self):
        """
        Check whether password field is enabled.
        """

        self.log.debug("Checking password field enabled state.")

        return self.is_element_enabled(self.PASSWORD_FIELD)

    def get_password_field_value(self):
        """
        Get current value from password field.
        """

        return self.get_input_value(self.PASSWORD_FIELD)

    # =========================================================================
    # SIGN IN BUTTON VALIDATION METHODS
    # =========================================================================

    def is_signin_button_displayed(self):
        """
        Check whether Sign In button is visible.
        """

        self.log.debug("Checking Sign In button visibility.")

        return self.is_element_visible(self.SIGNIN_BUTTON)

    def is_signin_button_enabled(self):
        """
        Check whether Sign In button is enabled.
        """

        self.log.debug("Checking Sign In button enabled state.")

        return self.is_element_enabled(self.SIGNIN_BUTTON)

    # =========================================================================
    # ERROR MESSAGE METHODS
    # =========================================================================

    def get_email_error_text(self):
        """
        Get email error message text.

        Returns:
            str : Error message or empty string
        """

        try:
            return self.get_text(self.EMAIL_ERROR)

        except (PlaywrightTimeout, AssertionError):

            self.log.debug("No email error message found.")

            return ""

    def get_password_error_text(self):
        """
        Get password error message text.

        Returns:
            str : Error message or empty string
        """

        try:
            return self.get_text(self.PASSWORD_ERROR)

        except (PlaywrightTimeout, AssertionError):

            self.log.debug("No password error message found.")

            return ""

    # =========================================================================
    # PAGE VALIDATION METHODS
    # =========================================================================

    def is_on_login_page(self):
        """
        Verify whether current page is login page.

        Returns:
            bool : True if on login page
        """

        current_url = self.get_current_url()

        # Check URL contains login
        result = "login" in current_url

        self.log.debug(f"Is on login page: {result}")

        return result