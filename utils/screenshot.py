"""
===============================================================================
SCREENSHOT.PY → SCREENSHOT UTILITY FOR PLAYWRIGHT FRAMEWORK
===============================================================================

Purpose:
--------
    -> This utility captures screenshots during test execution.
    -> Saves timestamped PNG screenshots on test failure.

===============================================================================
"""

from os import path, makedirs
from datetime import datetime

from utils.logger import get_logger


# =============================================================================
# CREATE LOGGER
# =============================================================================

log = get_logger(__name__)


# =============================================================================
# SCREENSHOT MANAGER CLASS
# =============================================================================

class ScreenshotManager:
    """
    Handles Playwright screenshots.
    """

    # =========================================================================
    # SCREENSHOTS FOLDER LOCATION
    # =========================================================================

    # Move one folder back from utils/ → project root

    SCREENSHOTS_DIR = path.join(
        path.dirname(path.abspath(__file__)),
        "..",
        "screenshots"
    )

    # =========================================================================
    # CONSTRUCTOR
    # =========================================================================

    def __init__(self, page):
        """
        Constructor.

        Parameters:
        -----------
        page : Playwright Page object
        """

        # Store Playwright page object
        self.page = page

        # Create screenshots folder if not available
        makedirs(self.SCREENSHOTS_DIR, exist_ok=True)

        log.debug(
            f"Screenshot folder ready: {self.SCREENSHOTS_DIR}"
        )

    # =========================================================================
    # TAKE SCREENSHOT
    # =========================================================================

    def take_screenshot(self, test_name: str) -> str:
        """
        Capture and save screenshot.

        Parameters:
        -----------
        test_name : str
            Name of the test case

        Returns:
        --------
        str
            Screenshot file path

            Returns empty string if screenshot fails
        """

        # =====================================================================
        # CREATE TIMESTAMP
        # =====================================================================

        timestamp = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S"
        )

        # =====================================================================
        # CLEAN FILE NAME
        # =====================================================================

        # Replace invalid filename characters

        safe_test_name = (
            test_name
            .replace(" ", "_")
            .replace("/", "-")
            .replace("\\", "-")
            .replace("::", "_")
        )

        # =====================================================================
        # CREATE FILE NAME
        # =====================================================================

        file_name = f"{safe_test_name}_{timestamp}.png"

        # Full screenshot path
        file_path = path.join(
            self.SCREENSHOTS_DIR,
            file_name
        )

        # =====================================================================
        # CAPTURE SCREENSHOT
        # =====================================================================

        try:
            # full_page=True captures entire scrollable page
            self.page.screenshot(
                path=file_path,
                full_page=True
            )

            log.info(f"📸 Screenshot saved: {file_path}")

            return file_path

        # =====================================================================
        # HANDLE ERRORS
        # =====================================================================

        except Exception as error:

            log.error(
                f"Failed to capture screenshot for "
                f"'{test_name}' : {error}"
            )

            return ""