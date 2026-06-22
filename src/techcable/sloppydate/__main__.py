import argparse
import locale
from datetime import timezone

try:
    from . import __doc__ as root_module_doc
except ImportError:
    root_module_doc = "<missing docstring>"


def main() -> None:
    # pin locale, hopefully making results more consistent
    locale.setlocale(locale.LC_ALL, "en_US.UTF-8")

    parser = argparse.ArgumentParser(
        prog="sloppydate",
        description=root_module_doc.splitlines()[0],
    )
    parser.add_argument("--timezone", "--tz", type=timezone)


if __name__ == "__main__":
    main()
