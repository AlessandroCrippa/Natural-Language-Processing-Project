import json
import math

from connect4.datasets import TASKS
from connect4.parse import score

def load_items(data_dir="data"):
    items = {}
    for task in TASKS:
        with open(f"{data_dir}/{task}.jsonl") as f:
            for line in f:
                item = json.loads(line)
                items[item["id"]] = item
    return items

def load_results(path, items):
    rows = []
    with open(path) as f:
        for line in f: 
            row = json.loads(line)
            row.update(score(items[row["id"]], row["response"]))
            rows.append(row)
    return rows

def wilson(k, n, z=1.96):
    p = k/n
    centre = (p+z*z / (2*n)) / (1+z*z /n)
    half = z * math.sqrt(p*(1-p) /n +z*z / (4*n*n)) / (1+z*z/n)
    return max(0.0, centre-half), min(1.0, centre+half)

def accuracy_table(rows):
    groups = {}
    for row in rows: 
        key = (row["model"], row["task"], row["rules"], row["representation"])
        if key not in groups:
            groups[key] = {"n":0, "correct":0,"valid":0}
        groups[key]["n"] += 1
        if row["correct"]:
            groups[key]["correct"]+=1
        if row["valid"]:
                    groups[key]["valid"]+=1

    table = []
    for key in sorted(groups):
        g = groups[key]
        low, high = wilson(g["correct"], g["n"])
        table.append({"model":key[0], "task":key[1], "rules":key[2],"representation":key[3],
                      "n":g["n"], "accuracy":g["correct"]/g["n"],
                      "low":low, "high":high,"valid_rate":g["valid"]/g["n"]})
    return table

