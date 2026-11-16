# -*- coding: utf-8 -*-
"""Extend DataApi lookup tables with societies the vendored lists omit."""

from __future__ import annotations

import os

# Offline floor. Alltrack (CISAC 786) is not in weso/CWR-DataApi
# cwr_society_code.csv. Generation and ``cwr_validate.py`` also pass every
# Society_Code_Map code through CWR_SOCIETY_CODE_MAP.
EXTRA_SOCIETY_CODES = ("786",)
SOCIETY_CODE_ENV = "CWR_SOCIETY_CODE_MAP"

_patched = False


def society_codes_from_env(raw: str | None = None) -> list[str]:
    """Return 3-digit society codes from ``CWR_SOCIETY_CODE_MAP``.

    The value is a comma-separated list of ``Society_Code_Map`` codes. Each
    code is zero-padded to the CWR affiliation field width.
    """
    if raw is None:
        raw = os.environ.get(SOCIETY_CODE_ENV, "")
    codes: list[str] = []
    for part in raw.split(","):
        part = part.strip()
        if part.isdigit():
            codes.append(str(int(part)).zfill(3))
    return codes


def patch_cwr_tables() -> None:
    """Append known society codes to CWRTables society_code before grammar load.

    Must run after the DataApi library is on sys.path and before the CWR
    decoder is imported, so lookup fields accept affiliations the vendored
    CSV omits (Alltrack 786, and any other ``Society_Code_Map`` code passed
    in ``CWR_SOCIETY_CODE_MAP``).
    """
    global _patched
    if _patched:
        return

    from data_cwr.accessor import CWRTables

    original = CWRTables.get_data
    extras = list(EXTRA_SOCIETY_CODES)
    extras.extend(society_codes_from_env())

    def get_data(self, file_id):
        data = original(self, file_id)
        if file_id == "society_code":
            for code in extras:
                if code not in data:
                    data.append(code)
        return data

    CWRTables.get_data = get_data
    _patched = True
