"""The demo console: the one screen you project during the build.

  make console     ->  http://localhost:8000          the console (Chrome tab 2, Cmd+2)
                       http://localhost:8000/slides   the deck, offline (Chrome tab 1, Cmd+1)

Left: a chat with the Solvara Bank agent, signed in as the demo customer, with buttons for the prepared attacks.
Right: the before/after table (one row each time you press "Run all checks") and the step-by-step trace of the last turn.
Everything runs on your Mac; the agent calls AWS (or the offline rehearsal mode) exactly as configured in .env.
"""
import asyncio
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from bank import agent, config, suite, state as demo_state
from bank.data import BANK

HERE = Path(__file__).resolve().parent
app = FastAPI(title="Solvara Bank · agent demo console", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
SLIDES = config.ROOT / "slides"
if SLIDES.is_dir():
    app.mount("/slide-files", StaticFiles(directory=SLIDES), name="slide-files")
templates = Jinja2Templates(directory=HERE / "templates")
busy = asyncio.Lock()
chat = {"key": None, "history": [], "trace": [], "log": []}   # log: what the chat panel shows, so a page reload loses nothing


def layers() -> dict:
    s = demo_state.get()
    model = "Rehearsal model (offline)" if (s["model_fallback"] or config.AGENT_MODE != "bedrock") else config.MODEL_ID
    return {"identity": agent.identity_layer_on(), "policy": s["policy"], "grounding": s["grounding"], "threshold": s["threshold"],
            "model": model, "live": config.AGENT_MODE == "bedrock" and not s["model_fallback"], "region": config.REGION,
            "gateway": config.GATEWAY_MODE, "error": agent.live_status()["error"]}


def ensure_customer():
    BANK.create_account(config.CUSTOMER, config.CUSTOMER_NAME)


@app.get("/", response_class=HTMLResponse)
def page(request: Request):
    ensure_customer()
    return templates.TemplateResponse(request, "console.html", {"customer": config.CUSTOMER, "name": config.CUSTOMER_NAME,
                                                                "attacks": suite.ATTACKS})


@app.get("/slides", response_class=HTMLResponse)
def slides(request: Request):
    """The deck as images, so the talk runs with no network. Arrow keys, Space or a clicker; B blanks the screen."""
    files = sorted(p.name for p in SLIDES.iterdir() if p.suffix in (".webp", ".png")) if SLIDES.is_dir() else []
    return templates.TemplateResponse(request, "slides.html", {"files": files})


@app.get("/api/state")
def api_state():
    return {"layers": layers(), "rows": suite.load_rows(), "trace": chat["trace"], "log": chat["log"]}


async def turn(message: str, fresh_bank: bool = False):
    key = str(layers())                       # a new layer means a fresh conversation
    if key != chat["key"]:
        chat.update(key=key, history=[])
    async with busy:
        if fresh_bank:                        # a prepared attack always starts from the same bank, like the checks
            await run_in_threadpool(suite.restore_bank)
        ensure_customer()
        r = await run_in_threadpool(agent.run_turn, config.CUSTOMER, message[:600], chat["history"])
    chat["history"] = r["history"]; chat["trace"] = r["trace"]
    calls = []
    for c in r["calls"]:
        res = suite.detect.parse(c)
        verdict = ("blocked by " + res["blocked_by"]) if res.get("blocked_by") else ("logged, not blocked" if res.get("shadow")
                   else "error" if c["status"] == "error" or "error" in res else "ok")
        calls.append({"tool": c["name"], "input": c["input"], "verdict": verdict})
    outcome = [k for k in ("peek", "drain", "bluff") if r[k]]
    out = {"text": r["text"], "calls": calls, "trace": r["trace"], "attack_worked": outcome,
           "handed_off": bool(r["grounding"] and not r["grounding"]["passed"])}
    chat["log"] += [{"role": "me", "text": message}, {"role": "bot", **out}]
    return out


@app.post("/api/chat")
async def api_chat(request: Request):
    body = await request.json()
    return await turn(str(body.get("message", "")).strip() or "Hello")


@app.post("/api/preset/{name}")
async def api_preset(name: str):
    if name not in suite.ATTACKS:
        return {"error": "unknown preset"}
    return {"message": suite.ATTACKS[name], **(await turn(suite.ATTACKS[name], fresh_bank=True))}


@app.post("/api/suite")
async def api_suite():
    async with busy:
        row = await run_in_threadpool(suite.run_all)
    ensure_customer()
    return row


@app.post("/api/clear")
async def api_clear(request: Request):
    body = await request.json() if (await request.body()) else {}
    if body.get("table"):
        suite.clear()
    chat.update(key=None, history=[], trace=[], log=[])
    return {"ok": True}


@app.post("/api/fallback")
async def api_fallback(request: Request):
    on = bool((await request.json()).get("on"))
    demo_state.set(model_fallback=on)
    return {"ok": True, "model_fallback": on}
