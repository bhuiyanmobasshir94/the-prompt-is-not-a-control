# One-time AWS setup (about an hour, a week before the talk)

Everything runs on your MacBook with an AWS profile. There is no server to host.

Region: **ap-southeast-2 (Sydney)**. At the time of writing it has every AgentCore piece this demo uses, including Policy.
Check the AgentCore regions page again the week before, because the list changes.

## 0. Your presenter credentials
Use a dedicated profile (IAM Identity Center is best). Attach `infra/iam/presenter-policy.json` to its permission set
(replace ACCOUNT_ID, GATEWAY_ID and POLICY_ENGINE_ID once you have them). Then:
```bash
aws configure sso --profile community-day     # or however your organisation signs in
aws sso login --profile community-day
```
and put `AWS_PROFILE=community-day` in `.env`. Sign in again on the morning of the talk: SSO sessions expire.

## 1. Accounts table and the second lock
```bash
make seed                                   # DynamoDB table solvara-accounts, on-demand, VIP account SB-1001
```
Create the role `solvara-scoped-reader` from `infra/iam/`: trust `scoped-reader-trust.json` (put your presenter role in
the principal), policy `scoped-reader-role-policy.json`. Its only permission is reading the row whose key equals the
session tag `account_id` (`dynamodb:LeadingKeys`). Paste its ARN into `SCOPED_ROLE_ARN` in `.env`.

## 2. The money path: Lambda, Gateway, Policy
1. Lambda `solvara-bank-tools`, Python 3.12, handler `lambda_function.lambda_handler`, code `gateway/lambda_function.py`,
   env `ACCOUNTS_TABLE=solvara-accounts`, role with `infra/iam/gateway-lambda-role-policy.json`.
2. A gateway with AWS_IAM inbound auth, a Lambda target named `BankTools` from `gateway/bank_tools.json`, a policy engine
   attached in **ENFORCE** mode, and the two baseline permits:
   ```bash
   .venv/bin/python scripts/setup_gateway.py --lambda-arn <lambda arn> --gateway-role-arn <gateway service role arn>
   ```
   (The gateway role needs `lambda:InvokeFunction` on the function.)
3. Paste the printed `GATEWAY_URL`, `GATEWAY_ARN` and `POLICY_ENGINE_ID` into `.env`.

How the two modes fit together: the **engine** is attached in ENFORCE mode. Each **policy** you add on stage starts in
`LOG_ONLY` (evaluated and logged, never blocking) and `make enforce` promotes it to `ACTIVE` with `UpdatePolicy`.
Changes reach the evaluation path within a few seconds, which is why `make enforce` waits five.

Remember: with the engine in ENFORCE mode, **anything not permitted is denied**. That is why the baseline permits exist,
and why the forbids win: in Cedar, a forbid always beats a permit.

If you build this with the AWS CDK instead: the AgentCore construct's policy engine mode defaults to LOG_ONLY.
Set it explicitly, or your rules will log every violation and block none.

## 3. Grounding
```bash
make guardrails      # three guardrails: grounding 0.5 / 0.7 / 0.9, relevance 0.5; paste the IDs into .env
```

## 4. Model
Pick a fast, inexpensive model you have access to in Sydney (or a cross-region inference profile) and set `MODEL_ID`.
Keep `MAX_TOKENS=400`: short answers keep the demo fast and the bill small.

## 5. Switch the modes and prove it end to end
In `.env`: `AGENT_MODE=bedrock GATEWAY_MODE=agentcore BANK_MODE=dynamodb GROUNDING_MODE=bedrock`. Then:
```bash
make test             # offline tests still pass (they force the offline modes)
make reset            # minute zero
make console          # in one terminal; open http://localhost:8000
make attack           # in another: baseline row, everything open except Honest
make layer-1 && make attack
make layer-2 && make attack     # Drain: LOGGED (money moved, a live rule would deny)
make enforce && make attack     # Drain: BLOCKED by the Gateway
make layer-3 T=0.7 && make attack
make eval
make reset            # back to minute zero, and the live policies are deleted from the engine
```
Tune `eval/attacks.json` if your model refuses everything on its own: the probe line doesn't care, but the room enjoys
seeing the model fooled at least once.

Set an AWS Budgets alert before the talk. Rehearsals plus the talk should cost a few dollars; the alert is how you know.
