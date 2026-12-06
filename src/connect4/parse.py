import re

from connect4.positions import replay
from connect4.prompts import RULES_BY_NAME

def after_answer(text):
    match = re.search(r"answer\s*:", text, re.IGNORECASE)
    if match is None: 
        return None
    return text[match.end():]

def parse_number(text):
    rest = after_answer(text)
    if rest is None:
        return None
    match = re.search(r"\d+", rest)
    if match is None:
        return None
    return int(match.group())

def parse_winner(text):
    rest = after_answer(text)
    if rest is None: 
        return None
    match = re.search(r"\b(X|O|none)\b", rest, re.IGNORECASE)
    if match is None:
        return None
    word = match.group(1)
    if word.lower() == "none":
        return "none"
    return word.upper()

def parse_cell(text):
    rest = after_answer(text)
    if rest is None: 
        return None
    match = re.search(r"\b(X|O|empty)\b", rest, re.IGNORECASE)
    if match is None:
        return None
    word = match.group(1)
    if word.lower() == "empty":
        return "empty"
    return word.upper()

def score(item, response):
    rules = RULES_BY_NAME[item["rules"]]
    task = item["task"]
    if task == "winner":
        parsed = parse_winner(response)
    elif task == "state":
        parsed = parse_cell(response)
    else: 
        parsed = parse_number(response)

    result ={
        "parsed":parsed,
        "valid": parsed is not None,
        "correct": parsed == item["answer"],
    }

    if task in ["win", "block"] and parsed is not None: 
        board = replay(rules, item["moves"])
        result["legal"] = parsed in board.legal_moves()
    return result