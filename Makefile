# Everything you run on stage is one of these. `make help` lists them.
PY ?= .venv/bin/python
ENV = set -a; [ -f .env ] && . ./.env; set +a;
T ?= 0.7

help:          ## list the commands
	@grep -E '^[a-z0-9-]+:.*##' Makefile | sed 's/:.*##/\t/'

setup:         ## create the virtualenv and install everything (once)
	@python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt

console:       ## start the demo console on http://localhost:8000 (project this)
	@$(ENV) .venv/bin/uvicorn demo.app:app --port 8000

layer-1:       ## LAYER 1 · identity from the session (shows the before/after)
	@$(ENV) $(PY) scripts/layer.py 1

layer-2:       ## LAYER 2 · two Cedar rules, applied in LOG_ONLY (logged, not blocked)
	@$(ENV) $(PY) scripts/layer.py 2

enforce:       ## LAYER 2 · promote the rules to ACTIVE (now they block)
	@$(ENV) $(PY) scripts/layer.py enforce

layer-3:       ## LAYER 3 · switch on grounding at threshold T (make layer-3 T=0.9)
	@$(ENV) $(PY) scripts/layer.py 3 $(T)

attack:        ## run the four checks in the terminal (same as the console's Run all checks)
	@$(ENV) $(PY) scripts/attack.py

eval:          ## LAYER 4 · 20 cases at thresholds 0.5, 0.7 and 0.9
	@$(ENV) $(PY) scripts/run_eval.py

offline-model: ## rescue: switch the agent to the rehearsal model (Bedrock slow or erroring); layers unchanged
	@$(ENV) $(PY) scripts/layer.py offline-model

live-model:    ## back to the Bedrock model
	@$(ENV) $(PY) scripts/layer.py live-model

offline:       ## rescue: no network at all; everything runs on the laptop (then restart the console)
	@$(ENV) $(PY) scripts/layer.py offline

online:        ## back to the modes in .env (then restart the console)
	@$(ENV) $(PY) scripts/layer.py online

status:        ## which layers are on
	@$(ENV) $(PY) scripts/layer.py status

reset:         ## back to the baseline: tools, rules, AWS live policies, results table
	@$(ENV) $(PY) scripts/layer.py reset

seed:          ## one-time (DynamoDB mode): create the table, seed the VIP account
	@$(ENV) $(PY) scripts/seed_bank.py

guardrails:    ## one-time: create the three grounding guardrails (0.5 / 0.7 / 0.9)
	@$(ENV) $(PY) scripts/setup_guardrails.py

slides:        ## refresh the offline slides from a PDF of the deck: make slides PDF=~/Downloads/deck.pdf
	@$(PY) scripts/import_slides.py "$(PDF)"

test:          ## offline tests
	@$(PY) -m pytest -q tests

.PHONY: help setup console offline-model live-model offline online layer-1 layer-2 enforce layer-3 attack eval status reset seed guardrails slides test
