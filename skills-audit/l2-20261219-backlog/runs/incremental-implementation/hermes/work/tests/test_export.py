import csv

from shop.export import export_csv


def test_export_csv_tuples(tmp_path):
    path = tmp_path / "orders.csv"
    export_csv([(2, 500), (1, 250)], path)
    with open(path, newline="") as f:
        assert list(csv.reader(f)) == [
            ["quantity", "price"],
            ["2", "500"],
            ["1", "250"],
        ]


def test_export_csv_dicts(tmp_path):
    path = tmp_path / "orders.csv"
    export_csv([{"id": 1, "total": 1000}], path)
    with open(path, newline="") as f:
        assert list(csv.reader(f)) == [["id", "total"], ["1", "1000"]]


def test_export_csv_empty(tmp_path):
    path = tmp_path / "orders.csv"
    export_csv([], path)
    assert path.read_text() == ""
