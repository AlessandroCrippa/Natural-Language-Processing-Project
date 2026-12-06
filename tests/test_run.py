import json

from connect4.run import run

class FakeModel:
    def __init__(self):
        self.asked = 0

    def ask(self, prompts, max_new_tokens=96):
        self.asked += len(prompts)
        return ["ANSWER: 0"]*len(prompts)

def test_run_writes_one_line_per_question(tmp_path):
    out = tmp_path / "answers.jsonl"
    model = FakeModel()
    run(model, "fake",str(out), limit=2)
    rows = [json.loads(line) for line in open(out)]
    assert len(rows) == 4*3*2*2+3*2
    assert model.asked == len(rows)

def test_run_resumes(tmp_path):
    out = tmp_path / "answers.jsonl"
    run(FakeModel(), "fake",str(out), limit=2)
    model = FakeModel()
    run(model, "fake", str(out), limit=3)
    rows = [json.loads(line) for line in open(out)]
    assert model.asked == 4*3*1*2+3*1
    assert len(rows) == 4*3*3*2+3*3