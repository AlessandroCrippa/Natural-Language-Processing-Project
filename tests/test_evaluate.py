from connect4.evaluate import accuracy_table, wilson

def test_wilson_known_values():
    low, high = wilson(8,10)
    assert round(low,3) == 0.490
    assert round(high,3) == 0.943

def test_wilson_stays_between_0_and_1():
    assert wilson(0,10)[0] == 0.0
    assert wilson(10,10)[1] == 1.0

def make_row(correct, rep="grid"):
    return{"model":"m","task":"landing","rules":"classic","representation":rep,"correct":correct,"valid":True}

def test_accuracy_table_groups():
    rows = [make_row(True), make_row(False), make_row(True,"moves")]
    table = accuracy_table(rows)
    assert len(table) == 2
    grid = [t for t in table if t["representation"] == "grid"][0]
    assert grid["n"] == 2
    assert grid["accuracy"] == 0.5