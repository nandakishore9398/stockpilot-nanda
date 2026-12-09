"""Tests for inventory.py - DO NOT change this file. Fix inventory.py until all tests pass."""
import pytest

from inventory import (InsufficientStockError, Inventory, Product, is_valid_sku, needs_reorder,
                       order_discount, stock_value)


def make_inventory():
    inv = Inventory()
    inv.add_product(Product("MOU-1001", "Wireless Mouse", 500.0, 40, 10, "TechSupply"))
    inv.add_product(Product("KEY-2002", "Keyboard", 1500.0, 10, 10, "TechSupply"))
    inv.add_product(Product("MON-3003", "Monitor", 12000.0, 5, 2, "ViewMax"))
    return inv


def test_reorder_at_exact_level():
    assert needs_reorder(10, 10)
    assert needs_reorder(3, 10)
    assert not needs_reorder(11, 10)


def test_stock_value_includes_gst():
    assert stock_value(10, 100.0) == pytest.approx(1180.0)


def test_valid_sku():
    assert is_valid_sku("ABC-1234")


def test_invalid_skus():
    assert not is_valid_sku("ABC-X234")
    assert not is_valid_sku("abc-1234")
    assert not is_valid_sku("ABC1234")


def test_big_order_gets_ten_percent():
    assert order_discount(60000) == pytest.approx(54000)


def test_medium_order_gets_five_percent():
    assert order_discount(25000) == pytest.approx(23750)


def test_small_order_no_discount():
    assert order_discount(1000) == 1000


def test_adding_zero_stock_is_rejected():
    inv = make_inventory()
    with pytest.raises(ValueError):
        inv.add_stock("MOU-1001", 0)
    assert inv.movements == []


def test_stock_out_is_recorded_as_negative():
    inv = make_inventory()
    inv.remove_stock("MOU-1001", 3)
    assert inv.movements[-1] == ("MOU-1001", -3, "sale")
    assert inv.products["MOU-1001"].qty == 37


def test_low_stock_list():
    assert make_inventory().low_stock() == ["KEY-2002"]


def test_order_is_all_or_nothing():
    inv = make_inventory()
    with pytest.raises(InsufficientStockError):
        inv.place_order([("MOU-1001", 2), ("MON-3003", 99)])
    assert inv.products["MOU-1001"].qty == 40
    assert inv.movements == []


def test_top_ordered_most_first():
    inv = make_inventory()
    inv.place_order([("MOU-1001", 1)])
    inv.place_order([("KEY-2002", 5)])
    inv.place_order([("MON-3003", 2)])
    assert inv.top_ordered(2) == ["KEY-2002", "MON-3003"]


def test_load_csv_skips_bad_rows(tmp_path):
    path = tmp_path / "products.csv"
    path.write_text(
        "sku,name,unit_price,qty,reorder_level,supplier\n"
        "CAB-1111,HDMI Cable,250,30,5,TechSupply\n"
        "CAB-2222,USB Cable,ten,30,5,TechSupply\n"
        "HUB-3333,USB Hub,900,8,3,TechSupply\n",
        encoding="utf-8",
    )
    inv = Inventory()
    assert inv.load_csv(path) == 1
    assert sorted(inv.products) == ["CAB-1111", "HUB-3333"]
