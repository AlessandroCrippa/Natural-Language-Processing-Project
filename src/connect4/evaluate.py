"""Analysis of the results: accuracy, baseline, McNemar tests and errors."""
import json
import math

from connect4.datasets import TASKS
from connect4.parse import score
from connect4.positions import replay
from connect4.prompts import RULES_BY_NAME
from connect4.board import CLASSIC

def load_items(data_dir="data"):
    """Load all items of all tasks, indexed by id."""
    items = {}
    for task in TASKS:
        with open(f"{data_dir}/{task}.jsonl") as f:
            for line in f:
                item = json.loads(line)
                items[item["id"]] = item
    return items

def load_results(path, items):
    """Load the answers of a model and add the score of each one."""
    rows = []
    with open(path) as f:
        for line in f: 
            row = json.loads(line)
            row.update(score(items[row["id"]], row["response"]))
            row["answer"] = items[row["id"]]["answer"]
            rows.append(row)
    return rows

def wilson(k, n, z=1.96):
    """Return the Wilson confidence interval for k successes out of n."""
    p = k/n
    centre = (p+z*z / (2*n)) / (1+z*z /n)
    half = z * math.sqrt(p*(1-p) /n +z*z / (4*n*n)) / (1+z*z/n)
    return max(0.0, centre-half), min(1.0, centre+half)

def accuracy_table(rows):
    """Accuracy with Wilson interval for each model, task, variant and representation."""
    groups = {}
    for row in rows: 
        key = (row["model"], row["task"], row["rules"], row["representation"])
        if key not in groups:
            groups[key] = []
        groups[key].append(row)

    table = []
    for key in sorted(groups):
        group = groups[key]
        n = len(group)
        correct = len([r for r in group if r["correct"]])
        valid = len([r for r in group if r["valid"]])
        low, high = wilson(correct, n)
        line = {"model":key[0], "task":key[1], "rules":key[2],"representation":key[3],
                "n":n, "accuracy":correct/n, "low":low, "high":high,"valid_rate":valid/n}
        if key[1] in ["winner","state"]:
            line["balanced"] = balanced_accuracy(group)
        table.append(line)
    return table

def balanced_accuracy(rows):
    """Mean of the accuracies computed separately for each correct answer."""
    per_answer = {}
    for row in rows: 
        answer = row["answer"]
        if answer not in per_answer:
            per_answer[answer] = {"n":0,"correct":0}
        per_answer[answer]["n"] += 1
        if row["correct"]:
            per_answer[answer]["correct"] += 1
    total = 0
    for g in per_answer.values():
        total += g["correct"] / g["n"]
    return total / len(per_answer)

def chance_baselines(items):
    """Chance accuracy for each task and variant (random answer or most common answer)."""
    groups = {}
    for item in items.values():
        key = (item["task"], item["rules"])
        if key not in groups:
            groups[key] = []
        groups[key].append(item)

    baselines = {}
    for key, group in groups.items():
        task = key[0]
        rules = RULES_BY_NAME[key[1]]
        if task in ["winner", "state"]:
            answers = [item["answer"] for item in group]
            most = max(answers.count(a) for a in set(answers))
            baselines[key] = most/len(group)
        elif task == "landing":
            baselines[key] = 1/rules.rows
        else:
            total = 0
            for item in group:
                total += 1 /len(replay(rules, item["moves"]).legal_moves())
            baselines[key] = total / len(group)
    return baselines

def unplayed_baseline(items):
    """Accuracy of picking at random among unplayed legal columns, for win and block."""
    groups = {}
    for item in items.values():
        if item["task"] not in ["win","block"]:
            continue
        key = (item["task"],item["rules"])
        if key not in groups:
            groups[key] = []
        groups[key].append(item)

    baselines = {}
    for key, group in groups.items():
        rules = RULES_BY_NAME[key[1]]
        total = 0
        for item in group:
            legal = replay(rules, item["moves"]).legal_moves()
            unplayed = [c for c in legal if c not in item["moves"]]
            if not unplayed:
                unplayed = legal
            if item["answer"] in unplayed:
                total += 1/len(unplayed)
        baselines[key] = total/len(group)
    return baselines

def mcnemar_p(b,c):
    """Two sided exact McNemar p-value from the two discordant counts."""
    n = b+c
    if n == 0:
        return 1.0
    tail = 0
    for i in range(min(b,c)+1):
        tail += math.comb(n,i)
    return min(1.0, 2*tail/2**n)

def grid_vs_moves(rows):
    """Compare grid and moves on the same items with the McNemar tests."""
    pairs = {}
    for row in rows:
        if row["task"] == "state":
            continue
        key = (row["model"], row["task"], row["rules"])
        if key not in pairs:
            pairs[key] = {}
        if row["id"] not in pairs[key]:
            pairs[key][row["id"]] = {}
        pairs[key][row["id"]][row["representation"]] = row["correct"]

    table = []
    for key in sorted(pairs):
        b = 0
        c = 0
        for answer in pairs[key].values():
            if answer["grid"] and not answer["moves"]:
                b += 1
            if answer["moves"] and not answer["grid"]:
                c += 1
        table.append({"model":key[0], "task":key[1], "rules":key[2],
                      "grid_only":b,"moves_only":c,"p":mcnemar_p(b,c)})
    return table

