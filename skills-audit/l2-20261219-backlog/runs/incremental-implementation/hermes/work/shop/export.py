import csv


def export_csv(orders, path):
    rows = list(orders)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        if rows and isinstance(rows[0], dict):
            writer.writerow(rows[0].keys())
            writer.writerows(row.values() for row in rows)
        elif rows:
            writer.writerow(("quantity", "price"))
            writer.writerows(rows)
