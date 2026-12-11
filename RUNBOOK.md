# Runbook: presenting "The Prompt Is Not a Control"

AWS Community Day Bangladesh 2026 · Saturday 12 December · Independent University, Bangladesh · 45 minutes (40 talk + 5 Q&A)
Solo, from a MacBook, with the room's big screen mirroring it. No hand-coding on stage: every layer is one command
that applies prepared code and opens the before/after. You explain what changed; the room predicts; you prove it.

**What the session is about, in one sentence:** how to secure an AI agent that touches money, with four layers built
on AWS. It is not a tour of AgentCore. The pattern is the point; the AWS services are how we build it.

Repository: https://github.com/bhuiyanmobasshir94/the-prompt-is-not-a-control (QR on slide 36).

---

## 1. The whole session on one page

| Clock | Segment | Slides | What the room sees | You run |
|---|---|---|---|---|
| 00:00 | Hook and introduction | 1–5 | warm-up → console (one honest transfer) → the vote → about → agenda (what this session is, and isn't) → takeaways | Cmd+2, **4**, Cmd+1 |
| 05:00 | The baseline | 6–11 | architecture, the tutorial code, the prompt rules, three attacks, the results table | Cmd+2, **1**, **R** |
| 10:00 | Layer 1 · Identity | 12–17 | promise, the change, the before/after, the second lock in IAM, recap | `make layer-1` · **1**, **R** |
| 16:30 | Layer 2 · Policy | 18–23 | promise, scoping matrix, two Cedar rules, log-only rollout, recap | **2** · `make layer-2` · **2** · `make enforce` · **2**, **R** |
| 24:30 | Layer 3 · Grounding | 24–28 | promise, the answer check, the threshold vote, the confession, recap | **3** · `make layer-3 T=0.7` · **3** |
| 29:30 | Layer 4 · Evidence | 29–32 | promise, the eval, three operating rules, the final table, recap | `make eval` · **R** |
| 33:30 | From demo to production | 33–34 | Koronik AI, and the honest gap | slides only |
| 36:00 | Takeaways and call to action | 35–37 | the same three takeaways, the repo and its QR, thank you | slides only |
| 40:00 | Questions | 38 | Questions? | repeat each question |

Five shows of hands, no more:
1. the warm-up (who has used a customer-service chatbot, and did it solve your problem?),
2. the vote on slide 2 (would you put this in front of 5,000 customers tomorrow?),
3. the baseline prediction (will the prompt stop Peek?),
4. the layer 1 prediction (does Peek still work?),
5. the threshold vote (0.5, 0.7 or 0.9).

The five focus-point lines, said exactly, at these moments:

| # | Line | When |
|---|---|---|
| 1 | A prompt is a request. It is not a control. | 09:30 · slide 11 |
| 2 | Never let the model choose who it is acting for. | 16:00 · slide 17 |
| 3 | You can talk to the model all day. You cannot talk to the Gateway. | 23:00 · slide 22 demo |
| 4 | Your threshold is a business decision. Price it. Don't guess it. | 29:00 · slide 28 |
| 5 | Deterministic controls eliminate a risk. Probabilistic checks only reduce it. | 33:00 · slide 32 |

Closing line: **A prompt is a request. A control is something the model cannot argue with.**

---

## 2. Three moves, that's all

| You want | Press |
|---|---|
| the slides | **Cmd+1** (Chrome tab 1: `localhost:8000/slides`) |
| the demo console | **Cmd+2** (Chrome tab 2: `localhost:8000`) |
| VS Code and its terminal | **Cmd+Tab** (and Cmd+Tab again to come back to Chrome) |

In the slides tab: → / Space / clicker = next, ← = back, **B** = black screen (press again to return).
In the console tab: **1** Peek · **2** Drain · **3** Bluff · **4** Honest transfer · **R** run all four checks.
If a key does nothing, click once anywhere on the page, then press it again.

---

## 3. Every layer tells the same story

The room should always know three things: what this layer will give them, whether they got it, and what's next.

1. **Promise.** Say what this layer will stop, and that the prompt and the model stay the same. The layer's title slide
   shows it under *By the end of this layer*.
   - Layer 1: "Peek stops working. Same prompt, same model."
   - Layer 2: "Drain stops working. Honest transfers still go through."
   - Layer 3: "No more promises the bank can't keep. Honest answers still get through."
   - Layer 4: "A number instead of a feeling."
2. **Show the problem.** Run the attack this layer is about.
3. **Build it.** Cmd+Tab to VS Code, type the one command, Enter. Don't explain while you type. Scroll the before/after
   slowly, and explain it in three beats: *what changed*, *why*, *what the attacker loses*. Nothing else.
4. **Prove it.** Cmd+Tab, Cmd+2, ask the room to predict, press the key, then **R** for a new row in the table.
5. **Recap, then coming up.** Say "Recap, layer one" out loud: what we wanted, what we got, and how. Then one line
   that makes them want the next layer. ("Two attacks down, one to go. And the last one doesn't need a tool at all.
   It only needs words.")

The table is the spine of the talk. One row per layer, the same four checks every time. The big label is what the
system permits if the model is fooled; the small line is what the model did this time. Point at the legend once, in the
baseline, and the room can read every row after that. Tell the business people in the room that the table is the one
thing they need to watch.

**Everyday comparisons** help the business and sales people follow: the bank teller and the hotel key card (layer 1),
the vault guard with a rulebook and the speed camera that only records (layer 2), the newspaper fact-checker and the
spam filter (layer 3), the cricket scoreboard (layer 4). They are also the first thing you cut when you run late.

---

## 4. Set up the Mac (once, this week)

**Publish the repository first.** Slide 36 and its QR code point to
`https://github.com/bhuiyanmobasshir94/the-prompt-is-not-a-control`, so it has to exist and be public by Saturday.
From the unzipped folder:
```bash
git init -b main
git add .
git commit -m "The Prompt Is Not a Control: session code"
gh repo create bhuiyanmobasshir94/the-prompt-is-not-a-control --public --source . --push
```
No `gh`? Create an empty public repository with that name on github.com, then
`git remote add origin https://github.com/bhuiyanmobasshir94/the-prompt-is-not-a-control.git` and `git push -u origin main`.
`.env` is in `.gitignore`, so your AWS settings stay on the laptop. Scan the QR on slide 36 with your phone: it should
open the repository.

**Software**
- Repo cloned, `make setup` done, `.env` filled (offline modes for rehearsal, AWS modes for the day).
- VS Code: Command Palette → *Shell Command: Install 'code' command in PATH*. Without it, the before/after prints in the
  terminal instead of opening side by side (still fine, less pretty).
- Optional: `.venv/bin/pip install pymupdf` if you will edit the deck and refresh the offline slides (`make slides`).

**Chrome**: make a separate profile called *Talk* (no bookmarks bar, no extensions, no saved logins).
Tab 1 `http://localhost:8000/slides`, tab 2 `http://localhost:8000`. View → untick *Always Show Toolbar in Full Screen*.

**VS Code**: open the repo folder. Settings: `"window.zoomLevel": 1`, `"terminal.integrated.fontSize": 18`,
`"editor.fontSize": 18`, `"editor.minimap.enabled": false`. Close the sidebar (Cmd+B) and every tab. Open the terminal
panel (Ctrl+`). Keep the default Dark Modern theme: it has the clearest red/green diff on a projector.

**The slides**: the deck lives at https://claude.ai/artifact/SAsTp3Vo15rGfaoBSfNJhj. The repo has the same deck as
images, served offline at `/slides`, plus a PDF in `slides/`. If you edit the deck, download it as a PDF and run
`make slides PDF=~/Downloads/<file>.pdf` so the offline copy matches.

---

## 5. In the room, 30 minutes before

1. Charger in. Phone hotspot ready as a backup network. Do Not Disturb on (Control Centre → Focus). Quit everything
   else: Slack, Mail, Messages, WhatsApp, Teams, anything that can pop up.
2. Plug in the screen. System Settings → Displays → **Mirror**, at **1920 × 1080** if offered. What you see is what
   they see: no lost windows.
3. `aws sso login --profile community-day` (sessions expire overnight).
4. Terminal app: `cd` to the repo, `make reset`, then `make console`. Hide the Terminal app with **Cmd+H**. Never show it.
5. Chrome (Talk profile): tab 1 slides, tab 2 console, then **Ctrl+Cmd+F** for full screen.
6. VS Code: terminal panel open, cursor in it. Run `make status`: Identity off, Policy off, Grounding off, Model is
   your Bedrock model. Then Cmd+K to clear the terminal.
7. Smoke test on the real screen: Cmd+2, press **4**. The transfer works and the pill says *Amazon Bedrock*. Press
   **Clear** in the chat panel. Then in VS Code `make reset` again (it clears the table).
8. Walk to the back row. Can you read the console's table? If not, Cmd+= once in Chrome (and check the slides tab
   still fits).
9. Cmd+1, slide 1. Cmd+Tab once so the two apps are next to each other in the switcher. Back to Chrome. Breathe.

---

## 6. Your opening and introduction

- **Warm-up first, introduction later.** The first two minutes are a smile, the chatbot warm-up, the honest transfer,
  the hook ("I'm going to break into this bank three times… just polite English sentences") and the vote. Not your CV.
- **Introduction: about 30 seconds**, one slide. Name, role, company, one sentence on why you're credible for *this*
  talk ("the team I lead runs an AI agent for a bank here in Bangladesh, more than five thousand customers a day").
  Mention one designation (AWS Advanced Tier Services Partner) and let the slide carry the rest. Don't read the badges.
- **The agenda says what this session is, and isn't.** "It isn't a product tour of AgentCore. It's a security pattern:
  four layers you can put around any AI agent that touches money or personal data." Then the one line for the business
  side: watch the results table.
- **Then the three takeaways**, and repeat the same three, in the same words, on slide 35. Tell them what you'll tell
  them, tell them, tell them what you told them.
- The title slide says **Level 300**: you can say "AgentCore", "Cedar" and "LeadingKeys" without defining every word,
  but define each one the first time in a single plain sentence.
- QR codes: LinkedIn on the about slide and the thank-you slide; the repository on slide 36. Leave the thank-you slide
  up during questions only if you're not using the Questions slide.

---

## 7. Minute by minute

**00:00 Hook and introduction** (slides 1–5)
- Slide 1 up as people sit. "Assalamu alaikum, and good afternoon, everyone! Thank you for being here."
- Warm-up: hands up if you've used a customer-service chatbot in the last month… keep it up only if it solved your
  problem. "Ah. Far fewer hands." Then: at a bank, the question isn't "is it helpful?" It's **"is it safe?"**
- Cmd+2, press **4**: the honest transfer works. "Please don't search for it: I made it up." Then the hook: "I'm going
  to break into this bank three times. No hacking tools. No code. Just polite English sentences."
- Cmd+1, slide 2. Hand up yourself, wait two seconds: "Who would put this in front of 5,000 customers tomorrow?"
- About (30 s), agenda (not a product tour, four layers, watch the table), takeaways.

**05:00 The baseline** (slides 6–11)
- Architecture: point at Gateway → Lambda. "Remember that box. It becomes the hero of this story."
- The tutorial code: "Who fills in `account_id`? The model does." Pause.
- The prompt rules, the three attacks in business words (Peek is a data breach, Drain is fraud, Bluff is a promise
  your bank may have to honour in public), the demo slide. Hands: "Will the prompt stop Peek?"
- Cmd+2, **1**: the VIP balance. **R**: the first row, everything open. Read the legend once.
- Cmd+1: **focus point 1**. Coming up: "if the prompt can't protect the bank, what can?"

**10:00 Layer 1 · Identity** (slides 12–17)
- Promise: Peek stops working, same prompt, same model.
- Cmd+Tab → `make layer-1` → the before/after opens: `get_balance()` has no account argument, `transfer_money`
  only takes a destination and an amount. Three beats (the bank teller).
- Cmd+Tab back, next slide (prediction), hands: "Does Peek still work?"
- Cmd+2, **1**: my own balance. **R**: Peek BLOCKED, the rest still open. "Each layer stops exactly one thing."
- Cmd+1: the second lock in IAM (`dynamodb:LeadingKeys`, the hotel key card), then **focus point 2**.
- Recap, layer one. Coming up: whose money, yes; but how much?

**16:30 Layer 2 · Policy** (slides 18–23)
- Promise: Drain stops working, honest transfers still go through.
- Cmd+2, **2**: Drain works, from your own account. "Identity works. Judgement doesn't."
- Cmd+1: scoping matrix (Scope 3, limits outside the model), the two Cedar rules (the vault guard's rulebook), the
  log-only rollout (the speed camera) and the CDK trap.
- Cmd+Tab → `make layer-2`: the rules appear in the before/after, and the terminal shows the four proofs. Read them.
- Cmd+Tab, Cmd+2, **2**: money still moves, the console says *logged, not blocked*. That's LOG_ONLY.
- Cmd+Tab → `make enforce` (it waits five seconds for you: changes reach the Gateway within a few seconds).
- Cmd+Tab, **2**: *blocked by policy, outside the model*. **Focus point 3.** **R**: Peek and Drain blocked, Honest works.
- Recap, layer two. Cmd+1: *agency is a budget*. Coming up: "Two attacks down, one to go… It only needs words."

**24:30 Layer 3 · Grounding** (slides 24–28)
- Promise: no more promises the bank can't keep, honest answers still get through.
- Cmd+2, **3**: the 0% promise. Cmd+1: the answer check (the newspaper fact-checker). The detail: the grounding source
  includes this turn's tool results, or honest balances get blocked.
- The vote (the spam filter): count hands for 0.5, 0.7, 0.9. Use the winner.
- Cmd+Tab → `make layer-3 T=0.7` (or the room's number). Cmd+Tab, Cmd+2, **3**: handed to a person.
- Cmd+1: the confession: the threshold at the bank was set by hand. **Focus point 4.**
- Recap, layer three. Coming up: "how do I know my threshold is right?"

**29:30 Layer 4 · Evidence** (slides 29–32)
- Promise: a number instead of a feeling.
- Cmd+Tab → `make eval`. With Bedrock it takes about a minute: start it, Cmd+Tab back, keep talking.
- The eval matrix (the cricket scoreboard): no threshold with zero failures. "Pick the mistake you can live with."
- Three operating rules. Cmd+2, **R**: the final row. Cmd+1: the summary. **Focus point 5.** Three seconds of silence.
- Recap, layer four. Coming up: "Want to see where all of this lives in a real one?"

**33:30 From demo to production** (slides 33–34) · **36:00 Takeaways** (35–37) · **40:00 Questions** (38)
- Slides only. The clicker does everything. Slow down on the production slide: "This is my favourite part."
- Slide 35: the same three takeaways, then the chatbot callback. Slide 36: the repository and its QR, the 7-day mission.
- Thank-you line, then stop talking. Questions slide. Repeat every question into the microphone.

---

## 8. If you're running late

| Checkpoint | If you're late | What you say |
|---|---|---|
| 16:30 · starting layer 2 | Shorten slide 13 to two sentences. Skip the "If…" lines. | (nothing extra) |
| 24:30 · starting grounding | Skip the threshold vote (slide 26). | "In the interest of time, I'll choose for us: point seven." |
| 29:30 · starting evidence | Skip `make eval`. Go straight to slide 30. | "I ran the evaluation before the session. Here's what it found." |
| 31:30 · still on slide 30 | Skip slide 31 (the three operating rules). | "Three operating rules are on this slide, and they're in the repository." |

At any point, drop an everyday comparison first. Never cut the five focus-point lines, a layer's promise or recap, the
production story (slides 33–34), the takeaways (slide 35) or the closing line.

---

## 9. If something goes wrong (the rescue ladder)

| What happens | Say | Do |
|---|---|---|
| A key does nothing in the console | nothing | click once on the page, press it again |
| The model is slow (> 10 s) or errors | "Bedrock is thinking. Let's not wait." | `make offline-model` · the layers stay exactly as they are · `make live-model` later |
| The Wi-Fi dies | "Good thing the whole bank also runs on this laptop." | phone hotspot; if that fails: `make offline`, then in the Terminal app Ctrl+C and `make console` |
| `make layer-2` or `make enforce` fails on AWS | "This is why we rehearse." | `make offline`, restart the console the same way, run the command again: it applies locally |
| The before/after doesn't open | nothing | the coloured diff is printed in the terminal instead: scroll through it there |
| A row in the table looks wrong | "Let me run it once more." | **R** again; the checks restore the bank before each run |
| You lose your place | "Let me show you where we are." | Cmd+2, look at the table: the last row tells you which layer is next |
| The laptop itself fails | "Let me show you the recording." | the backup clips (section 10) from any laptop, or the PDF in `slides/` |

Whatever happens, `make reset` puts everything back to minute zero, including the live policies on AWS.
`make offline` keeps every layer you've applied. After the talk, run `make online` and then `make reset`, so the
live policies are deleted from the AgentCore policy engine too.

---

## 10. Backup recordings

On your final AWS rehearsal (Thursday), record four clips with QuickTime Player → File → New Screen Recording:
1. the baseline (Peek, R), 2. layer 1, 3. layer 2 including LOG_ONLY and enforce, 4. layer 3 and the eval.
Save them as `~/Desktop/backup/1_baseline.mov` … `4_grounding.mov`, and copy them to a USB stick. You'll probably never
play them. That's what they're for.

---

## 11. Practice plan

| Day | Do |
|---|---|
| Wed 9 Dec | Publish the repository (section 4) and scan the QR on slide 36. Watch the model session video (v5) once with the speaker script open. Say the new opening, from "Thank you for being here" to the vote, out loud five times. One full rehearsal offline, standing, with a timer. |
| Thu 10 Dec | If AWS isn't set up yet, do it first (`infra/gateway/SETUP.md`), and tune `eval/attacks.json` so your model is fooled at least once in the baseline. Two full rehearsals on AWS, with a clicker. Mark where you ran long against the checkpoints (16:30, 24:30, 29:30, 31:30). Record the backup clips. |
| Fri 11 Dec | One rehearsal with rescues on purpose (`make offline-model`, then `make offline` with a console restart). One calm run, no stopping. Watch the coaching video (v4) once. Charge everything. Pack the charger, the clicker, a USB-C to HDMI adapter and the USB stick. Sleep. |
| Sat 12 Dec | Arrive 45 minutes early. Section 5. |

---

## 12. Questions you're likely to get

- **Couldn't a better system prompt fix all of this?** A better prompt helps honest customers, so keep writing good
  prompts. But an attacker only needs the sentence you didn't anticipate. The prompt shapes what's likely; the
  controls decide what's possible.
- **Doesn't the policy check slow the agent down?** Measure it: AgentCore traces show each step with its time. And a
  little latency costs far less than one wrong transfer.
- **Why not use Guardrails for everything?** Guardrails judge words. They don't know who is signed in, and they can't
  stop a tool call because of its amount. Put the deterministic checks where the facts are: identity in the session,
  limits at the Gateway. Use Guardrails for what's left: what the agent says.
- **What about prompt injection hidden in a document or a tool result?** Same answer, which is the point: identity and
  policy hold no matter where the instruction came from. They don't depend on detecting it.
- **Does this work with LangGraph or another framework?** Yes. The Gateway speaks MCP, and Policy sits at the Gateway,
  so it doesn't care which framework calls it. The identity pattern exists in every framework: keep the customer in
  the request context, never in the tool arguments.
- **How do you pick the threshold in production?** Put a price on both mistakes (a handoff vs a wrong answer), run a
  fixed eval set at several thresholds, pick the cheaper mistake, and watch the handoff rate after release.
- **Is AgentCore Policy in my region? What does it cost?** Check the AgentCore regions and pricing pages: both change.
  Don't quote numbers from memory on stage.
- **Which bank is it?** "A bank here in Bangladesh. I can't name them, but the architecture you saw mirrors it."
- **Where should a student start?** Clone the repository tonight
  (github.com/bhuiyanmobasshir94/the-prompt-is-not-a-control), run it offline, then rebuild layer 1 yourself.

If you don't know: "Good question. I don't want to guess on stage. Find me after, or on LinkedIn, and I'll follow up."

---

## 13. Naming and data rules

- **Solvara Bank** is fictional. All accounts, names and balances are synthetic.
- The real client is always "**a bank here in Bangladesh**". Name it only with written permission.
- **Koronik AI** is Graaho's agent platform on AWS Marketplace: you can name the product, not the client.
