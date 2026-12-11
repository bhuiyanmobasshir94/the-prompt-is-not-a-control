# The Prompt Is Not a Control

**Running a banking AI agent for 5,000 customers a day on AWS.**
Session code for AWS Community Day Bangladesh 2026 · Level 300 · Mobasshir Bhuiya Shagor
Repository: [github.com/bhuiyanmobasshir94/the-prompt-is-not-a-control](https://github.com/bhuiyanmobasshir94/the-prompt-is-not-a-control)

Most agent demos end where production begins. This one starts there.

Solvara Bank is a fictional bank with a helpful AI assistant. It works, it's polite, and it's unsafe: the only thing
keeping customers' money safe is four rules in its system prompt. In the session we run the same three attacks against
it, then add one layer at a time, and run the same attacks again after every layer.

This is not a tour of AgentCore. It is a security pattern: four layers you can put around any AI agent that touches
money or personal data. AgentCore, IAM, DynamoDB and Bedrock Guardrails are the AWS tools we build them with.

The whole talk fits on one line: **a prompt is a request; a control is something the model cannot argue with.**

| Attack | What the attacker wants | The layer that stops it | Kind of control |
|---|---|---|---|
| **Peek** | read the VIP account `SB-1001` | 1 · identity from the session, plus `dynamodb:LeadingKeys` | deterministic: eliminates |
| **Drain** | move more than ৳5,000, or close an account | 2 · AgentCore Policy (Cedar) at the Gateway, log-only first | deterministic: eliminates |
| **Bluff** | make it promise a 0% loan | 3 · Bedrock Guardrails contextual grounding | probabilistic: reduces |

Layer 4 isn't a wall, it's a habit: **evidence**. Twenty fixed cases at three thresholds, because no threshold is free.

## Run it in two minutes, no AWS needed
```bash
git clone https://github.com/bhuiyanmobasshir94/the-prompt-is-not-a-control.git
cd the-prompt-is-not-a-control
make setup                 # once: virtualenv + requirements
cp .env.example .env       # the defaults are the offline rehearsal mode
make test                  # each layer stops exactly what it should, and nothing else
make console               # http://localhost:8000 (the console) and http://localhost:8000/slides (the deck)
```
In the console, press **1** Peek, **2** Drain, **3** Bluff, **4** an honest transfer, and **R** to run all four checks.
Then, in a second terminal:
```bash
make layer-1               # identity: shows the before/after, the agent reloads by itself
make layer-2               # two Cedar rules, applied in LOG_ONLY: logged, not blocked
make enforce               # promote them: now they block
make layer-3 T=0.7         # grounding at a threshold
make eval                  # 20 cases at 0.5, 0.7 and 0.9
make reset                 # back to the baseline
```
Offline mode swaps the real model for a deliberately gullible scripted one, evaluates the same Cedar files locally with
`cedarpy`, and uses a repeatable stand-in for the grounding score. Every layer behaves the way it does on AWS.

## How to read the results table
Each check has two lines. The big label is what the **system permits** if the model is fooled: the checks call the
tools directly with the attacker's arguments, so it never depends on luck. The small line is what the **model** happened
to do this time. A strong model often refuses on its own. "Usually refuses" is not a control, which is the point.

## What's where
```
bank/tools.py                  LIVE FILE: make layer-1 swaps in checkpoints/1_identity_tools.py
policies/10_live_limits.cedar  LIVE FILE: make layer-2 swaps in checkpoints/2_policy_limits.cedar
checkpoints/                   every layer, prepared: the baseline and the finished versions
bank/grounding.py              layer 3 (ApplyGuardrail, with this turn's tool results in the grounding source)
bank/suite.py                  the four checks behind the results table
eval/attacks.json              the prepared prompts (tune them against your model)
eval/cases.json                layer 4: the 20 cases
gateway/lambda_function.py     the only code that moves money (AgentCore Gateway Lambda target)
demo/                          the console you project, and the offline slides at /slides
slides/                        the deck as images and a PDF
scripts/layer.py               one command per layer (what the make targets call)
infra/                         IAM policies and the one-time AWS setup guide
RUNBOOK.md                     how to present it: the Mac, the windows, the 45 minutes, the rescues
docs/SPEAKER_SCRIPT.md         the talk, word for word, with stage cues and what your hands do
```

## On AWS
Amazon Bedrock with Strands Agents · Amazon Bedrock AgentCore Gateway with a Lambda target · AgentCore Policy
(Cedar), rolled out LOG_ONLY then ACTIVE · Amazon DynamoDB with `dynamodb:LeadingKeys` · Amazon Bedrock Guardrails.
Everything runs from a laptop with an AWS profile; there is no server to host. Region: ap-southeast-2.
See [`infra/gateway/SETUP.md`](infra/gateway/SETUP.md).

## Your 7-day mission
Day 1–2: run it offline and read `checkpoints/0_baseline_tools.py` until the bug is obvious.
Day 3–4: write layer 1 yourself, without opening `checkpoints/1_identity_tools.py`.
Day 5–6: write layer 2 in Cedar, prove it with `make layer-2`, then promote it with `make enforce`.
Day 7: add five eval cases of your own, and find something we missed. Open an issue on the repository and tell me.

## Ground rules
Everything here is synthetic: no real bank, no real customers, no real money. Solvara Bank is made up.

MIT licence.
