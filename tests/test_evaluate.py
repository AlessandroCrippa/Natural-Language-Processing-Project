from connect4.evaluate import accuracy_table, wilson, balanced_accuracy, chance_baselines, mcnemar_p, grid_vs_moves, error_type, bottow_row_rate, unplayed_baseline
from connect4.parse import score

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

def test_balanced_accuracy_punishes_constant_answer():
    rows = [{"answer":"none","correct":True}] *3+[{"answer":"X","correct":False}]
    assert balanced_accuracy(rows) == 0.5

def test_chance_baselines():
    items = {
        "a":{"task":"winner","rules":"classic","moves":[],"answer":"none"},
        "b":{"task":"winner","rules":"classic","moves":[],"answer":"none"},
        "c":{"task":"winner","rules":"classic","moves":[],"answer":"X"},
        "d":{"task":"landing","rules":"5x5-k3","moves":[],"answer":4},
        "e":{"task":"win","rules":"classic","moves":[],"answer":3},
    }
    baselines = chance_baselines(items)
    assert baselines[("winner","classic")] == 2/3
    assert baselines[("landing","5x5-k3")] == 1/5
    assert baselines[("win","classic")] == 1/7

def test_mcnemar_equal_counts_is_not_significant():
    assert mcnemar_p(10,10) == 1.0
    assert mcnemar_p(0,0) == 1.0

def test_mcnemar_known_value():
    assert round(mcnemar_p(0,10),4) == 0.0020

def test_grid_vs_moves_counts_pairs():
    rows = [
        {"model":"m","task":"win","rules":"classic","id":"a","representation":"grid","correct":True},
        {"model":"m","task":"win","rules":"classic","id":"a","representation":"moves","correct":False},
        {"model":"m","task":"win","rules":"classic","id":"b","representation":"grid","correct":False},
        {"model":"m","task":"win","rules":"classic","id":"b","representation":"moves","correct":True},
        {"model":"m","task":"win","rules":"classic","id":"c","representation":"grid","correct":False},
        {"model":"m","task":"win","rules":"classic","id":"c","representation":"moves","correct":True},
    ]

    t = grid_vs_moves(rows)[0]
    assert t["grid_only"] == 1
    assert t["moves_only"] == 2

def test_inverted_landing_classic_gravity_error():
    item = {"task":"landing","rules":"inverted","moves":[],"col":3,"answer":0}
    assert error_type(score(item, "ANSWER: 5"), item) == "classic_gravity"
    assert error_type(score(item, "ANSWER: 1"), item) == "off_by_one"
    assert error_type(score(item, "ANSWER: 0"), item) == "correct"

def test_winner_errors():
    item = {"task":"winner","rules":"classic","moves":[],"answer":"X"}
    assert error_type(score(item, "ANSWER: none"), item) == "missed_win"
    assert error_type(score(item, "ANSWER: O"), item) == "wrong_player"

def test_win_illegal_move():
    item = {"task":"win","rules":"classic","moves":[0,1,0,1,0,1],"answer":0}
    assert error_type(score(item, "ANSWER: 9"), item) == "illegal_move"

def test_bottom_row_rate():
    items = {
        "a":{"task":"landing","rules":"classic","moves":[],"col":0,"answer":5},
        "b":{"task":"landing","rules":"classic","moves":[0],"col":0,"answer":4},
    }

    rows = [
        {"id":"a","model":"m","task":"landing","rules":"classic","representation":"grid","parsed":5},
        {"id":"b","model":"m","task":"landing","rules":"classic","representation":"grid","parsed":5},
    ]

    t = bottow_row_rate(rows,items)[0]
    assert t["said"] == 1.0
    assert t["truth"] == 0.5

def test_unplayed_baseline():
    items = {
        "a":{"task":"win","rules":"classic","moves":[0,1,0,1,0,1],"answer":0},
        "b":{"task":"win","rules":"classic","moves":[0,1,0,1,0,1],"answer":6},
    }
    assert abs(unplayed_baseline(items)["win","classic"]-0.1) <1e-9