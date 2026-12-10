"""Text representations of a position for prompts."""
SYMBOLS ={0: ".", 1:"X", 2:"O"}

def grid_to_text(board):
    """Draw the board as text, one line per row, with the column numbers on top."""
    lines = [" ".join(str(c) for c in range(board.rules.cols))]
    for row in board.grid:
        lines.append(" ".join(SYMBOLS[cell] for cell in row))
    return "\n".join(lines)

def moves_to_text(moves):
    """Write the moves as 'X:0, O:4,...', alternating players starting with X."""
    parts = []
    for i, col in enumerate(moves):
        symbol = "X" if i % 2 == 0 else "O"
        parts.append(f"{symbol}:{col}")
    return ", ".join(parts)
