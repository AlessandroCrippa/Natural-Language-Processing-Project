from connect4.board import SMALL, Board
from connect4.render import grid_to_text, moves_to_text, text_to_grid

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

def test_text_to_grid_roundtrip():
    board = make_board()
    assert text_to_grid(grid_to_text(board),5,5) == board.grid

def test_text_to_grid_with_chatter():
    answer = "Sure! Here is the board:\n" +grid_to_text(make_board()) + "\nHope it helps."
    assert text_to_grid(answer,5,5) == make_board().grid

def test_text_to_grid_fails_on_garbage():
    assert text_to_grid("I think X wins",5,5) is None