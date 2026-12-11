"""What is switched on right now. Written by scripts/layer.py, read by the agent and the demo console.

identity  is not stored: it is read from bank/tools.py itself (does get_balance still take an account_id?)
policy    "off", "LOG_ONLY" or "ACTIVE"   (layer 2: make layer-2, then make enforce)
grounding true/false, with a threshold     (layer 3: make layer-3 T=0.7)
"""
import json

from bank import config

FILE = config.DEMO_DIR / "state.json"
DEFAULT = {"policy": "off", "grounding": False, "threshold": "0.7", "model_fallback": False}


def get() -> dict:
    try:
        return {**DEFAULT, **json.loads(FILE.read_text())}
    except (FileNotFoundError, json.JSONDecodeError):
        return dict(DEFAULT)


def set(**changes) -> dict:
    current = {**get(), **changes}
    config.DEMO_DIR.mkdir(exist_ok=True)
    FILE.write_text(json.dumps(current, indent=1))
    return current


def reset():
    FILE.unlink(missing_ok=True)
