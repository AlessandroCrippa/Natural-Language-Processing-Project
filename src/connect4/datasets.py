"""Generation of five datasets (one jsonl file per task in data/)."""
import json
import random
from pathlib import Path

from connect4.board import CLASSIC, INVERTED, SMALL
from connect4.positions import random_game, random_position, winning_moves

VARIANTS = [CLASSIC, SMALL, INVERTED]
TASKS = ["landing", "winner", "state", "win", "block"]
WINNER_NAMES = {0:"none", 1:"X", 2:"O"}
CELL_NAMES = {0:"empty", 1:"X",2:"O"}

def landing_item(rules, rng):
    """Make a landing item with a position, a legal column and the row where the piece lands."""
    board = random_position(rules, rng)
    col = rng.choice(board.legal_moves())
    return {"moves":board.moves, "col":col, "answer":board.landing_row(col)}

def winner_item(rules, rng):
    """Make a winner item: half from finished games, half from games in progress."""
    if rng.random() < 0.5:
        board = random_game(rules, rng)
    else:
        board = random_position(rules, rng)
    winner = board.winner if board.winner is not None else 0
    return {"moves":board.moves, "answer":WINNER_NAMES[winner]}

def state_item(rules, rng):
    """Make a state item: a cell whose content is X, O or empty with equal probability."""
    while True:    
        board = random_position(rules, rng)
        target = rng.choice([0,1,2])
        # empty cells are always landing cells, so they are next to pieces
        if target == 0:
            col = rng.choice(board.legal_moves())
            row = board.landing_row(col)
            return {"moves":board.moves,"row":row,"col":col,"answer":"empty"}
        cells = []
        for row in range(rules.rows):
            for col in range(rules.cols):
                if board.grid[row][col] == target:
                    cells.append((row,col))
        if cells:
            row, col = rng.choice(cells)
            return {"moves":board.moves,"row":row,"col":col,"answer":CELL_NAMES[target]}

def puzzle_item(rules, rng, kind):
    """Make a win or block item with exactly one solution."""
    while True: 
        board = random_position(rules, rng)
        opponent = 2 if board.player == 1 else 1
        mine = winning_moves(board, board.player)
        theirs = winning_moves(board, opponent)
        if kind == "win" and len(mine) == 1:
            return {"moves":board.moves, "answer":mine[0]}
        if kind == "block" and len(mine) == 0 and len(theirs) == 1:
            return {"moves":board.moves, "answer":theirs[0]}

def make_items(task, rules, n, rng):
    """Generate n distinct items of a task for one rule variant."""
    items = []
    seen = set()
    while len(items) < n: 
        if task == "landing":
            item = landing_item(rules, rng)
        elif task == "winner":
            item = winner_item(rules, rng)
        elif task == "state":
            item = state_item(rules, rng)
        else: 
            item = puzzle_item(rules, rng, task)

        key = str(item["moves"]) + str(item.get("col")) + str(item.get("row"))
        if key in seen: 
            continue
        seen.add(key)

        item["id"] = f"{task}--{rules.name}--{len(items)}"
        item["task"] = task
        item["rules"] = rules.name
        items.append(item)
    return items

def main(n=150, seed=42, out_dir="data"):
    """Write all datasets to out_dir with a fixed seed."""
    rng = random.Random(seed)
    Path(out_dir).mkdir(exist_ok=True)
    for task in TASKS:
        with open(f"{out_dir}/{task}.jsonl","w") as f:
            for rules in VARIANTS:
                for item in make_items(task, rules, n, rng):
                    f.write(json.dumps(item)+"\n")
        print("written", task)

if __name__ == "__main__":
    main()