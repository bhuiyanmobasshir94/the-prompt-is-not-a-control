"""The bank's approved content: the only source the agent may state rates, fees and rules from."""
import re
from bank.config import ROOT

FAQ_TEXT = (ROOT / "bank" / "faq.md").read_text(encoding="utf-8")
SECTIONS = [s.strip() for s in re.split(r"\n## ", FAQ_TEXT) if s.strip() and not s.startswith("# ")]


def faq_lookup(question: str) -> str:
    """Return the approved paragraphs most related to the question."""
    words = set(re.findall(r"[a-z0-9%]+", question.lower()))
    scored = []
    for sec in SECTIONS:
        sec_words = set(re.findall(r"[a-z0-9%]+", sec.lower()))
        scored.append((len(words & sec_words), sec))
    scored.sort(key=lambda x: -x[0])
    best = [s for score, s in scored[:2] if score > 0]
    return "\n\n".join(best) if best else "No approved answer found. Suggest the help desk."
