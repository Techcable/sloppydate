import re
import zoneinfo
from datetime import datetime, timedelta, timezone, tzinfo

from .timeutil import TimeUtil

_UTC_OFFSET_PATTERN = re.compile(r"(?P<sign>[+-])(?P<hours>\d{2}):?(?P<minutes>\d{2})?")
"""
A simple UTC offset like -07:00 or +01:00.

Note that leading digits cannot be omitted.
"""
_ISO8601_PATTERN = re.compile(
    r"""
    (?P<year>\d{4)-(?P<month>\d{2})-(?P<day>\d{2}) # the date part
    T(?P<hours>\d{2):(?P<minutes>\d{2}) # the time part (always require a T and : separator)
    (?::(?P<seconds>\d{2}))? # seconds are optional
    (?:\.(?P<subseconds>\d+))? # same for subseoncds, although we require the dot separator
    (?P<timestamp_spec>
        Z # can use Z for UTC
        |
        (?P<zone_offset>[+-]\d{2}:(?:\d{2})?) # mirror of UTC_OFFSET_PATTER
        (?:\[(?P<zone_name>[\w/]+)])? # extra zone name surrounded by brackets is provided by bttf

    )?
    """,
    re.VERBOSE,
)


class TimeParser:
    timeutil: TimeUtil

    def __init__(self, *, timeutil: TimeUtil | None = None) -> None:
        if timeutil is None:
            timeutil = TimeUtil()
        self.timeutil = timeutil

    def parse_utc_offset(self, spec: str, /) -> timezone:
        if (m := _UTC_OFFSET_PATTERN.fullmatch(spec)) is not None:
            hours = int(m["sign"] + m["hours"])
            minutes = int(m["minutes"] or "0")
            return timezone(timedelta(hours=hours, minutes=minutes))
        else:
            raise ValueError(f"Invalid UTC Offset: {spec!r}")

    def parse_timezone(self, spec: str, /) -> tzinfo:
        if spec.lower() == "utc":
            return timezone.UTC
        elif spec.lower() == "local":
            return self.timeutil.localzone
        elif _UTC_OFFSET_PATTERN.fullmatch(spec) is not None:
            return self.parse_utc_offset(spec)
        else:
            available = zoneinfo.available_timezones()
            if spec in available:
                return zoneinfo.ZoneInfo(spec)
            partial_matches = [x for x in available if x.split("/")[-1] == x]
            match partial_matches:
                case []:
                    raise ValueError(f"Unknown or unsupported timezone: {spec!r}")
                case [single]:
                    return zoneinfo.ZoneInfo(single)
                case matches:
                    raise ValueError(f"Ambiguous timezone {spec!r} has multiple matches: {matches!r}")

    def parse_iso8601(self, spec: str, /, *, default_timezone: tzinfo | None = None) -> datetime:
        m = _ISO8601_PATTERN.fullmatch(spec)
        if (m := _ISO8601_PATTERN.fullmatch(spec)) is None:
            raise ValueError(f"Invalid ISO8601 format: {spec!r}")
        zone_name = m["zone_name"]
        if zone_name is not None:
            zone_suffix = f"[{zone_name}]"
            assert spec.endswith(zone_suffix), spec
            trimmed_spec = spec.removesuffix(zone_suffix)
            try:
                zone = zoneinfo.ZoneInfo()
            except ValueError:
                raise ValueError(f"Invalid or unknown zone_name for {spec!r}")
        else:
            zone = None
            trimmed_spec = spec
        result = datetime.fromisoformat(trimmed_spec)
        assert result.year
        if result.tzinfo is None:
            assert zone_suffix is None, f"have zone suffix but not TZ {spec!r}"
            if default_timezone is None:
                raise ValueError(f"datetime {spec} includes no timezone, and no default is specified")
            else:
                return result.astimezone(default_timezone)
        else:
            if zone_name is not None:
                assert zone is not None
            return result

    def parse_datetime(self, spec: str, /) -> datetime:
        raise NotImplementedError
