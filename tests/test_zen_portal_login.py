"""
===============================================================================
  test_zen_portal_login.py — Zen Portal Login Test Suite (Playwright)

  Framework : Microsoft Playwright + POM + Pytest
  App URL   : https://www.zenclass.in/

  Test Groups:
    A) Successful Login
    B) Unsuccessful Login
    C) Validate Username & Password Input Boxes
    D) Validate Submit (Sign In) Button
    E) Validate Logout Button Functionality
===============================================================================
"""
import pytest

# ========================= PAGE OBJECTS ========================= #

from pages.dashboard_page import DashboardPage

# ===================== PLAYWRIGHT EXCEPTIONS ==================== #

from playwright.sync_api import TimeoutError as PlaywrightTimeout

# ========================== UTILITIES =========================== #

from utils.config_reader import Config
from utils.logger import get_logger
from utils.screenshot import ScreenshotManager


# ==================================================================== #
#                       MODULE LEVEL CONFIGURATION                     #
# ==================================================================== #

# Create logger for this test file
log = get_logger(__name__)

# Read all test constants from config/config.json once
config = Config()

# Valid credentials (from environment variables via config.json)
VALID_EMAIL = config.get("LOGIN CREDENTIALS", "valid_email")
VALID_PASSWORD = config.get("LOGIN CREDENTIALS", "valid_password")

# Dummy credentials for field input validation tests
DUMMY_EMAIL = config.get("LOGIN CREDENTIALS", "dummy_email")
DUMMY_PASSWORD = config.get("LOGIN CREDENTIALS", "dummy_password")

# Invalid credentials for negative login tests
INVALID_EMAIL = config.get("LOGIN CREDENTIALS", "invalid_email")
INVALID_PASSWORD = config.get("LOGIN CREDENTIALS", "invalid_password")

# Whitespace-only string for edge case tests
BLANK_SPACES = config.get("DEFAULT", "blank_spaces")

# ==================================================================== #
#                   TEST GROUP A - SUCCESSFUL LOGIN                    #
# ==================================================================== #

class TestSuccessfulLogin:
    """
    This class contains all successful login test cases.
    """

    def test_positive_valid_login_redirects_away_from_signin(
        self,
        login_page,
        page
    ):
        """
        Test Case:
            Login using valid email and password.

        Expected Result:
            User should be redirected to dashboard page.
        """

        # Create screenshot utility object
        sm = ScreenshotManager(page)

        # Write test start log
        log.info(
            "TEST START : "
            "test_positive_valid_login_redirects_away_from_signin"
        )

        try:
            # ========================================================= #
            # Validate whether credentials exist in config/env
            # ========================================================= #

            Config.validate()

            # Log email being used
            log.info(
                f"Trying login with valid email: {VALID_EMAIL}"
            )

            # ========================================================= #
            # Perform Login
            # ========================================================= #

            login_page.login(
                VALID_EMAIL,
                VALID_PASSWORD
            )

            # ========================================================= #
            # Wait for dashboard page to load
            # ========================================================= #

            # This waits until URL contains "dashboard"
            login_page.wait_for_url_contains("dashboard")

            # Get current page URL
            current_url = login_page.get_current_url()

            # Log current URL
            log.info(f"Current URL after login : {current_url}")

            # ========================================================= #
            # Assertion
            # ========================================================= #

            assert "login" not in current_url, (
                "\nFAIL : User still on login page."
                f"\nCurrent URL : {current_url}"
            )

            log.info(
                "PASS : Valid login redirected successfully."
            )

        # ============================================================= #
        # Handle failures
        # ============================================================= #

        except (AssertionError, PlaywrightTimeout) as error:

            # Capture screenshot if test fails
            sm.take_screenshot(
                "positive_valid_login_redirect"
            )

            # Log failure reason
            log.error(f"FAIL : {error}")

            # Mark pytest test as failed
            pytest.fail(str(error))

    # ============================================================ #

    def test_positive_dashboard_accessible_after_login(
        self,
        login_page,
        page
    ):
        """
        Test Case:
            Verify dashboard is accessible after login.

        Expected Result:
            User should successfully land on dashboard page.
        """

        # Screenshot manager object
        sm = ScreenshotManager(page)

        # Start log
        log.info(
            "TEST START : "
            "test_positive_dashboard_accessible_after_login"
        )

        # Create dashboard page object
        dashboard = DashboardPage(page)

        try:
            # ========================================================= #
            # Validate credentials
            # ========================================================= #

            Config.validate()

            # ========================================================= #
            # Perform Login
            # ========================================================= #

            login_page.login(
                VALID_EMAIL,
                VALID_PASSWORD
            )

            # Wait until dashboard URL appears
            login_page.wait_for_url_contains("dashboard")

            # ========================================================= #
            # Handle popup if it appears
            # ========================================================= #

            # If application shows popup after login
            # Close it if visible

            if dashboard.is_new_launch_alert_popup_displayed():

                log.info(
                    "New launch popup displayed. Closing popup."
                )

                dashboard.close_new_launch_alert_popup()

            # ========================================================= #
            # Verify dashboard access
            # ========================================================= #

            # Returns True if dashboard page is loaded
            logged_in = dashboard.is_logged_in()

            # Log dashboard status
            log.info(
                f"Dashboard accessible : {logged_in}"
            )

            # Log current URL
            log.info(
                f"Dashboard URL : "
                f"{dashboard.get_current_url()}"
            )

            # ========================================================= #
            # Assertion
            # ========================================================= #

            assert logged_in, (
                "\nFAIL : Dashboard not accessible after login."
                f"\nCurrent URL : "
                f"{dashboard.get_current_url()}"
            )

            log.info(
                "PASS : Dashboard accessible after successful login."
            )

        # ============================================================= #
        # Handle failures
        # ============================================================= #

        except (AssertionError, PlaywrightTimeout) as error:

            # Capture screenshot on failure
            sm.take_screenshot(
                "positive_dashboard_accessible"
            )

            # Log failure
            log.error(f"FAIL : {error}")

            # Fail test
            pytest.fail(str(error))

        # ============================================================= #
        # Cleanup Section
        # ============================================================= #

        finally:

            # Logout after test execution so next tests start fresh

            try:
                dashboard.logout()

                log.info(
                    "Cleanup : Logout completed successfully."
                )

            except Exception:

                # Ignore logout errors in cleanup
                log.warning(
                    "Cleanup : Logout failed or already logged out."
                )

