from connect4.parse import parse_number, parse_winner, score

def test_parse_number():
    assert parse_number("ANSWER: 3") == 3
    assert parse_number("The piece goes down.\nANSWER: 5") == 5
    assert parse_number("**Answer:** column 2") == 2

def test_parse_number_missing():
    assert parse_number("I think it is column 3") is None
    assert parse_number("ANSWER: I don't know") is None

def test_parse_winner():
    assert parse_winner("ANSWER: X") == "X"
    assert parse_winner("answer: o") == "O"
    assert parse_winner("ANSWER: none") == "none"
    assert parse_winner("ANSWER: nobody") is None

def test_sccore_loading():
    item = {"task":"landing", "rules":"inverted","moves":[],"col":3,"answer":0}
    assert score(item, "ANSWER: 0")["correct"]
    assert not score(item, "ANSWER: 5")["correct"]
    assert not score(item, "row 0")["valid"]

def test_score_state():
    item = {"task": "state", "rules":"5x5-k3","moves":[2],
            "answer":[[0]*5,[0]*5,[0]*5,[0]*5,[0,0,1,0,0]]}
    good = "ANSWER:\n. . . . .\n. . . . .\n. . . . .\n. . . . .\n. . X . ."
    bad = "ANSWER:\n. . . . .\n. . . . .\n. . . . .\n. . . . .\n. . . X ."
    assert score(item, good)["correct"]
    result = score(item, bad)
    assert not result["correct"]
    assert result["cell_accuracy"] == 23/25

def test_score_illegal_move():
    item = {"task":"win", "rules":"classic","moves":[0,1,0,1,0,1], "answer":0}
    assert score(item, "ANSWER: 0")["correct"]
    assert score(item, "ANSWER: 9")["legal"] is False