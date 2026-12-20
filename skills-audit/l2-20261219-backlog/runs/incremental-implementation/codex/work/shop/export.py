import csv


def export_csv(orders, path):
    """Write (quantity, unit_price) pairs to a new UTF-8 CSV file."""
    with open(path, "x", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(("quantity", "unit_price"))
        writer.writerows(orders)