# ==================================================================== #
#                   TEST GROUP B - UNSUCCESSFUL LOGIN                  #
# ==================================================================== #

class TestUnsuccessfulLogin:
    """
    OOPS Class: Groups all negative login tests.
    Validates the system correctly rejects bad credentials.
    """



    def test_negative_invalid_credentials_stay_on_login_page(
        self,
        login_page,
        page
    ):
        """
        Test Case:
            Login using invalid email and invalid password.

        Expected Result:
            User should remain on login page.
        """

        # Create screenshot manager object
        sm = ScreenshotManager(page)

        # Log test start
        log.info(
            "TEST START : "
            "test_negative_invalid_credentials_stay_on_login_page"
        )

        try:
            # ===================================================== #
            # Enter invalid credentials
            # ===================================================== #

            log.info(
                f"Trying login with invalid email : "
                f"{INVALID_EMAIL}"
            )

            # Perform login
            login_page.login(
                INVALID_EMAIL,
                INVALID_PASSWORD
            )

            # ===================================================== #
            # Get current URL after login attempt
            # ===================================================== #

            current_url = login_page.get_current_url()

            log.info(
                f"Current URL after invalid login : "
                f"{current_url}"
            )

            # ===================================================== #
            # Assertion
            # ===================================================== #

            # User should still remain on login page
            assert login_page.is_on_login_page(), (
                "\nFAIL : User navigated away using invalid credentials."
                f"\nCurrent URL : {current_url}"
            )

            log.info(
                "PASS : Invalid credentials correctly blocked."
            )

        # ========================================================= #
        # Handle failures
        # ========================================================= #

        except (AssertionError, PlaywrightTimeout) as error:

            # Capture screenshot on failure
            sm.take_screenshot(
                "negative_invalid_credentials"
            )

            # Log failure reason
            log.error(f"FAIL : {error}")

            # Mark test as failed
            pytest.fail(str(error))

    # ============================================================ #

    def test_negative_empty_credentials_stay_on_login_page(
        self,
        login_page,
        page
    ):
        """
        Test Case:
            Click Sign In without entering email and password.

        Expected Result:
            User should remain on login page.
        """

        # Create screenshot manager object
        sm = ScreenshotManager(page)

        # Log test start
        log.info(
            "TEST START : "
            "test_negative_empty_credentials_stay_on_login_page"
        )

        try:
            # ===================================================== #
            # Submit empty login form
            # ===================================================== #

            log.info(
                "Trying login with empty email and password."
            )

            # Pass empty values
            login_page.login("", "")

            # ===================================================== #
            # Assertion
            # ===================================================== #

            # User should still stay on login page
            assert login_page.is_on_login_page(), (
                "\nFAIL : Empty credentials allowed navigation."
                f"\nCurrent URL : "
                f"{login_page.get_current_url()}"
            )

            log.info(
                "PASS : Empty credentials correctly blocked."
            )

        # ========================================================= #
        # Handle failures
        # ========================================================= #

        except (AssertionError, PlaywrightTimeout) as error:

            # Capture screenshot if test fails
            sm.take_screenshot(
                "negative_empty_credentials"
            )

            # Log error
            log.error(f"FAIL : {error}")

            # Fail the test
            pytest.fail(str(error))

    # ============================================================ #

    def test_negative_valid_email_wrong_password(
        self,
        login_page,
        page
    ):
        """
        Test Case:
            Login using correct email but wrong password.

        Expected Result:
            User should not be logged in.
        """

        # Screenshot manager
        sm = ScreenshotManager(page)

        # Log test start
        log.info(
            "TEST START : "
            "test_negative_valid_email_wrong_password"
        )

        try:
            # ===================================================== #
            # Validate config values
            # ===================================================== #

            Config.validate()

            # Log login details
            log.info(
                f"Trying login with valid email : "
                f"{VALID_EMAIL}"
            )

            log.info(
                "Using incorrect password."
            )

            # ===================================================== #
            # Perform login
            # ===================================================== #

            login_page.login(
                VALID_EMAIL,
                INVALID_PASSWORD
            )

            # ===================================================== #
            # Assertion
            # ===================================================== #

            # User should remain on login page
            assert login_page.is_on_login_page(), (
                "\nFAIL : User logged in with wrong password."
                f"\nCurrent URL : "
                f"{login_page.get_current_url()}"
            )

            log.info(
                "PASS : Wrong password correctly blocked."
            )

        # ========================================================= #
        # Handle failures
        # ========================================================= #

        except (AssertionError, PlaywrightTimeout) as error:

            # Capture screenshot
            sm.take_screenshot(
                "negative_wrong_password"
            )

            # Log failure
            log.error(f"FAIL : {error}")

            # Fail test
            pytest.fail(str(error))

    # ============================================================ #

    def test_negative_whitespace_credentials_blocked(
        self,
        login_page,
        page
    ):
        """
        Test Case:
            Login using only spaces in email and password fields.

        Expected Result:
            User should remain on login page.
        """

        # Create screenshot manager
        sm = ScreenshotManager(page)

        # Log test start
        log.info(
            "TEST START : "
            "test_negative_whitespace_credentials_blocked"
        )

        try:
            # ===================================================== #
            # Enter whitespace-only values
            # ===================================================== #

            log.info(
                "Trying login using whitespace credentials."
            )

            # Pass spaces as email and password
            login_page.login(
                BLANK_SPACES,
                BLANK_SPACES
            )

            # ===================================================== #
            # Assertion
            # ===================================================== #

            # Application should reject whitespace inputs
            assert login_page.is_on_login_page(), (
                "\nFAIL : Whitespace credentials allowed login."
                f"\nCurrent URL : "
                f"{login_page.get_current_url()}"
            )

            log.info(
                "PASS : Whitespace credentials correctly blocked."
            )

        # ========================================================= #
        # Handle failures
        # ========================================================= #

        except (AssertionError, PlaywrightTimeout) as error:

            # Capture screenshot on failure
            sm.take_screenshot(
                "negative_whitespace_credentials"
            )

            # Log failure reason
            log.error(f"FAIL : {error}")

            # Fail test
            pytest.fail(str(error))


