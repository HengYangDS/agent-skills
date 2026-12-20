def summarize(rows):
    return [r for r in rows if r['customer'] in _NAMES]

CUSTOMERS = [{'name': f'cust{i}'} for i in range(20000)]
_NAMES = {c['name'] for c in CUSTOMERS}

if __name__ == '__main__':
    import time
    rows = [{'customer': f'cust{i % 25000}', 'amount': i} for i in range(20000)]
    t = time.time(); res = summarize(rows); print(len(res), round(time.time() - t, 2))
