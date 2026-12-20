import csv

from shop.export import export_csv


def test_export_csv(tmp_path):
    path = tmp_path / "orders.csv"
    export_csv([(2, 500), (1, 125)], path)

    with path.open(encoding="utf-8", newline="") as output:
        assert list(csv.reader(output)) == [
            ["quantity", "unit_price"],
            ["2", "500"],
            ["1", "125"],
        ]


def test_empty_export_has_only_the_header(tmp_path):
    path = tmp_path / "orders.csv"
    export_csv([], path)

    assert path.read_text(encoding="utf-8") == "quantity,unit_price\n"