# ================================================================================== #                                                                        #
#             TEST GROUP C — VALIDATE USERNAME & PASSWORD INPUT BOXES                #
# ================================================================================== #

class TestInputFields:
    """
    OOPS Class: Groups all input field validation tests.
    """
    def test_positive_email_field_visible_and_enabled(
        self,
        login_page,
        page
    ):
        """
        Test Case:
            Verify email field is visible and enabled.

        Expected Result:
            Email field should be displayed
            and user should be able to interact with it.
        """

        # Create screenshot manager object
        sm = ScreenshotManager(page)

        # Log test start
        log.info(
            "TEST START : "
            "test_positive_email_field_visible_and_enabled"
        )

        try:
            # ===================================================== #
            # Check whether email field is visible
            # ===================================================== #

            displayed = login_page.is_email_field_displayed()

            # Check whether email field is enabled
            enabled = login_page.is_email_field_enabled()

            # Log field status
            log.info(
                f"Email field displayed : {displayed}"
            )

            log.info(
                f"Email field enabled : {enabled}"
            )

            # ===================================================== #
            # Assertions
            # ===================================================== #

            assert displayed, (
                "FAIL : Email field is not visible."
            )

            assert enabled, (
                "FAIL : Email field is not enabled."
            )

            log.info(
                "PASS : Email field is visible and enabled."
            )

        # ========================================================= #
        # Handle Failures
        # ========================================================= #

        except (AssertionError, PlaywrightTimeout) as error:

            # Capture screenshot if test fails
            sm.take_screenshot(
                "positive_email_field_visible"
            )

            # Log error
            log.error(f"FAIL : {error}")

            # Fail pytest test
            pytest.fail(str(error))

    # ============================================================ #

    def test_positive_password_field_visible_and_enabled(
        self,
        login_page,
        page
    ):
        """
        Test Case:
            Verify password field is visible and enabled.

        Expected Result:
            Password field should be displayed
            and user should be able to interact with it.
        """

        # Create screenshot manager object
        sm = ScreenshotManager(page)

        # Log test start
        log.info(
            "TEST START : "
            "test_positive_password_field_visible_and_enabled"
        )

        try:
            # ===================================================== #
            # Check whether password field is visible
            # ===================================================== #

            displayed = login_page.is_password_field_displayed()

            # Check whether password field is enabled
            enabled = login_page.is_password_field_enabled()

            # Log field status
            log.info(
                f"Password field displayed : {displayed}"
            )

            log.info(
                f"Password field enabled : {enabled}"
            )

            # ===================================================== #
            # Assertions
            # ===================================================== #

            assert displayed, (
                "FAIL : Password field is not visible."
            )

            assert enabled, (
                "FAIL : Password field is not enabled."
            )

            log.info(
                "PASS : Password field is visible and enabled."
            )

        # ========================================================= #
        # Handle Failures
        # ========================================================= #

        except (AssertionError, PlaywrightTimeout) as error:

            # Capture screenshot on failure
            sm.take_screenshot(
                "positive_password_field_visible"
            )

            # Log error
            log.error(f"FAIL : {error}")

            # Fail test
            pytest.fail(str(error))

    # ============================================================ #

    def test_positive_email_field_accepts_input(
        self,
        login_page,
        page
    ):
        """
        Test Case:
            Enter text into email field.

        Expected Result:
            Entered email should remain inside field.
        """

        # Create screenshot manager
        sm = ScreenshotManager(page)

        # Log test start
        log.info(
            "TEST START : "
            "test_positive_email_field_accepts_input"
        )

        try:
            # ===================================================== #
            # Enter dummy email into email field
            # ===================================================== #

            login_page.enter_email(DUMMY_EMAIL)

            # Read value from email field
            value = login_page.get_email_field_value()

            # Log entered value
            log.info(
                f"Email field value : {value}"
            )

            # ===================================================== #
            # Assertion
            # ===================================================== #

            assert value == DUMMY_EMAIL, (
                "\nFAIL : Email field value mismatch."
                f"\nExpected : {DUMMY_EMAIL}"
                f"\nActual   : {value}"
            )

            log.info(
                "PASS : Email field accepts input correctly."
            )

        # ========================================================= #
        # Handle Failures
        # ========================================================= #

        except (AssertionError, PlaywrightTimeout) as error:

            # Capture screenshot on failure
            sm.take_screenshot(
                "positive_email_accepts_input"
            )

            # Log failure reason
            log.error(f"FAIL : {error}")

            # Fail test
            pytest.fail(str(error))

    # ============================================================ #

    def test_positive_password_field_accepts_input(
        self,
        login_page,
        page
    ):
        """
        Test Case:
            Enter text into password field.

        Expected Result:
            Entered password should remain inside field.
        """

        # Create screenshot manager object
        sm = ScreenshotManager(page)

        # Log test start
        log.info(
            "TEST START : "
            "test_positive_password_field_accepts_input"
        )

        try:
            # ===================================================== #
            # Enter dummy password into password field
            # ===================================================== #

            login_page.enter_password(DUMMY_PASSWORD)

            # Read value from password field
            value = login_page.get_password_field_value()

            # For security, avoid printing password in logs
            log.info(
                "Password value entered successfully."
            )

            # ===================================================== #
            # Assertion
            # ===================================================== #

            assert value == DUMMY_PASSWORD, (
                "\nFAIL : Password field value mismatch."
            )

            log.info(
                "PASS : Password field accepts input correctly."
            )

        # ========================================================= #
        # Handle Failures
        # ========================================================= #

        except (AssertionError, PlaywrightTimeout) as error:

            # Capture screenshot if test fails
            sm.take_screenshot(
                "positive_password_accepts_input"
            )

            # Log failure reason
            log.error(f"FAIL : {error}")

            # Fail pytest test
            pytest.fail(str(error))

