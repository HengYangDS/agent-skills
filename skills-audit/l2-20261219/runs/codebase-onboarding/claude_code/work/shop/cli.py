import sys
from shop.orders import place_order

def main(argv):
    order = place_order(argv[1], [(1, 1000)])
    print(order['total'])

if __name__ == '__main__':
    main(sys.argv)
