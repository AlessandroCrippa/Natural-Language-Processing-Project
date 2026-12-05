SYMBOLS ={0: ".", 1:"X", 2:"O"}

def grid_to_text(board):
    lines = [" ".join(str(c) for c in range(board.rules.cols))]
    for row in board.grid:
        lines.append(" ".join(SYMBOLS[cell] for cell in row))
    return "\n".join(lines)

def moves_to_text(moves):
    parts = []
    for i, col in enumerate(moves):
        symbol = "X" if i % 2 == 0 else "O"
        parts.append(f"{symbol}:{col}")
    return ", ".join(parts)

def text_to_grid(text, rows, cols):
    grid_lines = []
    for line in text.splitlines():
        line = line.replace(" ", "").strip()
        if len(line) == cols and all(ch in "XO." for ch in line):
            grid_lines.append(line)
    if len(grid_lines) < rows:
        return None
    to_number = {".":0, "X":1,"O":2}
    return [[to_number[ch] for ch in line] for line in grid_lines[:rows]]