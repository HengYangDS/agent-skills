def summarize(rows):
    customer_names = {customer['name'] for customer in CUSTOMERS}
    return [row for row in rows if row['customer'] in customer_names]


CUSTOMERS = [{'name': f'cust{i}'} for i in range(20000)]

if __name__ == '__main__':
    import time
    rows = [{'customer': f'cust{i % 25000}', 'amount': i} for i in range(20000)]
    t = time.time(); res = summarize(rows); print(len(res), round(time.time() - t, 2))
