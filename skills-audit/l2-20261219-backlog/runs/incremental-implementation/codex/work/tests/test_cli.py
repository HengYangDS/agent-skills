import pytest

from shop.cli import main


def test_default_prints_total(capsys):
    main(["shop"])

    assert capsys.readouterr().out == "1000\n"


def test_export_writes_order_and_prints_total(tmp_path, capsys):
    path = tmp_path / "orders.csv"
    main(["shop", "--export", str(path)])

    assert path.read_text(encoding="utf-8") == "quantity,unit_price\n2,500\n"
    assert capsys.readouterr().out == "1000\n"


def test_export_preserves_existing_file(tmp_path, capsys):
    path = tmp_path / "orders.csv"
    path.write_text("original", encoding="utf-8")

    with pytest.raises(SystemExit) as error:
        main(["shop", "--export", str(path)])

    assert error.value.code == 2
    assert str(path) in capsys.readouterr().err
    assert path.read_text(encoding="utf-8") == "original"
