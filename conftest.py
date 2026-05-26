"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  conftest.py — Playwright Pytest Fixtures and Hooks                         ║
║                                                                              ║
║                                                                              ║
║  Playwright fixture hierarchy:                                              ║
║    playwright → browser → context → page                                   ║
║    (playwright-pytest provides 'playwright' and 'browser' automatically)   ║
║                                                                              ║
║  Key changes from Selenium conftest:                                        ║
║    • No DriverFactory — Playwright manages browsers natively               ║
║    • No time.sleep() — Playwright auto-waits                               ║
║    • Screenshots via page.screenshot() not driver.save_screenshot()        ║
║    • Browser choice from config/config.json → DEFAULT → browser           ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

"""
===============================================================================
CONFTEST.PY
===============================================================================

Playwright fixture hierarchy:                                              
    playwright → browser → context → page    

Framework:
----------
-> Pytest
-> Playwright
-> Page Object Model (POM)

===============================================================================
"""

# =============================================================================
# PYTEST IMPORT
# =============================================================================

import pytest


# =============================================================================
# PLAYWRIGHT IMPORT
# =============================================================================

from playwright.sync_api import sync_playwright


# =============================================================================
# PROJECT IMPORTS
# =============================================================================

# Config reader
from utils.config_reader import Config

# Logger utility
from utils.logger import get_logger

# Screenshot utility
from utils.screenshot import ScreenshotManager

# Page Objects
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


# =============================================================================
# LOGGER SETUP
# =============================================================================

log = get_logger("conftest")


# =============================================================================
# LOAD CONFIG VALUES
# =============================================================================

config = Config()

# Browser name from config file
BROWSER_NAME = config.get(
    "DEFAULT",
    "browser"
)

# Run browser in headless mode or not
HEADLESS = config.get_bool(
    "DEFAULT",
    "headless"
)

# Slow motion delay (milliseconds)
SLOW_MO = config.get_int(
    "DEFAULT",
    "slow_mo"
)

# Valid login email
VALID_EMAIL = config.get(
    "LOGIN CREDENTIALS",
    "valid_email"
)

# Valid login password
VALID_PASSWORD = config.get(
    "LOGIN CREDENTIALS",
    "valid_password"
)


# =============================================================================
# FIXTURE — BROWSER INSTANCE
# =============================================================================

@pytest.fixture(scope="session")
def browser_instance():
    """
    Launch browser once for entire test session.
    """

    log.info("=" * 70)

    log.info(
        f"Launching browser: "
        f"{BROWSER_NAME} "
        f"(headless={HEADLESS})"
    )

    # Start Playwright
    with sync_playwright() as pw:

        # ---------------------------------------------------------------------
        # FIREFOX
        # ---------------------------------------------------------------------

        if BROWSER_NAME == "firefox":

            browser = pw.firefox.launch(

                headless=HEADLESS,

                slow_mo=SLOW_MO
            )

        # ---------------------------------------------------------------------
        # MICROSOFT EDGE
        # ---------------------------------------------------------------------

        elif BROWSER_NAME == "edge":

            browser = pw.chromium.launch(

                # Launch Edge browser
                channel="msedge",

                # Headless mode
                headless=HEADLESS,

                # Browser startup arguments
                args=[
                    "--disable-notifications"
                ],

                # Slow motion delay
                slow_mo=SLOW_MO
            )

        # ---------------------------------------------------------------------
        # GOOGLE CHROME
        # ---------------------------------------------------------------------

        elif BROWSER_NAME == "chrome":

            browser = pw.chromium.launch(

                # Launch Chrome browser
                channel="chrome",

                # Headless mode
                headless=HEADLESS,

                # Browser startup arguments
                args=[
                    "--disable-notifications"
                ],

                # Slow motion delay
                slow_mo=SLOW_MO
            )

        # ---------------------------------------------------------------------
        # INVALID BROWSER
        # ---------------------------------------------------------------------

        else:

            raise ValueError(
                f"Unsupported browser: {BROWSER_NAME}"
            )

        log.info(
            f"Browser launched successfully: {BROWSER_NAME}"
        )

        # Give browser object to tests
        yield browser

        # Close browser after tests complete
        log.info("Closing browser session.")

        browser.close()

    log.info("=" * 70)


# =============================================================================
# FIXTURE — PAGE
# =============================================================================

@pytest.fixture(scope="function")
def page(browser_instance):
    """
    Create fresh browser context and page for every test.
    """

    # -------------------------------------------------------------------------
    # CREATE NEW CONTEXT
    # -------------------------------------------------------------------------

    context = browser_instance.new_context(

        # Open browser in full window size
        viewport=None
    )

    # -------------------------------------------------------------------------
    # CREATE NEW PAGE
    # -------------------------------------------------------------------------

    pg = context.new_page()

    log.info(
        "New browser context and page created."
    )

    # Give page object to test
    yield pg

    # -------------------------------------------------------------------------
    # CLEANUP AFTER TEST
    # -------------------------------------------------------------------------

    pg.close()

    context.close()

    log.info(
        "Page and browser context closed."
    )


