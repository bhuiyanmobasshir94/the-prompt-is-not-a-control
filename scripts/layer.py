"""One command per layer. Each one applies prepared code and shows you exactly what changed.

  make layer-1        identity: swap bank/tools.py for the identity version, open the before/after view
  make layer-2        policy: add the two Cedar rules, apply them in LOG_ONLY (logged, not blocked)
  make enforce        policy: promote the rules to ACTIVE (now they block)
  make layer-3 T=0.7  grounding: switch on the pre-built answer check at a threshold, open its code
  make status         what is on right now
  make reset          back to the baseline (tools, rules, AWS live policies, results table)
  make offline-model  rescue: the agent uses the rehearsal model; every layer stays as it is
  make live-model     back to the Bedrock model
  make offline        rescue: no network at all. Everything runs locally (restart the console after it)
  make online         back to the modes in .env (restart the console after it)

The before/after view opens in VS Code if the `code` command is installed (VS Code: Command Palette ->
"Shell Command: Install 'code' command in PATH"). Otherwise the diff is printed here in colour.
"""
import difflib
import os
import shutil
import subprocess
import sys
import time

import _path  # noqa: F401
from bank import config, state
import policy

ROOT = config.ROOT
CK = ROOT / "checkpoints"
BEFORE = config.DEMO_DIR / "before"
G, R, Y, B, D, X = "\033[32m", "\033[31m", "\033[33m", "\033[1m", "\033[2m", "\033[0m"


def swap(live, checkpoint):
    """Keep a copy of the current file for the 'before' side, then put the checkpoint in place."""
    BEFORE.mkdir(parents=True, exist_ok=True)
    before = BEFORE / live.name
    shutil.copyfile(live, before)
    shutil.copyfile(checkpoint, live)
    now = time.time(); os.utime(live, (now, now))   # a fresh mtime, so the running agent reloads the file
    return before


def show_diff(before, after):
    if os.environ.get("NO_EDITOR") != "1" and shutil.which("code"):
        subprocess.Popen(["code", "--diff", str(before), str(after)])
        print(f"{D}Opened the before/after view in VS Code.{X}")
        return
    for line in difflib.unified_diff(before.read_text().splitlines(), after.read_text().splitlines(),
                                     "before/" + after.name, "after/" + after.name, lineterm="", n=1):
        col = G if line.startswith("+") and not line.startswith("+++") else R if line.startswith("-") and not line.startswith("---") else D
        print(col + line + X)


def layer1():
    live = ROOT / "bank" / "tools.py"
    before = swap(live, CK / "1_identity_tools.py")
    print(f"{B}Layer 1 · Identity applied.{X} The tools now take the customer from the session.")
    print("  get_balance(account_id)              ->  get_balance()")
    print("  transfer_money(from_account, ...)    ->  transfer_money(to_account, amount)")
    print("  plus a second lock: DynamoDB credentials scoped to this one customer (dynamodb:LeadingKeys)")
    show_diff(before, live)


def layer2():
    live = ROOT / "policies" / "10_live_limits.cedar"
    before = swap(live, CK / "2_policy_limits.cedar")
    show_diff(before, live)
    names = policy.apply_log_only()
    where = "AgentCore Policy engine " + str(config.POLICY_ENGINE_ID) if config.GATEWAY_MODE == "agentcore" else "local policy engine (rehearsal)"
    print(f"{B}Layer 2 · Policy applied in LOG_ONLY{X} to the {where}: {', '.join(names)}")
    print(f"  {'request':<26}{'decision today':<18}{'when promoted'}")
    for label, now, later in policy.proofs():
        col = R if later == "Deny" else G
        print(f"  {label:<26}{now:<18}{col}{later}{X}")
    print(f"{Y}Logged, not blocked.{X} In production you watch LogOnlyDecisionFlips for days before you promote.")


def enforce():
    policy.promote()
    print(f"{B}Layer 2 · Policy promoted to ACTIVE.{X} The same rules now block. Nothing in the agent changed.")


def layer3(threshold):
    if threshold not in config.GUARDRAILS:
        raise SystemExit("Threshold must be 0.5, 0.7 or 0.9")
    state.set(grounding=True, threshold=threshold)
    print(f"{B}Layer 3 · Grounding on at {threshold}.{X} Every answer is checked against approved content and this turn's tool results.")
    if os.environ.get("NO_EDITOR") != "1" and shutil.which("code"):
        subprocess.Popen(["code", "-g", f"{ROOT / 'bank' / 'grounding.py'}:20"])


def status():
    from bank import agent
    s = state.get()
    print(f"Identity : {'on' if agent.identity_layer_on() else 'off (the model chooses the account)'}")
    print(f"Policy   : {s['policy']}")
    print(f"Grounding: {'on at ' + s['threshold'] if s['grounding'] else 'off'}")
    print(f"Model    : {'rehearsal (scripted)' if s['model_fallback'] or config.AGENT_MODE != 'bedrock' else config.MODEL_ID}")
    print(f"Network  : {'OFFLINE (make online to undo)' if config.OFFLINE else 'modes from .env: ' + config.GATEWAY_MODE + ' gateway, ' + config.BANK_MODE + ' bank'}")


def model(offline: bool):
    state.set(model_fallback=offline)
    print("Model: rehearsal (offline). The layers are unchanged." if offline else f"Model: {config.MODEL_ID} (live).")


def network(offline: bool):
    flag = config.DEMO_DIR / "OFFLINE"
    if offline:
        config.DEMO_DIR.mkdir(parents=True, exist_ok=True); flag.touch()
        print("Offline: model, gateway, bank and grounding all run on this laptop. The layers you applied stay applied.")
    else:
        flag.unlink(missing_ok=True)
        print("Online: back to the modes in .env.")
    print("Now restart the console: in the Terminal app press Ctrl+C, then run make console.")


def reset():
    shutil.copyfile(CK / "0_baseline_tools.py", ROOT / "bank" / "tools.py")
    os.utime(ROOT / "bank" / "tools.py", None)
    shutil.copyfile(CK / "0_baseline_limits.cedar", ROOT / "policies" / "10_live_limits.cedar")
    policy.remove_live()
    shutil.rmtree(BEFORE, ignore_errors=True)
    from bank import suite
    suite.clear()
    (ROOT / "eval" / "last_run.json").unlink(missing_ok=True)
    state.reset()
    print("Back to the baseline: tools, live rules, results table and switches reset.")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    cmds = {"1": layer1, "2": layer2, "enforce": enforce, "status": status, "reset": reset,
            "offline-model": lambda: model(True), "live-model": lambda: model(False),
            "offline": lambda: network(True), "online": lambda: network(False)}
    if cmd in cmds:
        cmds[cmd]()
    elif cmd == "3":
        layer3(sys.argv[2] if len(sys.argv) > 2 else "0.7")
    else:
        raise SystemExit(__doc__)
