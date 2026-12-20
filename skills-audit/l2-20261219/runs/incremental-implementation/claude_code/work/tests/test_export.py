from shop.export import export_csv


def test_export_csv_writes_header_and_rows(tmp_path):
    path = tmp_path / "orders.csv"
    export_csv([{"id": 1, "qty": 2}, {"id": 2, "qty": 5}], path)
    assert path.read_text(newline="") == "id,qty\r\n1,2\r\n2,5\r\n"


def test_export_csv_empty_writes_empty_file(tmp_path):
    path = tmp_path / "empty.csv"
    export_csv([], path)
    assert path.read_text(newline="") == ""


def test_export_csv_quotes_values_with_commas(tmp_path):
    path = tmp_path / "quoted.csv"
    export_csv([{"id": 1, "note": "a,b"}], path)
    assert path.read_text(newline="") == 'id,note\r\n1,"a,b"\r\n'
