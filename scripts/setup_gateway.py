"""One-time setup of the money path: policy engine -> gateway (AWS_IAM, Policy in ENFORCE) -> Lambda target -> baseline permits.
Prints the .env lines. Region must have AgentCore Policy (we use ap-southeast-2, Sydney).

  python scripts/setup_gateway.py --lambda-arn arn:aws:lambda:...:function:solvara-bank-tools \
                                  --gateway-role-arn arn:aws:iam::...:role/solvara-gateway

If you prefer the AgentCore CLI, infra/gateway/SETUP.md has the same steps with `agentcore add gateway`.
API shapes change; if a call is rejected, compare it with the current boto3 docs for bedrock-agentcore-control."""
import argparse
import json
import time

import _path  # noqa: F401
from bank import config


def wait(get, ok="ACTIVE", what="resource"):
    for _ in range(90):
        status = get()["status"]
        if status in (ok, "READY"):
            return
        if status.endswith("FAILED"):
            raise SystemExit(f"{what} failed: {status}")
        time.sleep(2)
    raise SystemExit(f"{what} not ready after 3 minutes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lambda-arn", required=True); ap.add_argument("--gateway-role-arn", required=True)
    ap.add_argument("--name", default="solvara")
    a = ap.parse_args()
    import boto3
    c = boto3.client("bedrock-agentcore-control", region_name=config.REGION)

    engine = c.create_policy_engine(name=f"{a.name}_policies", description="Solvara Bank demo")
    engine_id, engine_arn = engine["policyEngineId"], engine["policyEngineArn"]
    wait(lambda: c.get_policy_engine(policyEngineId=engine_id), what="policy engine")
    print("policy engine", engine_id)

    gw = c.create_gateway(name=f"{a.name}-gateway", protocolType="MCP", authorizerType="AWS_IAM", roleArn=a.gateway_role_arn,
                          policyEngineConfiguration={"arn": engine_arn, "mode": "ENFORCE"}, exceptionLevel="DEBUG")
    gw_id = gw["gatewayId"]
    wait(lambda: c.get_gateway(gatewayIdentifier=gw_id), what="gateway")
    print("gateway", gw_id, gw["gatewayUrl"])

    tools = json.loads((config.ROOT / "gateway" / "bank_tools.json").read_text())
    c.create_gateway_target(gatewayIdentifier=gw_id, name=config.GATEWAY_TARGET,
                            targetConfiguration={"mcp": {"lambda": {"lambdaArn": a.lambda_arn, "toolSchema": {"inlinePayload": tools}}}},
                            credentialProviderConfigurations=[{"credentialProviderType": "GATEWAY_IAM_ROLE"}])
    print("target", config.GATEWAY_TARGET, "added")

    permit = (config.ROOT / "policies" / "00_baseline_permit.cedar").read_text().replace("{{GATEWAY_ARN}}", gw["gatewayArn"])
    statements = [s.strip() + ";" for s in permit.split(";") if "permit" in s]
    for i, stmt in enumerate(statements, 1):
        body = "\n".join(line for line in stmt.splitlines() if not line.strip().startswith("//"))
        pid = c.create_policy(policyEngineId=engine_id, name=f"baseline_permit_{i}", description="Baseline: the agent may call its tools",
                              validationMode="FAIL_ON_ANY_FINDINGS", definition={"cedar": {"statement": body}})["policyId"]
        wait(lambda: c.get_policy(policyEngineId=engine_id, policyId=pid), what="policy")
    print(f"{len(statements)} baseline permit(s) ACTIVE (default deny for everything else)")

    print("\nPaste into .env:")
    print(f"GATEWAY_MODE=agentcore\nGATEWAY_URL={gw['gatewayUrl']}\nGATEWAY_ARN={gw['gatewayArn']}\nPOLICY_ENGINE_ID={engine_id}")


if __name__ == "__main__":
    main()
