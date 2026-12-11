import pytest
from app.inventory import add_stock, low_stock, remove_stock


def make_stock():
    return {"pen": 10, "book": 2, "mug": 0}


@pytest.mark.core
def test_add_stock_new_item():
    assert add_stock(make_stock(), "lamp", 3)["lamp"] == 3


@pytest.mark.core
def test_remove_stock():
    assert remove_stock(make_stock(), "pen", 4)["pen"] == 6


@pytest.mark.core
def test_remove_more_than_held_raises():
    with pytest.raises(ValueError):
        remove_stock(make_stock(), "book", 3)


def test_add_stock_existing_item():
    assert add_stock(make_stock(), "pen", 5)["pen"] == 15


def test_remove_all_leaves_zero():
    assert remove_stock(make_stock(), "book", 2)["book"] == 0


def test_remove_unknown_item_raises():
    with pytest.raises(ValueError):
        remove_stock(make_stock(), "lamp", 1)


def test_non_positive_qty_raises():
    with pytest.raises(ValueError):
        add_stock(make_stock(), "pen", 0)
    with pytest.raises(ValueError):
        remove_stock(make_stock(), "pen", -1)


def test_low_stock():
    assert low_stock(make_stock(), 3) == ["book", "mug"]


def test_low_stock_none_low():
    assert low_stock({"pen": 10}, 5) == []