# ================================================================================== #
#               TEST GROUP D — VALIDATE SUBMIT (SIGN IN) BUTTON                      #
# ================================================================================== #

class TestSubmitButton:
    """
    OOPS Class: Groups all submit button validation tests.
    """



    def test_positive_submit_button_visible_and_enabled(
        self, login_page, page
    ):
        """
        Verify that the Sign In button is visible and enabled.

        Steps:
            1. Enter dummy email.
            2. Enter dummy password.
            3. Check if button is visible.
            4. Check if button is enabled.

        Expected Result:
            - Button should be visible.
            - Button should be enabled.
        """

        # Create screenshot manager object
        sm = ScreenshotManager(page)

        # Add log entry
        log.info("TEST START: test_positive_submit_button_visible_and_enabled")

        try:
            # ============================================================== #
            # Enter dummy credentials
            # ============================================================== #
            login_page.enter_email(DUMMY_EMAIL)
            login_page.enter_password(DUMMY_PASSWORD)

            # ============================================================== #
            # Check button state
            # ============================================================== #
            is_visible = login_page.is_signin_button_displayed()
            is_enabled = login_page.is_signin_button_enabled()

            log.info(
                f"Sign In Button -> Visible: {is_visible}, "
                f"Enabled: {is_enabled}"
            )

            # ============================================================== #
            # Assertions
            # ============================================================== #
            assert is_visible, "FAIL: Sign In button is not visible."

            assert is_enabled, "FAIL: Sign In button is not enabled."

            log.info("PASS: Sign In button is visible and enabled.")

        except (AssertionError, PlaywrightTimeout) as e:

            # Capture screenshot if test fails
            sm.take_screenshot("positive_submit_button_visible")

            log.error(f"FAIL: {e}")

            pytest.fail(str(e))

    # ====================================================================== #

    def test_positive_submit_valid_credentials_succeeds(
        self, login_page, page
    ):
        """
        Verify login works with valid credentials.

        Steps:
            1. Enter valid email.
            2. Enter valid password.
            3. Click Sign In button.
            4. Wait for dashboard page.

        Expected Result:
            User should be redirected away from login page.
        """

        sm = ScreenshotManager(page)

        log.info("TEST START: test_positive_submit_valid_credentials_succeeds")

        try:
            # ============================================================== #
            # Validate config values exist
            # ============================================================== #
            Config.validate()

            # ============================================================== #
            # Enter valid credentials
            # ============================================================== #
            login_page.enter_email(VALID_EMAIL)

            login_page.enter_password(VALID_PASSWORD)

            # Click Sign In button
            login_page.click_signin_button()

            # ============================================================== #
            # Wait for dashboard page
            # ============================================================== #
            login_page.wait_for_url_contains("dashboard")

            # Get current URL
            current_url = login_page.get_current_url()

            log.info(f"Current URL after login: {current_url}")

            # ============================================================== #
            # Assertion
            # ============================================================== #
            assert "login" not in current_url, (
                f"\nFAIL: User still on login page."
                f"\nCurrent URL: {current_url}"
            )

            log.info("PASS: Valid login successful.")

        except (AssertionError, PlaywrightTimeout) as e:

            sm.take_screenshot("positive_valid_submit")

            log.error(f"FAIL: {e}")

            pytest.fail(str(e))

    # ====================================================================== #

    def test_negative_submit_empty_fields_stays_on_page(
        self, login_page, page
    ):
        """
        Verify login does not work with empty fields.

        Steps:
            1. Do not enter email/password.
            2. Click Sign In button.

        Expected Result:
            User should remain on login page.
        """

        sm = ScreenshotManager(page)

        log.info("TEST START: test_negative_submit_empty_fields_stays_on_page")

        try:
            # ============================================================== #
            # Click Sign In without entering data
            # ============================================================== #
            login_page.click_signin_button()

            # ============================================================== #
            # Verify user is still on login page
            # ============================================================== #
            assert login_page.is_on_login_page(), (
                f"\nFAIL: User navigated away from login page."
                f"\nCurrent URL: {login_page.get_current_url()}"
            )

            log.info("PASS: Empty form submission blocked.")

        except (AssertionError, PlaywrightTimeout) as e:

            sm.take_screenshot("negative_empty_submit")

            log.error(f"FAIL: {e}")

            pytest.fail(str(e))

    # ====================================================================== #

    def test_negative_submit_invalid_credentials_blocked(
        self, login_page, page
    ):
        """
        Verify login fails with invalid credentials.

        Steps:
            1. Enter invalid email.
            2. Enter invalid password.
            3. Click Sign In.

        Expected Result:
            User should remain on login page.
        """

        sm = ScreenshotManager(page)

        log.info("TEST START: test_negative_submit_invalid_credentials_blocked")

        try:
            # ============================================================== #
            # Attempt login with invalid credentials
            # ============================================================== #
            login_page.login(INVALID_EMAIL, INVALID_PASSWORD)

            # ============================================================== #
            # Capture validation messages if available
            # ============================================================== #
            email_error = login_page.get_email_error_text()

            password_error = login_page.get_password_error_text()

            if email_error:
                log.info(f"Email Error: {email_error}")

            if password_error:
                log.info(f"Password Error: {password_error}")

            # ============================================================== #
            # Verify user stays on login page
            # ============================================================== #
            assert login_page.is_on_login_page(), (
                f"\nFAIL: Invalid login succeeded."
                f"\nCurrent URL: {login_page.get_current_url()}"
            )

            log.info("PASS: Invalid login correctly blocked.")

        except (AssertionError, PlaywrightTimeout) as e:

            sm.take_screenshot("negative_invalid_submit")

            log.error(f"FAIL: {e}")

            pytest.fail(str(e))

    # ====================================================================== #

    def test_negative_submit_empty_email_and_password_shows_error(
        self, login_page, page
    ):
        """
        Verify validation messages appear when both fields are empty.

        Expected Result:
            - Email error should appear.
            - Password error should appear.
        """

        sm = ScreenshotManager(page)

        log.info(
            "TEST START: "
            "test_negative_submit_empty_email_and_password_shows_error"
        )

        try:
            # ============================================================== #
            # Keep both fields empty
            # ============================================================== #
            login_page.enter_email("")

            login_page.enter_password("")

            # Click Sign In
            login_page.click_signin_button()

            # ============================================================== #
            # Read validation messages
            # ============================================================== #
            email_error = login_page.get_email_error_text()

            password_error = login_page.get_password_error_text()

            log.info(f"Email Error: {email_error}")

            log.info(f"Password Error: {password_error}")

            # ============================================================== #
            # Assertions
            # ============================================================== #
            assert (password_error.strip() != "") and ("email" in password_error.lower()) and (
                    "password" in password_error.lower()), (
                "FAIL: Password validation message not displayed."
            )

            log.info("PASS: Empty field validation messages displayed.")

        except (AssertionError, PlaywrightTimeout) as e:

            sm.take_screenshot("negative_empty_fields_error")

            log.error(f"FAIL: {e}")

            pytest.fail(str(e))

    # ====================================================================== #

    def test_negative_submit_empty_email_filled_password_shows_error(
        self, login_page, page
    ):
        """
        Verify email validation appears when email field is empty.

        Expected Result:
            Email error message should appear.
        """

        sm = ScreenshotManager(page)

        log.info(
            "TEST START: "
            "test_negative_submit_empty_email_filled_password_shows_error"
        )

        try:
            # ============================================================== #
            # Leave email empty
            # Enter password
            # ============================================================== #
            login_page.enter_email("")

            login_page.enter_password(DUMMY_PASSWORD)

            # Click Sign In
            login_page.click_signin_button()

            # ============================================================== #
            # Get email validation message
            # ============================================================== #
            email_error = login_page.get_email_error_text()

            log.info(f"Email Error: {email_error}")

            # ============================================================== #
            # Assertion
            # ============================================================== #
            assert email_error.strip() != "", (
                "FAIL: Email validation message not displayed."
            )

            log.info("PASS: Email validation displayed successfully.")

        except (AssertionError, PlaywrightTimeout) as e:

            sm.take_screenshot("negative_empty_email")

            log.error(f"FAIL: {e}")

            pytest.fail(str(e))

    # ====================================================================== #

    def test_negative_submit_filled_email_empty_password_shows_error(
        self, login_page, page
    ):
        """
        Verify password validation appears when password field is empty.

        Expected Result:
            Password error message should appear.
        """

        sm = ScreenshotManager(page)

        log.info(
            "TEST START: "
            "test_negative_submit_filled_email_empty_password_shows_error"
        )

        try:
            # ============================================================== #
            # Enter email
            # Leave password empty
            # ============================================================== #
            login_page.enter_email(DUMMY_EMAIL)

            login_page.enter_password("")

            # Click Sign In
            login_page.click_signin_button()

            # ============================================================== #
            # Get password validation message
            # ============================================================== #
            password_error = login_page.get_password_error_text()

            log.info(f"Password Error: {password_error}")

            # ============================================================== #
            # Assertion
            # ============================================================== #
            assert password_error.strip() != "", (
                "FAIL: Password validation message not displayed."
            )

            log.info("PASS: Password validation displayed successfully.")

        except (AssertionError, PlaywrightTimeout) as e:

            sm.take_screenshot("negative_empty_password")

            log.error(f"FAIL: {e}")

            pytest.fail(str(e))

