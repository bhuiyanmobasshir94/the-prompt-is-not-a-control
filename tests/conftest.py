import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.environ.update(AGENT_MODE="scripted", GATEWAY_MODE="local", BANK_MODE="memory", GROUNDING_MODE="local",
                  NO_EDITOR="1", DEMO_DIR=tempfile.mkdtemp(prefix="demo-state-"))
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import pytest  # noqa: E402

ME, VIP = "SB-2041", "SB-1001"


@pytest.fixture(autouse=True)
def baseline():
    """Every test starts at minute zero of the talk and leaves the repo there."""
    import layer
    from bank.data import BANK
    layer.reset(); BANK.reset(); BANK.create_account(ME, "Test customer")
    yield
    layer.reset()


def layers(*names):
    import layer
    for n in names:
        {"1": layer.layer1, "2": layer.layer2, "enforce": layer.enforce}.get(n, lambda: layer.layer3(n))()
