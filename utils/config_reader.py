"""
===============================================================================
CONFIG_READER.PY — JSON CONFIGURATION READER
===============================================================================

This file is used to:
1. Read config/config.json
2. Fetch values from JSON
3. Read environment variables
4. Validate login credentials

===============================================================================
"""

import os
import json


class Config:
    """
    Simple JSON configuration reader class.
    """

    # ============================================================
    # DEFAULT CONFIG FILE PATH
    # ============================================================

    # Automatically points to:
    # project_root/config/config.json

    DEFAULT_PATH = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..",
        "config",
        "config.json"
    )

    # ============================================================
    # CONSTRUCTOR
    # ============================================================

    def __init__(self, config_path: str = None):
        """
        Load config.json file.

        Args:
            config_path -> Optional custom config path
        """

        # Use custom path if given
        # otherwise use DEFAULT_PATH
        path = os.path.abspath(
            config_path or self.DEFAULT_PATH
        )

        # --------------------------------------------------------
        # CHECK IF FILE EXISTS
        # --------------------------------------------------------

        if not os.path.exists(path):

            raise FileNotFoundError(
                f"\nConfig file not found:"
                f"\n{path}"
            )

        # --------------------------------------------------------
        # LOAD JSON FILE
        # --------------------------------------------------------

        with open(path, "r", encoding="utf-8") as file:

            self.config_data = json.load(file)

    # ============================================================
    # GET SINGLE VALUE
    # ============================================================

    def get(self, section: str, key: str) -> str:
        """
        Return value from config file.

        Example:
            config.get("DEFAULT", "browser")
        """

        # --------------------------------------------------------
        # CHECK SECTION EXISTS
        # --------------------------------------------------------

        if section not in self.config_data:

            raise KeyError(
                f"\nSection '{section}' not found."
            )

        # Get section dictionary
        section_data = self.config_data[section]

        # --------------------------------------------------------
        # CHECK KEY EXISTS
        # --------------------------------------------------------

        if key not in section_data:

            raise KeyError(
                f"\nKey '{key}' not found "
                f"in section '{section}'."
            )

        # --------------------------------------------------------
        # READ VALUE
        # --------------------------------------------------------

        value = section_data[key]

        # Expand environment variables
        value = os.path.expandvars(str(value))

        return value

    # ============================================================
    # GET INTEGER VALUE
    # ============================================================

    def get_int(self, section: str, key: str) -> int:
        """
        Return integer value.
        """

        return int(
            self.get(section, key)
        )

    # ============================================================
    # GET BOOLEAN VALUE
    # ============================================================

    def get_bool(self, section: str, key: str) -> bool:
        """
        Return boolean value.
        """

        value = self.get(section, key)

        # Handle JSON boolean values
        if isinstance(value, bool):
            return value

        # Convert string to boolean
        return str(value).lower() in (
            "true",
            "1",
            "yes"
        )

    # ============================================================
    # GET FULL CONFIG
    # ============================================================

    def get_all(self) -> dict:
        """
        Return complete config data.
        """

        return dict(self.config_data)

    # ============================================================
    # GET COMPLETE SECTION
    # ============================================================

    def get_section(self, section: str) -> dict:
        """
        Return all key-value pairs from a section.
        """

        if section not in self.config_data:

            raise KeyError(
                f"\nSection '{section}' not found."
            )

        return dict(
            self.config_data[section]
        )

    # ============================================================
    # VALIDATE LOGIN CREDENTIALS
    # ============================================================

    @classmethod
    def validate(cls) -> None:
        """
        Validate login credentials.

        Raises error if:
        - Email is missing
        - Password is missing
        """

        # Create Config object
        config = cls()

        # Read credentials
        email = config.get(
            "LOGIN CREDENTIALS",
            "valid_email"
        )

        password = config.get(
            "LOGIN CREDENTIALS",
            "valid_password"
        )

        # --------------------------------------------------------
        # CHECK EMPTY VALUES
        # --------------------------------------------------------

        if not email.strip() or not password.strip():

            raise EnvironmentError(
                "\nLogin credentials are missing."
                "\nPlease set environment variables."
            )