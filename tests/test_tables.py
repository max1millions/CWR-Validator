# -*- coding: utf-8 -*-

from cwr_validator.tables import EXTRA_SOCIETY_CODES, society_codes_from_env


def test_alltrack_society_is_extended():
    assert "786" in EXTRA_SOCIETY_CODES


def test_society_codes_from_env_are_zero_padded():
    assert society_codes_from_env("786,283,10") == ["786", "283", "010"]


def test_society_codes_from_env_skips_blanks():
    assert society_codes_from_env(" ,786,") == ["786"]
