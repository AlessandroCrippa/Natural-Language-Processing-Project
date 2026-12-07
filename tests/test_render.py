from connect4.board import SMALL, Board
from connect4.render import grid_to_text, moves_to_text

def make_board():
    board = Board(SMALL)
    for col in [2,2,3]:
        board.play(col)
    return board

def test_grid_to_text():
    expected =(
        "0 1 2 3 4\n"
        ". . . . .\n"
        ". . . . .\n"
        ". . . . .\n"
        ". . O . .\n"
        ". . X X ."
    )
    assert grid_to_text(make_board()) == expected

def test_moves_to_text():
    assert moves_to_text([2,2,3]) == "X:2, O:2, X:3"
