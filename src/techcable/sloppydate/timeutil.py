"""
Internal utilities for time.

Note that importing this file sets the locale.
"""

import locale
from datetime import datetime, tzinfo
from functools import cache


class TimeUtil:
    """
    Locale-dependent time utilities (most of them).

    This is not at the module level,
    so that initialization can be deferred until after the locale is pinned.
    This is much cleaner than pinning the locale during imports,
    as imports are expected to be side-effect free.
    """

    nowish: datetime
    localzone: tzinfo
    """
    The datetime dummy object used for timezone resolution.

    This is cached to ensure consistent results (not for performance).
    """
    valid_month_abbrev: list[str]
    valid_weekday_abbrev: list[str]

    def __init__(
        self,
        *,
        nowish: datetime | None = None,
        localzone: tzinfo | None = None,
    ) -> None:
        if nowish is None:
            nowish = datetime.now()
        self.nowish = nowish
        if localzone is None:
            localzone = self.nowish.astimezone().tzinfo
            if localzone is None:
                raise RuntimeError(f"Could not determine local timezone (using {nowish})")
        self.localzone = localzone
        self.valid_month_abbrev = [locale.nl_langinfo(getattr(locale, f"ABMON_{x}")) for x in range(1, 13)]
        self.valid_weekday_abbrev = [locale.nl_langinfo(getattr(locale, f"ABDAY_{x}")) for x in range(1, 8)]