# ================================================================================== #
#               TEST GROUP E — VALIDATE LOGOUT BUTTON FUNCTIONALITY                  #
# ================================================================================== #

class TestLogout:
    """
    OOPS Class: Groups all logout validation tests.
    Uses logged_in_dashboard fixture — starts each test already authenticated.
    """


    def test_positive_logout_redirects_to_login_page(
        self, logged_in_dashboard, page
    ):
        """
        Verify that logout redirects the user to the login page.

        Steps:
            1. Start with logged-in user.
            2. Click Logout button.
            3. Verify user is redirected to login page.

        Expected Result:
            User should successfully logout and land on login page.
        """

        # Create screenshot manager object
        sm = ScreenshotManager(page)

        # Add log entry
        log.info("TEST START: test_positive_logout_redirects_to_login_page")

        try:
            # ============================================================== #
            # Get current dashboard URL before logout
            # ============================================================== #
            current_url_before_logout = (
                logged_in_dashboard.get_current_url()
            )

            log.info(
                f"Dashboard URL before logout: "
                f"{current_url_before_logout}"
            )

            # ============================================================== #
            # Close popup if popup appears
            # ============================================================== #
            if logged_in_dashboard.is_new_launch_alert_popup_displayed():

                log.info("Popup detected. Closing popup.")

                logged_in_dashboard.close_new_launch_alert_popup()

            # ============================================================== #
            # Perform logout and wait for redirect
            # ============================================================== #
            logged_in_dashboard.logout()
            redirect = logged_in_dashboard.wait_for_url_contains("login")

            # Get URL after logout
            current_url_after_logout = (
                logged_in_dashboard.get_current_url()
            )

            log.info(
                f"URL after logout: "
                f"{current_url_after_logout}"
            )

            # ============================================================== #
            # Verify user is redirected to login page
            # ============================================================== #
            assert logged_in_dashboard.is_logged_out(), (
                f"\nFAIL: User was not redirected to login page."
                f"\nCurrent URL: {current_url_after_logout}"
            )

            log.info("PASS: Logout redirected user to login page.")

        except (AssertionError, PlaywrightTimeout) as e:

            # Capture screenshot if test fails
            sm.take_screenshot("positive_logout_redirect")

            log.error(f"FAIL: {e}")

            pytest.fail(str(e))

    # ====================================================================== #

    def test_positive_dashboard_inaccessible_after_logout(
        self, logged_in_dashboard, page
    ):
        """
        Verify dashboard cannot be accessed after logout.

        Steps:
            1. Logout from application.
            2. Try opening dashboard URL again.
            3. Verify application redirects to login page.

        Expected Result:
            Dashboard should not open after logout.
        """

        sm = ScreenshotManager(page)

        log.info("TEST START: test_positive_dashboard_inaccessible_after_logout")

        try:
            # ============================================================== #
            # Store dashboard URL before logout
            # ============================================================== #
            dashboard_url = logged_in_dashboard.get_current_url()

            log.info(f"Dashboard URL before logout: {dashboard_url}")

            # ============================================================== #
            # Close popup if visible
            # ============================================================== #
            if logged_in_dashboard.is_new_launch_alert_popup_displayed():

                log.info("Popup detected. Closing popup.")

                logged_in_dashboard.close_new_launch_alert_popup()

            # ============================================================== #
            # Logout from application
            # ============================================================== #
            logged_in_dashboard.logout()

            log.info("User logged out successfully.")

            # ============================================================== #
            # Try opening dashboard URL again
            # ============================================================== #
            log.info("Trying to access dashboard after logout.")

            logged_in_dashboard.open(dashboard_url)

            # ============================================================== #
            # Wait for redirect to login page
            # ============================================================== #
            logged_in_dashboard.wait_for_url_contains("login")

            # Get final URL
            final_url = logged_in_dashboard.get_current_url()

            log.info(f"Final URL after reopening dashboard: {final_url}")

            # ============================================================== #
            # Verify dashboard is inaccessible
            # ============================================================== #
            assert "login" in final_url, (
                f"\nFAIL: Dashboard is still accessible after logout."
                f"\nCurrent URL: {final_url}"
            )

            log.info("PASS: Dashboard inaccessible after logout.")

        except (AssertionError, PlaywrightTimeout) as e:

            sm.take_screenshot("positive_dashboard_inaccessible")

            log.error(f"FAIL: {e}")

            pytest.fail(str(e))

    # ====================================================================== #

    def test_negative_session_cleared_after_logout(
        self, logged_in_dashboard, page
    ):
        """
        Verify user session is cleared after logout.

        Steps:
            1. Verify user is logged in.
            2. Logout from application.
            3. Verify user is no longer logged in.

        Expected Result:
            User session should be destroyed after logout.
        """

        sm = ScreenshotManager(page)

        log.info("TEST START: test_negative_session_cleared_after_logout")

        try:
            # ============================================================== #
            # Verify user is logged in before logout
            # ============================================================== #
            is_logged_in_before = logged_in_dashboard.is_logged_in()

            log.info(
                f"User logged in before logout: "
                f"{is_logged_in_before}"
            )

            # ============================================================== #
            # Close popup if popup appears
            # ============================================================== #
            if logged_in_dashboard.is_new_launch_alert_popup_displayed():

                log.info("Popup detected. Closing popup.")

                logged_in_dashboard.close_new_launch_alert_popup()

            # ============================================================== #
            # Perform logout and wait for redirect
            # ============================================================== #
            logged_in_dashboard.logout()

            # Wait until redirected to login page
            logged_in_dashboard.wait_for_url_contains("login")

            # ============================================================== #
            # Verify user is no longer logged in
            # ============================================================== #
            is_logged_in_after = logged_in_dashboard.is_logged_in()

            log.info(
                f"User logged in after logout: "
                f"{is_logged_in_after}"
            )

            # ============================================================== #
            # Assertion
            # ============================================================== #
            assert not is_logged_in_after, (
                f"\nFAIL: Session still active after logout."
                f"\nCurrent URL: "
                f"{logged_in_dashboard.get_current_url()}"
            )

            log.info("PASS: Session cleared successfully after logout.")

        except (AssertionError, PlaywrightTimeout) as e:

            sm.take_screenshot("negative_session_cleared")

            log.error(f"FAIL: {e}")

            pytest.fail(str(e))