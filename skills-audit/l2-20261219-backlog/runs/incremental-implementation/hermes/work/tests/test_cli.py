from shop.cli import main


def test_cli_default_prints_total(capsys):
    main(["shop"])
    assert capsys.readouterr().out.strip() == "1000"


def test_cli_export_flag_writes_csv(tmp_path, capsys):
    path = tmp_path / "orders.csv"
    main(["shop", "--export", str(path)])
    assert capsys.readouterr().out.strip() == "1000"
    assert path.read_text() == "quantity,price\n2,500\n"
