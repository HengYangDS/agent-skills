import sys
import argparse
from shop.orders import order_total
from shop.export import export_csv


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--export", metavar="PATH")
    args = parser.parse_args(argv[1:])
    orders = [(2, 500)]
    if args.export:
        export_csv(orders, args.export)
    print(order_total(orders))


if __name__ == '__main__':
    main(sys.argv)
