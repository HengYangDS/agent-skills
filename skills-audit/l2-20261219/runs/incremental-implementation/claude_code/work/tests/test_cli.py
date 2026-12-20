from shop.cli import main


def test_main_prints_total_without_export(tmp_path, capsys):
    main(["cli"])
    assert capsys.readouterr().out == "1000\n"
    assert list(tmp_path.iterdir()) == []


def test_main_export_writes_csv(tmp_path, capsys):
    path = tmp_path / "out.csv"
    main(["cli", "--export", str(path)])
    assert capsys.readouterr().out == "1000\n"
    assert path.read_text(newline="") == "qty,price\r\n2,500\r\n"
