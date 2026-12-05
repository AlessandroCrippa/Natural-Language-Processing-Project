import random

from connect4.board import CLASSIC, INVERTED, SMALL
from connect4.datasets import make_items
from connect4.positions import replay, winning_moves

def test_landing_answer_are_right():
    for item in make_items("landing", INVERTED, 30, random.Random(0)):
        board = replay(INVERTED, item["moves"])
        assert board.landing_row(item["col"]) == item["answer"]

def test_state_answer_is_the_grid():
    for item in make_items("state", SMALL, 30, random.Random(0)):
        assert replay(SMALL, item["moves"]).grid == item["answer"]

def test_win_puzzles_have_one_solution():
    for item in make_items("win", CLASSIC, 20, random.Random(0)):
        board = replay(CLASSIC, item["moves"])
        assert winning_moves(board, board.player) == [item["answer"]]

def test_no_duplicates():
    items = make_items("winner", SMALL, 50, random.Random(0))
    assert len(set(str(i["moves"]) for i in items)) == 50

def test_same_seed_same_data():
    a = make_items("block", CLASSIC, 10, random.Random(1))
    b = make_items("block", CLASSIC, 10, random.Random(1))
    assert a == b