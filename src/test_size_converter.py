"""Checks for the size converter charts and matching rules."""
import size_charts as sc

def test_nike_mens_10():
    row, note = sc.pick_row(sc.rows_for("nike", "men"), 27.1)
    assert row["size"] == "10", row
    assert row["box_cm"] == "28"
    assert note == "match"

def test_between_sizes_up():
    row, note = sc.pick_row(sc.rows_for("newbalance", "men"), 27.1)
    assert row["size"] == "9.5", row
    assert note == "between"

def test_adidas_mens_10():
    row, note = sc.pick_row(sc.rows_for("adidas", "men"), 27.1)
    assert row["size"] == "10", row
    assert note == "match"

def test_known_nike_womens_8():
    cm = sc.cm_from_known("nike", "women", "8")
    assert cm == 24.5
    result = sc.convert_cm(cm, "women")
    assert result["nike"]["row"]["size"] == "8"
    assert result["adidas"]["row"]["size"] == "8"
    assert result["newbalance"]["row"]["size"] == "7.5"

def test_kids_nike_7y():
    row = sc.find_size(sc.rows_for("nike", "kids"), "7Y")
    assert row and row["cm"] == 24.6
    assert row["box_cm"] == "25"

def test_box_cm_is_not_foot_length():
    row = sc.find_size(sc.rows_for("nike", "men"), "10")
    assert row["cm"] != float(row["box_cm"])

if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
    print("all size converter checks passed")
