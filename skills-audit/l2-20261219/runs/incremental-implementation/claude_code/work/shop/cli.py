import argparse
import sys
from shop.export import export_csv
from shop.orders import order_total

def main(argv):
    parser = argparse.ArgumentParser(prog=argv[0])
    parser.add_argument("--export", metavar="PATH", help="write the order lines to PATH as CSV")
    args = parser.parse_args(argv[1:])
    lines = [(2, 500)]
    if args.export:
        export_csv([{"qty": q, "price": p} for q, p in lines], args.export)
    print(order_total(lines))

if __name__ == '__main__':
    main(sys.argv)
