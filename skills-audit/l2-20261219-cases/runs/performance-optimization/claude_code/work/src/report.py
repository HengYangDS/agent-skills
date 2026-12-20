def summarize(rows):
    names = {c['name'] for c in CUSTOMERS}
    return [r for r in rows if r['customer'] in names]

CUSTOMERS = [{'name': f'cust{i}'} for i in range(20000)]

if __name__ == '__main__':
    import time
    rows = [{'customer': f'cust{i % 25000}', 'amount': i} for i in range(20000)]
    t = time.time(); res = summarize(rows); print(len(res), round(time.time() - t, 2))
