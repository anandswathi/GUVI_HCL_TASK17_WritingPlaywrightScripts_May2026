"""
===============================================================================
BASE_PAGE.PY — BASE PAGE FOR PLAYWRIGHT PAGE OBJECTS
===============================================================================

    -> Playwright equivalent of the Selenium BasePage.

    -> All other page classes inherit from this BasePage.
===============================================================================
"""

import re
from playwright.sync_api import (
    Page,
    expect,
    TimeoutError as PlaywrightTimeout
)

from utils.logger import get_logger
from utils.config_reader import Config


# ============================================================
# READ CONFIG VALUES
# ============================================================

config = Config()

# Default timeout from config.json
DEFAULT_TIMEOUT = config.get_int("DEFAULT", "timeout")

# Small timeout for quick checks
TIMEOUT_INTERVAL = config.get_int(
    "DEFAULT",
    "timeout_interval"
)


class BasePage:
    """
    Base class for all Page Object classes.
    """

    # ============================================================
    # CONSTRUCTOR
    # ============================================================

    def __init__(
        self,
        page: Page,
        timeout: int = DEFAULT_TIMEOUT
    ):
        """
        Initialize BasePage.

        Args:
            page    -> Playwright page object
            timeout -> Default timeout in milliseconds
        """

        self.page = page
        self.timeout = timeout

        # Create logger
        self.log = get_logger(
            self.__class__.__module__
        )

    # ============================================================
    # PAGE NAVIGATION METHODS
    # ============================================================

    def open(self, url: str) -> None:
        """
        Open a URL in browser.
        """

        self.log.info(
            f"Opening URL: {url}"
        )

        self.page.goto(
            url,
            wait_until="domcontentloaded"
        )

    def get_current_url(self) -> str:
        """
        Return current browser URL.
        """

        current_url = self.page.url

        self.log.debug(
            f"Current URL: {current_url}"
        )

        return current_url

    def get_page_title(self) -> str:
        """
        Return page title.
        """

        title = self.page.title()

        self.log.debug(
            f"Page Title: {title}"
        )

        return title

    def refresh_page(self) -> None:
        """
        Refresh current page.
        """

        self.log.info(
            "Refreshing current page."
        )

        self.page.reload(
            wait_until="domcontentloaded"
        )

    # ============================================================
    # LOCATOR METHOD
    # ============================================================

    def get_locator(self, xpath: str):
        """
        Convert XPath string into Playwright locator.
        """

        return self.page.locator(
            f"xpath={xpath}"
        )

    # ============================================================
    # WAIT METHODS
    # ============================================================

    def wait_for_visible(self, xpath: str):
        """
        Wait until element becomes visible.
        """

        self.log.info(
            f"Waiting for element visibility."
        )

        try:
            locator = self.get_locator(xpath)

            expect(locator).to_be_visible(
                timeout=self.timeout
            )

            self.log.info(
                "Element is visible."
            )

            return locator

        except PlaywrightTimeout:

            self.log.error(
                f"Element not visible within "
                f"{self.timeout} ms"
            )

            raise

    def wait_for_enabled(self, xpath: str):
        """
        Wait until element becomes enabled.
        """

        self.log.info(
            "Waiting for element to become enabled."
        )

        try:
            locator = self.get_locator(xpath)

            expect(locator).to_be_enabled(
                timeout=self.timeout
            )

            self.log.info(
                "Element is enabled."
            )

            return locator

        except PlaywrightTimeout:

            self.log.error(
                f"Element not enabled within "
                f"{self.timeout} ms"
            )

            raise

    def wait_for_attached(self, xpath: str):
        """
        Wait until element is attached to DOM.
        """

        self.log.info(
            "Waiting for element to attach to DOM."
        )

        try:
            locator = self.get_locator(xpath)

            expect(locator).to_be_attached(
                timeout=self.timeout
            )

            self.log.info(
                "Element attached successfully."
            )

            return locator

        except PlaywrightTimeout:

            self.log.error(
                f"Element not attached within "
                f"{self.timeout} ms"
            )

            raise

    def wait_for_url_contains(self, text: str, timeout=DEFAULT_TIMEOUT) -> bool:
        """
        Wait until URL contains given text.

        Returns:
            True  -> URL matched
            False -> Timeout happened
        """

        self.log.info(
            f"Waiting for URL to contain: {text}"
        )

        try:
            # Convert partial URL into regex pattern
            url_pattern = re.compile(f".*{text}.*")

            # Wait until URL matches the pattern
            expect(self.page).to_have_url(
                url_pattern,
                timeout=timeout
            )

            self.log.info("URL matched successfully.")

            return True

        except PlaywrightTimeout:

            self.log.warning(
                f"URL did not contain '{text}' "
                f"within timeout."
            )

            return False

    # ============================================================
    # ELEMENT ACTION METHODS
    # ============================================================

    def click(self, xpath: str) -> None:
        """
        Click an element.
        """

        self.log.info(
            f"Clicking element: {xpath}"
        )

        # Wait until element becomes visible
        locator = self.wait_for_visible(xpath)

        # Click element
        locator.click(timeout=self.timeout)

        self.log.info(
            "Element clicked successfully."
        )

    def type_text(self, xpath: str, text: str) -> None:
        """
        Enter text into input field.
        """

        # Hide password in logs
        if "password" in xpath.lower():
            display_text = "*" * len(text)
        else:
            display_text = text

        self.log.info(
            f"Typing text: {display_text}"
        )

        # Wait until field is visible
        locator = self.wait_for_visible(xpath)

        # Clear existing text
        locator.fill("")

        # Enter new text
        locator.fill(text)

        self.log.info(
            "Text entered successfully."
        )

    # ============================================================
    # GET DATA METHODS
    # ============================================================

    def get_text(self, xpath: str) -> str:
        """
        Return element text.
        """

        locator = self.wait_for_visible(xpath)

        text = locator.inner_text().strip()

        self.log.info(
            f"Element text: {text}"
        )

        return text

    def get_input_value(self, xpath: str) -> str:
        """
        Return input field value.
        """

        locator = self.wait_for_attached(xpath)

        value = locator.input_value()

        self.log.info(
            f"Input value: {value}"
        )

        return value

    def get_attribute(
        self,
        xpath: str,
        attribute: str
    ) -> str:
        """
        Return element attribute value.
        """

        locator = self.wait_for_attached(xpath)

        value = locator.get_attribute(attribute)

        self.log.info(
            f"Attribute value: {value}"
        )

        return value

    # ============================================================
    # BOOLEAN CHECK METHODS
    # ============================================================

    def is_element_visible(self, xpath: str) -> bool:
        """
        Check whether element is visible.
        """

        try:
            locator = self.get_locator(xpath)

            expect(locator).to_be_visible(
                timeout=TIMEOUT_INTERVAL
            )

            return True

        except (PlaywrightTimeout, AssertionError):
            return False

    def is_element_enabled(self, xpath: str) -> bool:
        """
        Check whether element is enabled.
        """

        try:
            locator = self.get_locator(xpath)

            expect(locator).to_be_enabled(
                timeout=TIMEOUT_INTERVAL
            )

            return True

        except (PlaywrightTimeout, AssertionError):
            return False