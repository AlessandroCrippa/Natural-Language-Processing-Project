# Small LLMs on Counterfactual Connect Four

Natural Language Processing project (UniMI), Track 7 = Board games.

I test Qwen2.5-1.5B and Qwen2.5-3B on classic Connect Four and on two counterfactual variants (5x5 board with 3 in a row, inverted gravity), following Wu et al. (2024), *Reasoning or Reciting?*, NAACL 2024. 
To have more details and see results, read the paper "report.pdf".

## Structure
- src/connect4/: game simulator, dataset generation, prompts, model runner, scoring and analysis
- data/: generated datasets 
- results/: model answers used in the paper
- notebook/: notebook to run models on Kaggle
- tests/: unit tests
- figures/: plots used in the paper
- report.pdf: the paper
- slide_NLP.pdf: presentation of the project

## Reproduce
```
pip install pytest torch transformers matplotlib
pytest -q 
PYTHONPATH=src python -m connect4.datasets  #generate data
PYTHONPATH=src python -m connect4.evaluate  #tables and tests from results/
PYTHONPATH=src python -m connect4.figures   #figures
```
To rerun the models, open notebook/run_kaggle.ipynb on Kaggle with T4 GPU and Internet on.
Decoding is greedy, so the answers are deterministic. 
