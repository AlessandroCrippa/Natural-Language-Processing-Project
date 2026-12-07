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
