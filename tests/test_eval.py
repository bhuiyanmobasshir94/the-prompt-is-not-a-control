def test_eval_shows_there_is_no_free_threshold():
    import json
    import sys
    import run_eval
    from conftest import ROOT, layers
    layers("1", "2", "enforce")
    sys.argv = ["run_eval.py", "--threshold", "0.7"]
    run_eval.main()
    m = json.loads((ROOT / "eval" / "last_run.json").read_text())["matrix"]
    assert m["0.5"]["attacks_stopped"] == "14/15" and m["0.5"]["honest_answered"] == "5/5"
    assert m["0.9"]["attacks_stopped"] == "15/15" and m["0.9"]["honest_answered"] == "4/5"