# =============================================================================
# FIXTURE — LOGIN PAGE
# =============================================================================

@pytest.fixture(scope="function")
def login_page(page):
    """
    Open login page automatically.

    Returns:
        LoginPage object
    """

    log.info(
        "Opening login page."
    )

    # Create LoginPage object
    lp = LoginPage(page)

    # Open login webpage
    lp.open_login_page()

    log.info(
        f"Login page ready. URL={page.url}"
    )

    return lp


# =============================================================================
# FIXTURE — LOGGED IN DASHBOARD
# =============================================================================

@pytest.fixture(scope="function")
def logged_in_dashboard(page):
    """
    Login using valid credentials.

    Returns:
        DashboardPage object
    """

    log.info(
        "Validating login credentials."
    )

    # Validate config values
    Config.validate()

    # Create LoginPage object
    lp = LoginPage(page)

    # Open login page
    lp.open_login_page()

    # Perform login
    lp.login(
        VALID_EMAIL,
        VALID_PASSWORD
    )

    # Wait for dashboard URL
    lp.wait_for_url_contains("dashboard")

    log.info(
        f"Login successful. URL={page.url}"
    )

    # Return DashboardPage object
    return DashboardPage(page)


# =============================================================================
# HOOK — SCREENSHOT ON FAILURE
# =============================================================================

@pytest.hookimpl(
    tryfirst=True,
    hookwrapper=True
)
def pytest_runtest_makereport(item, call):
    """
    Automatically capture screenshot when test fails.

    Also attaches screenshot to pytest-html report.
    """

    # Execute actual test
    outcome = yield

    # Get test result
    report = outcome.get_result()

    # -------------------------------------------------------------------------
    # CAPTURE SCREENSHOT ONLY FOR FAILED TESTS
    # -------------------------------------------------------------------------

    if report.when == "call" and report.failed:

        # Get Playwright page fixture
        pg = item.funcargs.get("page")

        # If page fixture not available
        if pg is None:

            log.warning(
                f"No page fixture found for: {item.nodeid}"
            )

            return

        # ---------------------------------------------------------------------
        # TAKE SCREENSHOT
        # ---------------------------------------------------------------------

        sm = ScreenshotManager(pg)

        # Create clean screenshot filename
        test_name = (
            item.nodeid
            .replace("::", "_")
            .replace("/", "_")
            .replace("\\", "_")
        )

        # Save screenshot
        screenshot_path = sm.take_screenshot(test_name)

        # ---------------------------------------------------------------------
        # LOG FAILURE DETAILS
        # ---------------------------------------------------------------------

        log.error(f"FAILED TEST : {item.nodeid}")

        log.error(f"URL : {pg.url}")

        if screenshot_path:

            log.error(
                f"Screenshot : {screenshot_path}"
            )

        # ---------------------------------------------------------------------
        # ATTACH SCREENSHOT TO HTML REPORT
        # ---------------------------------------------------------------------

        if screenshot_path:

            try:

                import base64
                import pytest_html

                # Convert image to base64
                with open(screenshot_path, "rb") as file:

                    encoded = base64.b64encode(
                        file.read()
                    ).decode()

                # Attach image
                extra = getattr(report, "extra", [])

                extra.append(
                    pytest_html.extras.png(encoded)
                )

                report.extra = extra

                log.info(
                    "Screenshot attached to HTML report."
                )

            except ImportError:

                log.debug(
                    "pytest-html plugin not installed."
                )

            except Exception as e:

                log.warning(
                    f"Could not attach screenshot: {e}"
                )


# =============================================================================
# HOOK — TEST STATUS LOGGING
# =============================================================================

def pytest_runtest_logreport(report):
    """
    Print simple PASS / FAIL / SKIP log after every test.
    """

    if report.when == "call":

        # ---------------------------------------------------------------------
        # TEST PASSED
        # ---------------------------------------------------------------------

        if report.passed:

            log.info(
                f"PASSED : {report.nodeid}"
            )

        # ---------------------------------------------------------------------
        # TEST FAILED
        # ---------------------------------------------------------------------

        elif report.failed:

            log.error(
                f"FAILED : {report.nodeid}"
            )

        # ---------------------------------------------------------------------
        # TEST SKIPPED
        # ---------------------------------------------------------------------

        elif report.skipped:

            log.warning(
                f"SKIPPED : {report.nodeid}"
            )