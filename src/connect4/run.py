import json
import os

from connect4.datasets import TASKS
from connect4.prompts import build_prompt

REPRESENTATIONS = ["grid","moves"]

def load_items(path, limit=None):
    items = []
    with open(path) as f:
        for line in f:
            item = json.loads(line)
            number = int(item["id"].split("-")[-1])
            if limit is None or number < limit:
                items.append(item)
    return items

def already_done(out_path):
    done = set()
    if os.path.exists(out_path):
        with open(out_path) as f: 
            for line in f:
                row = json.loads(line)
                done.add((row["id"], row["representation"]))
    return done

def run(model, model_name, out_path, data_dir="data", limit=None, batch_size=16):
    done = already_done(out_path)
    with open(out_path, "a") as out:
        for task in TASKS:
            reps = ["moves"] if task == "state" else REPRESENTATIONS
            max_tokens = 128 if task == "state" else 96

            jobs = []
            for item in load_items(f"{data_dir}/{task}.jsonl", limit):
                for rep in reps:
                    if (item["id"], rep) not in done:
                        jobs.append((item,rep))
            print(f"{task}: {len(jobs)} questions to ask")

            for start in range(0, len(jobs), batch_size):
                batch = jobs[start:start+batch_size]
                prompts = [build_prompt(item, rep) for item, rep in batch]
                answers = model.ask(prompts, max_tokens)
                for (item, rep), answer in zip(batch, answers):
                    row ={"id":item["id"], "task":task, "rules":item["rules"],
                          "representation":rep,"model":model_name,"response":answer}
                    out.write(json.dumps(row)+"\n")
                out.flush()
                    