"""
===============================================================================
LOGGER.PY → COMMON LOGGING UTILITY FOR ENTIRE FRAMEWORK
===============================================================================

Purpose:
--------
    -> This file creates and manages loggers for the automation framework.
    -> One log file shared across the entire test session.

===============================================================================
"""

import logging
from os import path, makedirs
from datetime import datetime


# =============================================================================
# CREATE LOGS FOLDER
# =============================================================================

# Current file location:
# utils/logger.py

CURRENT_DIR = path.dirname(path.abspath(__file__))

# Move to project root and create logs folder
LOGS_DIR = path.join(CURRENT_DIR, "..", "logs")

# Create logs folder if it does not exist
makedirs(LOGS_DIR, exist_ok=True)


# =============================================================================
# CREATE LOG FILE NAME
# =============================================================================

timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

LOG_FILE = path.join(
    LOGS_DIR,
    f"zen_portal_{timestamp}.log"
)


# =============================================================================
# LOG FORMAT
# =============================================================================

LOG_FORMAT = logging.Formatter(
    fmt="%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)


# =============================================================================
# GET LOGGER FUNCTION
# =============================================================================

def get_logger(name: str) -> logging.Logger:
    """
    Create and return a logger object.

    Parameters:
    -----------
    name : str
        Usually pass __name__

    Returns:
    --------
    logging.Logger
    """

    # Create logger using module name
    logger = logging.getLogger(name)

    # Set lowest logging level
    logger.setLevel(logging.DEBUG)

    # Prevent duplicate logs
    if not logger.handlers:

        # =====================================================================
        # CONSOLE HANDLER
        # =====================================================================

        # Shows logs in terminal/console

        console_handler = logging.StreamHandler()

        # Show INFO and above in console
        console_handler.setLevel(logging.INFO)

        # Apply common format
        console_handler.setFormatter(LOG_FORMAT)

        # Add console handler to logger
        logger.addHandler(console_handler)

        # =====================================================================
        # FILE HANDLER
        # =====================================================================

        # Saves logs into log file

        file_handler = logging.FileHandler(
            LOG_FILE,
            mode="a",
            encoding="utf-8"
        )

        # Save DEBUG and above in file
        file_handler.setLevel(logging.DEBUG)

        # Apply common format
        file_handler.setFormatter(LOG_FORMAT)

        # Add file handler to logger
        logger.addHandler(file_handler)

    # Return ready logger
    return logger