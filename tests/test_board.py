import pytest

from connect4.board import CLASSIC, INVERTED, SMALL, Board, Rules

def play_all(rules, moves):
    board = Board(rules)
    for col in moves:
        board.play(col)
    return board

def test_vertical_win():
    assert play_all(CLASSIC, [0,1,0,1,0,1,0]).winner == 1

def test_horizontal_win():
    assert play_all(CLASSIC, [0,0,1,1,2,2,3]).winner == 1

def test_diagonal_wins():
    assert play_all(CLASSIC, [0,1,1,2,2,3,2,3,3,6,3]).winner == 1
    assert play_all(CLASSIC, [6,5,5,4,4,3,4,3,3,0,3]).winner == 1

def test_no_winner_yet():
    assert play_all(CLASSIC, [0,1,0,1,0,1]).winner is None

def test_inverted_gravity():
    board = play_all(INVERTED, [3,3])
    assert board.grid[0][3] == 1
    assert board.grid[1][3] == 2

def test_small_board_wins_with_three():
    assert play_all(SMALL, [0,1,0,1,0]).winner == 1

def test_full_column():
    board = play_all(CLASSIC, [0,0,0,0,0,0])
    assert 0 not in board.legal_moves()
    with pytest.raises(ValueError):
        board.play(0)

def test_draw():
    tiny = Rules(rows=2, cols=2, k=3, name="tiny")
    assert play_all(tiny, [0,1,0,1]).winner == 0

def test_no_moves_after_win():
    board = play_all(CLASSIC, [0,1,0,1,0,1,0])
    with pytest.raises(ValueError):
        board.play(2)