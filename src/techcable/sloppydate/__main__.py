import argparse
import locale
import textwrap
from typing import TYPE_CHECKING

import dateutil.parser
import dateutil.tz

if TYPE_CHECKING:
    import datetime

_UTC_OFFSET_SUFFIX = "+00:00"


def main() -> None:
    # pin locale, hopefully making results more consistent
    locale.setlocale(locale.LC_ALL, "en_US.UTF-8")

    parser = argparse.ArgumentParser(
        prog="sloppydate",
        description="Date-time parsing that works for my use cases.",
    )
    parser.add_argument("datetime_spec", help="The datetime to parse")
    parser.add_argument(
        "--tz",
        "--timezone",
        dest="default_timezone",
        default="local",
        help=textwrap.dedent("""
            The default timezone to use if none is specified.
            Use 'none' or 'ignore' to exclude timezone info from the result.
        """),
    )
    args = parser.parse_args()
    default_timezone: datetime.tzinfo | None
    ignore_tz = False
    match args.default_timezone:
        case "utc":
            default_timezone = dateutil.tz.UTC
        case "local":
            default_timezone = dateutil.tz.gettz()
        case "none" | "ignore":
            default_timezone = None
            ignore_tz = True
        case other_default:
            default_timezone = dateutil.tz.gettz(other_default)
    if default_timezone is None and not ignore_tz:
        raise RuntimeError(f"The `default_timezone` {args.default_timezone!r} could not be resolved")
    result = dateutil.parser.parse(
        args.datetime_spec,
        ignoretz=ignore_tz,
    )
    if result.tzinfo is None:
        if ignore_tz:
            pass  # don't add anything
        else:
            result = result.astimezone(default_timezone)
    else:
        assert not ignore_tz, f"Specified `ignoretz` but got a timezone anyway {result!r}"

    iso_formatted = result.isoformat()
    # shrink UTC offsets to use `Z`
    if iso_formatted.endswith(_UTC_OFFSET_SUFFIX):
        iso_formatted = iso_formatted.removesuffix(_UTC_OFFSET_SUFFIX) + "Z"

    # finally, print our result
    print(iso_formatted)


if __name__ == "__main__":
    main()
