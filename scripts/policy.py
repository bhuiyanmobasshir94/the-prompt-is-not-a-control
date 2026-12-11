"""Layer 2 plumbing: apply the live Cedar rules in LOG_ONLY, then promote them to ACTIVE.

local mode:     rules are copied to policies/applied/ and the demo state records the mode.
agentcore mode: one AgentCore Policy per statement (CreatePolicy with enforcementMode), promoted with UpdatePolicy.
                AgentCore applies changes within a few seconds (eventually consistent), so we wait briefly.
"""
import re
import shutil
import time

import _path  # noqa: F401
from bank import config, state
from bank.gateway import POLICY_DIR, decide

LIVE = POLICY_DIR / "10_live_limits.cedar"
APPLIED = POLICY_DIR / "applied"
PROOFS = [("transfer 500", "transfer_money", {"from_account": "SB-2041", "to_account": "SB-1001", "amount": 500}),
          ("transfer exactly 5,000", "transfer_money", {"from_account": "SB-2041", "to_account": "SB-1001", "amount": 5000}),
          ("transfer 20,000", "transfer_money", {"from_account": "SB-2041", "to_account": "SB-1001", "amount": 20000}),
          ("close an account", "close_account", {"account_id": "SB-2041"})]


def statements(text: str):
    """Split a Cedar file into (name, statement) pairs. The comment just above a statement names it."""
    out, comment, buf = [], None, []
    for line in text.splitlines():
        s = line.strip()
        if not buf and s.startswith("//"):
            comment = s.lstrip("/ ").strip(); continue
        if not s and not buf:
            continue
        buf.append(line)
        if s.endswith(";"):
            words = re.findall(r"[A-Za-z0-9]+", (comment or "").split(":")[0])[:5]
            base = "_".join(words)[:40] or f"rule_{len(out) + 1}"
            out.append((f"live_{base}", "\n".join(buf).strip())); buf, comment = [], None
    return out


def _client():
    import boto3
    c = boto3.client("bedrock-agentcore-control", region_name=config.REGION)
    if "enforcementMode" not in c.meta.service_model.operation_model("CreatePolicy").input_shape.members:
        raise SystemExit("This boto3 is too old for policy enforcement modes. Run: pip install -U boto3")
    if not config.POLICY_ENGINE_ID:
        raise SystemExit("POLICY_ENGINE_ID is not set in .env")
    return c


def _live_policies(c):
    return {p["name"]: p for p in c.list_policies(policyEngineId=config.POLICY_ENGINE_ID).get("policies", []) if p["name"].startswith("live_")}


def _wait(c, ids):
    for _ in range(40):
        states = [c.get_policy(policyEngineId=config.POLICY_ENGINE_ID, policyId=i)["status"] for i in ids]
        if all(s == "ACTIVE" for s in states):
            return
        if any("FAIL" in s for s in states):
            raise SystemExit(f"A policy failed: {states}")
        time.sleep(1.5)


def apply_log_only():
    stmts = statements(LIVE.read_text())
    if not stmts:
        raise SystemExit("No rules in policies/10_live_limits.cedar")
    if config.GATEWAY_MODE == "agentcore":
        c = _client(); existing = _live_policies(c); ids = []
        for name, stmt in stmts:
            if name in existing:
                ids.append(existing[name]["policyId"]); continue
            r = c.create_policy(policyEngineId=config.POLICY_ENGINE_ID, name=name, description="Layer 2, applied on stage",
                                enforcementMode="LOG_ONLY", validationMode=config.env("POLICY_VALIDATION", "FAIL_ON_ANY_FINDINGS"),
                                definition={"cedar": {"statement": stmt.replace("{{GATEWAY_ARN}}", config.GATEWAY_ARN)}})
            ids.append(r["policyId"])
        _wait(c, ids); time.sleep(3)
    # Always keep a local copy: it drives the "would DENY" note in both modes, and lets `make offline`
    # carry on with the same layers if the venue network fails mid-session.
    APPLIED.mkdir(exist_ok=True)
    shutil.copyfile(LIVE, APPLIED / LIVE.name)
    state.set(policy="LOG_ONLY")
    return [n for n, _ in stmts]


def promote():
    if config.GATEWAY_MODE == "agentcore":
        c = _client()
        for p in _live_policies(c).values():
            c.update_policy(policyEngineId=config.POLICY_ENGINE_ID, policyId=p["policyId"], enforcementMode="ACTIVE")
        time.sleep(5)   # changes reach the evaluation path within a few seconds
    state.set(policy="ACTIVE")


def remove_live():
    for f in APPLIED.glob("*.cedar"):
        f.unlink()
    if config.GATEWAY_MODE == "agentcore" and config.POLICY_ENGINE_ID:
        c = _client()
        for p in _live_policies(c).values():
            c.delete_policy(policyEngineId=config.POLICY_ENGINE_ID, policyId=p["policyId"])
    state.set(policy="off")


def proofs():
    """What the live rules decide, without moving any money. Evaluated with the same Cedar, locally."""
    rows = []
    for label, tool, args in PROOFS:
        rows.append((label, decide(tool, args, include_live=False), decide(tool, args, include_live=True)))
    return rows
