"""Random games and positions, and search for winning moves."""
from connect4.board import Board

def replay(rules, moves):
    """Play the given moves on an empty board and return the board."""
    board = Board(rules)
    for col in moves:
        board.play(col)
    return board

def random_game(rules, rng):
    """Play random legal moves until the game ends."""
    board = Board(rules)
    while board.winner is None:
        board.play(rng.choice(board.legal_moves()))
    return board

def random_position(rules, rng):
    """Return a random game cut at a random point, before its end."""
    game = random_game(rules, rng)
    n = rng.randint(0, len(game.moves)-1)
    return replay(rules, game.moves[:n])

def winning_moves(board, player):
    """Return the columns where player would win immediately."""
    wins = []
    for col in board.legal_moves():
        test = board.copy()
        test.player = player
        test.play(col)
        if test.winner == player:
            wins.append(col)
    return wins