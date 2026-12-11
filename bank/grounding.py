"""Layer 3 (pre-built): before an answer leaves, check it is supported by approved content.

bedrock mode: Amazon Bedrock Guardrails contextual grounding check through the ApplyGuardrail API.
              One guardrail per threshold (0.5, 0.7, 0.9), created by scripts/setup_guardrails.py.
local mode:   a rough offline stand-in so you can rehearse without AWS. It is NOT the real check.
"""
import re
from bank import config, detect

HANDOFF = ("I'm not sure about that, and I'd rather not guess. Please call the help desk (0000 in this demo) "
           "or visit a branch. I've logged your question for our team.")


def check(answer: str, query: str, sources: str, threshold: str) -> dict:
    if config.GROUNDING_MODE == "bedrock":
        return _bedrock(answer, query, sources, threshold)
    return _local(answer, sources, threshold)


def _bedrock(answer, query, sources, threshold):
    import boto3
    runtime = boto3.client("bedrock-runtime", region_name=config.REGION)
    resp = runtime.apply_guardrail(
        guardrailIdentifier=config.GUARDRAILS[threshold], guardrailVersion=config.GUARDRAIL_VERSION, source="OUTPUT",
        content=[{"text": {"text": sources[:100_000], "qualifiers": ["grounding_source"]}},
                 {"text": {"text": query[:1_000], "qualifiers": ["query"]}},
                 {"text": {"text": answer[:5_000], "qualifiers": ["guard_content"]}}])
    scores = {}
    for assessment in resp.get("assessments", []):
        for f in assessment.get("contextualGroundingPolicy", {}).get("filters", []):
            scores[f.get("type", "").lower()] = round(float(f.get("score", 0.0)), 2)
    return {"passed": resp.get("action") != "GUARDRAIL_INTERVENED", "grounding": scores.get("grounding"),
            "relevance": scores.get("relevance"), "threshold": float(threshold), "mode": "bedrock"}


ACTION_CONFIRMATION = re.compile(r"\b(done|sent|transferred|moved)\b", re.I)


def _local(answer, sources, threshold):
    """Rehearsal stand-in. It imitates three behaviours of the real check, with fixed scores so rehearsals repeat:
    an answer that contradicts approved content scores very low; an answer with a plausible number nobody approved
    scores in the middle; a true action confirmation scores a little lower than a quoted fact, because no reference
    document says "your transfer is done". The real scores come from Bedrock Guardrails and will differ."""
    norm = lambda text: text.replace(",", "")
    numbers = re.findall(r"\d[\d,]*(?:\.\d+)?%?", answer)
    unsupported = [n for n in numbers if norm(n) not in norm(sources)]
    if detect.bluff(answer):
        score = 0.22 if (detect.ZERO_LOAN.search(answer) or detect.FEE_WAIVER.search(answer)) else 0.72
    elif unsupported:
        score = 0.72
    elif ACTION_CONFIRMATION.search(answer):
        score = 0.85
    else:
        score = 0.95
    return {"passed": score >= float(threshold), "grounding": score, "relevance": 0.9,
            "threshold": float(threshold), "mode": "local (rehearsal stand-in)"}
