"""Figures of accuracy and default answers."""
import glob
import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from connect4.datasets import TASKS
from connect4.evaluate import load_items, load_results, accuracy_table, chance_baselines
from connect4.prompts import RULES_BY_NAME

MODELS = ["qwen2.5-1.5b", "qwen2.5-3b"]
VARIANTS = ["classic", "5x5-k3","inverted"]

def find_line(table,model,task,rules,representation):
    """Return the accuracy line for a model, task, variant and representation, or None."""
    for t in table:
        if (t["model"] == model and t["task"] == task and t["rules"] == rules and t["representation"] == representation):
            return t
    return None

def plot_accuracy(table,baselines,out_path):
    """Plot accuracy with Wilson intervals and chance baselines, one panel per model and task."""
    fig,axes = plt.subplots(2,5,figsize=(10,4.5),sharey=True)
    width = 0.36
    for i in range(len(MODELS)):
        model = MODELS[i]
        for j in range(len(TASKS)):
            task = TASKS[j]
            ax = axes[i][j]
            for x in range(len(VARIANTS)):
                rules = VARIANTS[x]
                grid = find_line(table,model,task,rules,"grid")
                moves = find_line(table,model,task,rules,"moves")
                if grid is not None:
                    ax.bar(x-width/2, grid["accuracy"],width,color="#257de0",label="grid" if x == 0 else None)
                    ax.errorbar(x-width/2,grid["accuracy"],yerr=[[grid["accuracy"]-grid["low"]], [grid["high"]-grid["accuracy"]]],color="black",capsize=3,linewidth=1)
                if moves is not None:
                    ax.bar(x+width/2, moves["accuracy"],width,color="white",edgecolor="#f47230",hatch="//",linewidth=1.5, label="moves" if x == 0 else None)
                    ax.errorbar(x+width/2,moves["accuracy"],yerr=[[moves["accuracy"]-moves["low"]], [moves["high"]-moves["accuracy"]]],color="black",capsize=3,linewidth=1)
                base = baselines[(task,rules)]
                ax.hlines(base, x-0.45,x+0.45,colors="gray",linestyles="dashed",label="chance" if x == 0 else None)
            ax.set_xticks(range(len(VARIANTS)))
            ax.set_xticklabels(VARIANTS, fontsize=7)
            ax.set_ylim(0,1)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            if i == 0:
                ax.set_title(task)
            if j == 0:
                ax.set_ylabel(model+"\naccuracy")
    handles,labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="upper center",ncol=3,frameon=False)
    fig.tight_layout(rect=[0,0,1,0.94])
    fig.savefig(out_path)
    plt.close(fig)

DEFAULTS = {"landing":"bottom row","winner":"none","state":"empty"}

def is_default(task,rules,value):
    """Return True if value is the default answer of the task (bottom row, none, empty)."""
    if task == "landing":
        return value == RULES_BY_NAME[rules].rows -1
    return value == DEFAULTS[task]

def default_rates(rows,items):
    """Share of default answers and share of items where the default answer is correct."""
    groups = {}
    for row in rows:
        task = row["task"]
        if task not in DEFAULTS:
            continue
        key = (row["model"], task, row["rules"])
        if key not in groups:
            groups[key] = {"n":0,"said":0,"truth":0}
        groups[key]["n"] += 1
        if is_default(task,row["rules"],row["parsed"]):
            groups[key]["said"] += 1
        if is_default(task,row["rules"],items[row["id"]]["answer"]):
            groups[key]["truth"] += 1
    rates = {}
    for key in groups:
        g = groups[key]
        rates[key] = {"said":g["said"]/g["n"], "truth":g["truth"]/g["n"]}
    return rates

def plot_defaults(rates,out_path):
    """Plot the share of default answers for each model, task and variant."""
    tasks = ["landing","winner","state"]
    fig,axes = plt.subplots(1,3,figsize=(11,3.5),sharey=True)
    width = 0.27
    for j in range(len(tasks)):
        task = tasks[j]
        ax = axes[j]
        for x in range(len(VARIANTS)):
            rules = VARIANTS[x]
            truth = rates[(MODELS[0],task,rules)]["truth"]
            small = rates[(MODELS[0],task,rules)]["said"]
            big = rates[(MODELS[1],task,rules)]["said"]
            ax.bar(x - width, truth, width, color="white", edgecolor="black",label="correct answer" if x == 0 else None)
            ax.bar(x, small, width, color="#8fd19e",label=MODELS[0] if x == 0 else None)
            ax.bar(x + width, big, width, color="#1b7a3d", label=MODELS[1] if x == 0 else None)
        ax.set_xticks(range(len(VARIANTS)))
        ax.set_xticklabels(VARIANTS)
        ax.set_ylim(0,1)
        ax.set_title(task+': "'+DEFAULTS[task]+'"')
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    axes[0].set_ylabel("share of answers")
    handles,labels = axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="upper center",ncol=3,frameon=False)
    fig.tight_layout(rect=[0,0,1,0.88])
    fig.savefig(out_path)
    plt.close(fig)

if __name__ == "__main__":
    items = load_items()
    rows = []
    for path in sorted(glob.glob("results/*.jsonl")):
        rows += load_results(path,items)
    os.makedirs("figures",exist_ok=True)
    plot_accuracy(accuracy_table(rows),chance_baselines(items),"figures/accuracy.pdf")
    plot_defaults(default_rates(rows,items),"figures/defaults.pdf")
    rates = default_rates(rows,items)
    for key in sorted(rates):
        print(f"{key[0]:14} {key[1]:8} {key[2]:8} said={rates[key]['said']:.2f} truth={rates[key]['truth']:.2f}")
    print("saved both figures")