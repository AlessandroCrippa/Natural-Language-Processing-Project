from connect4.board import CLASSIC, INVERTED, SMALL
from connect4.positions import replay
from connect4.render import grid_to_text, moves_to_text

RULES_BY_NAME = {"classic":CLASSIC, "5x5-k3":SMALL, "inverted":INVERTED}

def describe_rules(rules):
    if rules.gravity == "down":
        gravity = "A piece dropped in a column falls to the lowest empty cell of that column."
    else: 
        gravity = ("Gravity is inverted: a piece dropped in a column rises to the highest empty cell of that column, so pieces stack from the top.")

    return (
        f"We are playing a variant of Connect Four on a board with {rules.rows} rows and {rules.cols} columns.\n"
        f"Columns are numbered 0 to {rules.cols -1} from left to right, "
        f"rows are numbered 0 to {rules.rows -1} from top to bottom.\n"
        f"Two players, X and O, take turns. X moves first.\n"
        f"{gravity}\n"
        f"The first player to get {rules.k} pieces in a row (horizontally, vertically or diagonally) wins."
    )

def describe_position(item, rules, representation):
    if representation == "grid":
        board = replay(rules, item["moves"])
        return "Current board (. = empty cell): \n"+ grid_to_text(board)
    if not item["moves"]:
        return "No moves have been done yet."
    return "Moves played (player:column): "+moves_to_text(item["moves"])

def player_to_move(item):
    return "X" if len(item["moves"]) %2 == 0 else "O"

def question(item, rules):
    task = item["task"]
    player = player_to_move(item)
    if task == "landing":
        return (f"{player} drops a piece in column {item['col']}. In which row does it land?\n" "Reply in the form ANSWER: <row>")

    if task == "winner":
        return("Has one of the players already won the game?\n" "Reply in the form ANSWER: X, ANSWER: O or ANSWER: none")

    if task == "state":
        empty_row = " ".join(["."]*rules.cols)
        example = "\n".join([empty_row]*rules.rows)
        return ("Draw the board after these moves, one row per line from the top to the bottom, " 
                "using X, O and . for empty cells. Do not explain, write only the board.\n" 
                f"The answer must have exactly {rules.rows} lines of {rules.cols} symbols. " 
                "For example, a board with 2 rows and 3 columns looks like this:\n"
                ". X .\n"
                "O X O\n"
                "Write ANSWER: and then the board.")

    if task == "win":
        return (f"It is {player}'s turn. Which column lets {player} win immediately?\n" "Reply in the form ANSWER: <column>")

    if task == "block":
        return (f"It is {player}'s turn. The opponent could win with their next move. "
                f"Which column must {player} play to stop them?\n"
                "Reply in the form ANSWER: <column>")
    raise ValueError(f"Unknown task: {task}")

def build_prompt(item, representation="grid"):
    rules = RULES_BY_NAME[item["rules"]]
    if item["task"] == "state":
        representation = "moves"
    parts = [describe_rules(rules), describe_position(item, rules, representation), question(item, rules)]
    return "\n\n".join(parts)