def print_mcnemar(table):
    """Print the McNemar table."""
    for t in table:
        print(f"{t['model']:14} {t['task']:8} {t['rules']:8} "
              f"grid_only={t['grid_only']:3} moves_only={t['moves_only']:3} p={t['p']:.4f}")

def landing_error(row,item):
    """Classify a wrong landing answer: classic gravity, off by one or other."""
    rules = RULES_BY_NAME[item["rules"]]
    col = item["col"]
    if rules.gravity == "up":
        board = replay(rules, item["moves"])
        lowest_empty = None
        for r in range (rules.rows):
            if board.grid[r][col] == 0:
                lowest_empty = r
        classic_row = replay(CLASSIC, item["moves"]).landing_row(col)
        if row["parsed"] == lowest_empty or row["parsed"] == classic_row:
            return "classic_gravity"
    if abs(row["parsed"] - item["answer"]) == 1:
        return "off_by_one"
    return "other"   

def error_type(row,item):
    """Classify an answer as correct, invalid or a task specific error type."""
    if not row["valid"]:
        return "invalid"
    if row["correct"]:
        return "correct"
    task = item["task"]
    said = row["parsed"]
    truth = item["answer"]
    if task == "landing":
        return landing_error(row,item)
    if task =="winner":
        if said == "none":
            return "missed_win"
        if truth == "none":
            return "false_win"
        return "wrong_player"
    if task == "state":
        if said == "empty":
            return "missed_piece"
        if truth == "empty":
            return "invented_piece"
        return "wrong_player"
    if not row["legal"]:
        return "illegal_move"
    return "wrong_move"

def error_table(rows,items):
    """Count the error types for each model, task, variant and representation."""
    groups = {}
    for row in rows: 
        key = (row["model"], row["task"], row["rules"], row["representation"])
        if key not in groups:
            groups[key] = {}
        kind = error_type(row,items[row["id"]])
        if kind not in groups[key]:
            groups[key][kind] = 0
        groups[key][kind] += 1
    return groups

def print_errors(groups):
    """Print the share of each error type."""
    for key in sorted(groups):
        counts = groups[key]
        n = sum(counts.values())
        parts = []
        for kind in sorted(counts):
            if kind != "correct":
                parts.append(f"{kind}={counts[kind]/n:.2f}")
        print(f"{key[0]:14} {key[1]:8} {key[2]:8} {key[3]:6} "+" ".join(parts))

def bottom_row_rate(rows,items):
    """How often the model answers the bottom row on landing, and how often it is correct."""
    groups = {}
    for row in rows:
        if row["task"] != "landing":
            continue
        key = (row["model"], row["rules"], row["representation"])
        if key not in groups:
            groups[key] = {"n":0,"said":0,"truth":0}
        bottom = RULES_BY_NAME[row["rules"]].rows -1
        groups[key]["n"] += 1
        if row["parsed"] == bottom:
            groups[key]["said"] += 1
        if items[row["id"]]["answer"] == bottom:
            groups[key]["truth"] += 1

    table = []
    for key in sorted(groups):
        g = groups[key]
        table.append({"model":key[0], "rules":key[1], "representation":key[2],
                      "said":g["said"]/g["n"], "truth":g["truth"]/g["n"]})
    return table

def print_bottom_rows(table):
    """Print the bottom row table."""
    for t in table:
        print(f"{t['model']:14} landing {t['rules']:8} {t['representation']:6}"
              f"says_bottom={t['said']:.2f} truth_bottom={t['truth']:.2f}")

def print_table(table, baselines):
    """Print the accuracy table with baselines."""
    for t in table:
        line = (f"{t['model']:14} {t['task']:8} {t['rules']:8} {t['representation']:6} "
                f"n={t['n']:3} acc={t['accuracy']:.2f} [{t['low']:.2f}, {t['high']:.2f}] "
                f"valid={t['valid_rate']:.2f} base={baselines[(t['task'], t['rules'])]:.2f}")
        if "balanced" in t:
            line += f" balanced={t['balanced']:.2f}"
        print(line)

if __name__ == "__main__":
    import glob
    items = load_items()
    rows=[]
    for path in sorted(glob.glob("results/*.jsonl")):
        rows += load_results(path,items)  
    print_table(accuracy_table(rows), chance_baselines(items))
    print("--------------------------------")
    print_mcnemar(grid_vs_moves(rows))
    print("--------------------------------")
    print_errors(error_table(rows,items))
    print("--------------------------------")
    print_bottom_rows(bottom_row_rate(rows,items))
    print("--------------------------------")
    for key, value in sorted(unplayed_baseline(items).items()):
        print(f"unplayed baseline {key[0]:6} {key[1]:8} {value:.2f}")
