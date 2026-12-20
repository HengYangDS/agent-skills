import csv


def export_csv(orders, path):
    """Write an iterable of order mappings to path as CSV, one row per order."""
    rows = list(orders)
    if not rows:
        open(path, "w", newline="").close()
        return
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
