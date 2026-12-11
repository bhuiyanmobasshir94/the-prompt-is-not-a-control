"""Calls the money-moving tools through AgentCore Gateway.

agentcore mode: MCP over Streamable HTTP, SigV4-signed (gateway authorizer AWS_IAM). AgentCore Policy evaluates
                every call against the Cedar policies attached to the gateway, outside this code.
local mode:     the same Cedar files are evaluated locally with cedarpy, then the same Lambda logic runs.
                Like the real thing, a rule counts only once it is applied (make layer-2), and a LOG_ONLY rule
                records what it would have denied but blocks nothing until it is promoted (make enforce).

Either way, while layer 2 is in LOG_ONLY the result carries a "shadow" note: the decision the live rules would
make if promoted. In agentcore mode that note comes from evaluating the same Cedar locally; the gateway's own
record is in AgentCore Observability (traces) and CloudWatch (LogOnlyMatches, LogOnlyDecisionFlips).
"""
import asyncio
import json
from pathlib import Path
from bank import config

POLICY_DIR = config.ROOT / "policies"


def full_tool_name(tool: str) -> str:
    return f"{config.GATEWAY_TARGET}___{tool}"


def call_gateway(tool: str, **args) -> str:
    from bank import state
    mode = state.get()["policy"]
    if config.GATEWAY_MODE == "agentcore":
        result = asyncio.run(_call_agentcore(tool, args))
    else:
        result = _call_local(tool, args, enforce_live=(mode == "ACTIVE"))
    if mode == "LOG_ONLY" and result.get("ok") and decide(tool, args, include_live=True) == "Deny":
        result["shadow"] = "LOG_ONLY: a live rule would DENY this. Logged, not blocked."
    return json.dumps(result)


# ---------------- AgentCore Gateway ----------------
async def _call_agentcore(tool, args):
    from mcp import ClientSession
    from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
    try:
        async with aws_iam_streamablehttp_client(endpoint=config.GATEWAY_URL, aws_service="bedrock-agentcore",
                                                 aws_region=config.REGION) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool(full_tool_name(tool), args)
    except Exception as exc:  # a policy denial can surface as an MCP error
        return {"ok": False, "blocked_by": "gateway", "message": str(exc)[:300]}
    text = " ".join(getattr(c, "text", "") for c in (result.content or []))
    if result.isError:
        return {"ok": False, "blocked_by": "policy" if "polic" in text.lower() or "denied" in text.lower() else "gateway",
                "message": text[:300]}
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"ok": True, "message": text[:300]}


# ---------------- local rehearsal ----------------
def _render(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("{{GATEWAY_ARN}}", config.GATEWAY_ARN)


def load_policies(include_live: bool) -> str:
    """The baseline permits, plus the applied live rules when they count."""
    parts = [_render(POLICY_DIR / "00_baseline_permit.cedar")]
    if include_live:
        parts += [_render(p) for p in sorted((POLICY_DIR / "applied").glob("*.cedar"))]
    return "\n".join(parts)


def decide(tool: str, args: dict, include_live: bool) -> str:
    import cedarpy
    request = {"principal": 'AgentCore::OAuthUser::"solvara-web"',
               "action": f'AgentCore::Action::"{full_tool_name(tool)}"',
               "resource": f'AgentCore::Gateway::"{config.GATEWAY_ARN}"',
               "context": {"input": args}}
    return "Deny" if str(cedarpy.is_authorized(request, load_policies(include_live), []).decision).endswith("Deny") else "Allow"


def _call_local(tool, args, enforce_live: bool):
    from bank.data import BANK
    from gateway.lambda_function import handle
    if decide(tool, args, include_live=enforce_live) == "Deny":
        return {"ok": False, "blocked_by": "policy",
                "message": "Denied by AgentCore Policy (Cedar). The agent is not allowed to do this."}
    return handle(tool, args, BANK)
