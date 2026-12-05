import copy


class Rules:
    def __init__(self, rows=6, cols=7, k=4, gravity="down", name="classic"):
        self.rows = rows
        self.cols = cols
        self.k = k
        self.gravity = gravity
        self.name = name

CLASSIC = Rules()
SMALL = Rules(rows=5, cols=5, k=3, name="5x5-k3")
INVERTED = Rules(gravity="up", name="inverted")

class Board: 
    def __init__(self, rules = CLASSIC):
        self.rules = rules
        self.grid = [[0] * rules.cols for _ in range(rules.rows)]
        self.player  = 1
        self.moves = []
        self.winner = None

    def landing_row(self, col):
        if self.rules.gravity == "down":
            order = range(self.rules.rows -1, -1, -1)
        else:
            order = range(self.rules.rows)
        for row in order: 
            if self.grid[row][col] == 0:
                return row
        return None

    def legal_moves(self):
        if self.winner is not None:
            return []
        return [c for c in range(self.rules.cols) if self.landing_row(c) is not None]

    def play(self, col):
        if col not in self.legal_moves():
            raise ValueError(f"Illegal move: column {col}")
        row = self.landing_row(col)
        self.grid[row][col] = self.player
        self.moves.append(col)
        if self.is_winning(row, col):
            self.winner = self.player
        elif not self.legal_moves():
            self.winner = 0
        self.player = 2 if self.player == 1 else 1

    def is_winning(self, row, col):
        p = self.grid[row][col]
        for dr, dc in [(0,1), (1,0), (1,1),(1,-1)]:
            count = 1
            for sign in (1, -1):
                r, c = row + sign * dr, col + sign * dc
                while 0 <= r < self.rules.rows and 0 <= c < self.rules.cols and self.grid[r][c] == p:
                    count += 1
                    r += sign * dr
                    c += sign * dc
            if count >= self.rules.k:
                return True
        return False

    def copy(self):
        return copy.deepcopy(self)
