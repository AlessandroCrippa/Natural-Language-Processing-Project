from connect4.prompts import build_prompt

def make_item(task, rules="classic", moves=(3,3,4), **extra):
    item = {"task":task, "rules":rules, "moves":list(moves)}
    item.update(extra)
    return item

def test_grid_representation_shows_the_board():
    prompt = build_prompt(make_item("win"),"grid")
    assert "Current board" in prompt
    assert ". . . X X . ." in prompt

def test_moves_representation_shows_only_moves():
    prompt = build_prompt(make_item("win"), "moves")
    assert "Current board" not in prompt
    assert "X:3, O:3, X:4" in prompt

def test_state_task_never_shows_the_board():
    prompt = build_prompt(make_item("state", row=5, col=3), "grid")
    assert "Current board" not in prompt

def test_inverted_rules_are_explained():
    assert "Gravity is inverted" in build_prompt(make_item("winner", rules="inverted"))

def test_small_board_rules():
    prompt = build_prompt(make_item("winner", rules="5x5-k3", moves=[]))
    assert "5 rows and 5 columns" in prompt
    assert "3 pieces in a row" in prompt

def test_player_to_move():
    assert "It is O's turn" in build_prompt(make_item("block"))
    assert "X drops a piece in column 2" in build_prompt(make_item("landing", moves=[], col=2))

def test_every_prompt_asks_for_answer():
    for task in ["landing", "winner","state","win","block"]:
        assert "ANSWER:" in build_prompt(make_item(task, row=0, col=0))

def test_every_prompt_says_do_not_explain():
    for task in ["landing", "winner","state","win","block"]:
        assert "Do not explain" in build_prompt(make_item(task, row=0, col=0))

def test_state_prompt_asks_for_one_cell():
    prompt = build_prompt(make_item("state", row=5, col=3), "moves")
    assert "row 5, column 3" in prompt
    assert "ANSWER: empty" in prompt