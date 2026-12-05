import random

from connect4.board import CLASSIC, INVERTED, SMALL
from connect4.positions import random_game, random_position, replay, winning_moves

def test_replay():
    board = replay(CLASSIC, [3,3,4])
    assert board.moves == [3,3,4]
    assert board.player == 2

def test_random_game_ends():
    game = random_game(SMALL, random.Random(0))
    assert game.winner is not None

def test_random_position_is_ongoing():
    rng = random.Random(0)
    for _ in range(50):
        assert random_position(CLASSIC, rng).winner is None

def test_same_seed_same_game():
    a = random_game(CLASSIC, random.Random(42))
    b = random_game(CLASSIC, random.Random(42))
    assert a.moves == b.moves

def test_winning_moves():
    board = replay(CLASSIC, [0,1,0,1,0,1])
    assert winning_moves(board,1) == [0]
    assert winning_moves(board,2) == [1]

def test_winning_moves_inverted():
    board = replay(INVERTED, [0,1,0,1,0,1])
    assert winning_moves(board,1) == [0]

def test_no_winning_moves_at_start():
    assert winning_moves(replay(CLASSIC, []),1) == []