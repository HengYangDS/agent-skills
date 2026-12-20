import argparse
import sys

from shop.export import export_csv
from shop.orders import order_total


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--export", metavar="PATH", help="Write orders to a new CSV file"
    )
    args = parser.parse_args(argv[1:])

    orders = [(2, 500)]
    if args.export is not None:
        try:
            export_csv(orders, args.export)
        except OSError as error:
            parser.error(f"--export: {error}")
    print(order_total(orders))


if __name__ == "__main__":
    main(sys.argv)
