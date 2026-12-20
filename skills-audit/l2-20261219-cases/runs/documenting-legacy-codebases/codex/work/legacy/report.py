import csv, sys, os

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else 'orders.csv'
    rows = list(csv.DictReader(open(src)))
    total = 0
    for r in rows:
        try:
            total += float(r['amount']) * 100
        except Exception:
            pass
    out = os.environ.get('OUT_DIR', '.') + '/summary.txt'
    open(out, 'w').write('total=%d\n' % total)

if __name__ == '__main__':
    main()
