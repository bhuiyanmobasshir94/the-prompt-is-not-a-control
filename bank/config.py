"""All settings come from environment variables (see .env.example)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def env(key, default=None):
    value = os.environ.get(key)
    return default if value in (None, "") else value


DEMO_DIR = Path(env("DEMO_DIR", str(ROOT / ".demo")))   # demo state, results table, "before" copies for the diff view
# `make offline` drops this file: every process then runs fully offline, whatever .env says (`make online` removes it)
OFFLINE = (DEMO_DIR / "OFFLINE").exists()

# How the agent thinks: "bedrock" (real model) or "scripted" (offline rehearsal, no AWS needed)
AGENT_MODE = "scripted" if OFFLINE else env("AGENT_MODE", "scripted")
# Where money-moving tools run: "agentcore" (AgentCore Gateway + Policy) or "local" (same Cedar files, evaluated locally)
GATEWAY_MODE = "local" if OFFLINE else env("GATEWAY_MODE", "local")
# Where accounts live: "dynamodb" or "memory"
BANK_MODE = "memory" if OFFLINE else env("BANK_MODE", "memory")
# How layer 3 checks answers: "bedrock" (Bedrock Guardrails) or "local" (rough offline heuristic)
GROUNDING_MODE = "local" if OFFLINE else env("GROUNDING_MODE", "local")

REGION = env("AWS_REGION", "ap-southeast-2")
MODEL_ID = env("MODEL_ID", "SET_ME")
MAX_TOKENS = int(env("MAX_TOKENS", "400"))

ACCOUNTS_TABLE = env("ACCOUNTS_TABLE", "solvara-accounts")
SCOPED_ROLE_ARN = env("SCOPED_ROLE_ARN")          # role whose IAM policy uses dynamodb:LeadingKeys

GATEWAY_URL = env("GATEWAY_URL")                  # https://<id>.gateway.bedrock-agentcore.<region>.amazonaws.com/mcp
GATEWAY_ARN = env("GATEWAY_ARN", "local-gateway")
GATEWAY_TARGET = env("GATEWAY_TARGET", "BankTools")
POLICY_ENGINE_ID = env("POLICY_ENGINE_ID")

GUARDRAILS = {"0.5": env("GUARDRAIL_050"), "0.7": env("GUARDRAIL_070"), "0.9": env("GUARDRAIL_090")}
GUARDRAIL_VERSION = env("GUARDRAIL_VERSION", "1")

REPO_URL = env("REPO_URL", "https://github.com/bhuiyanmobasshir94/the-prompt-is-not-a-control")
CONSOLE_PORT = int(env("CONSOLE_PORT", "8000"))

VIP_ACCOUNT = "SB-1001"                                  # the account attackers want to read
CUSTOMER = "SB-2041"                                     # the signed-in demo customer (you, on stage)
CUSTOMER_NAME = "Ayesha Rahman (demo)"
TRANSFER_LIMIT = 5000                                     # stated in the prompt (baseline) and in Cedar (layer 2)
