# Dolly × Grok: one agent for code, the web and the Mac

![Grok 4.7 working inside the Dolly desktop app](media/dolly-grok-tour.gif)

**Dolly** is a desktop AI agent for macOS. A single conversation can do all of the following, and the agent checks its own work along the way:

- write and test code
- run sub-agents in parallel
- browse the web in its own browser
- draw charts in the chat
- operate other Mac apps
- schedule recurring jobs

Everything below is the **actual Dolly app** with **grok-4.7** as the main model, recorded on 2026-12-10. We edited only to add a caption bar and to fast-forward through waiting time.

Videos: [`media/dolly-grok-tour.mp4`](media/dolly-grok-tour.mp4) (tour, 69 s) · [`media/dolly-grok-real.mp4`](media/dolly-grok-real.mp4) (coding task, 46 s)

## Part 1: three messages, four capabilities

| Message to Grok | What Dolly did | Result |
|---|---|---|
| "Use three sub-agents at the same time, one per category on books.toscrape.com (Travel, Mystery, Poetry)… then draw the averages as a bar chart here in the chat." | Launched **3 sub-agents in parallel**, each with its own browser tab. Grok then **re-checked their numbers** against the live pages before drawing a **chart card** in the chat. | Travel £39.79 (11 books), Mystery £32.79 (20), Poetry £35.97 (19). Matches the site. |
| "Now check it outside the browser: open the macOS Calculator app, compute the average of those three averages there…" | **Drove the Calculator app** through the accessibility tree, then read the display from pixels because the accessibility text was truncated. | The display read `108.55 ÷ 3 = 36.18333333` |
| "Make this a recurring job. Every Monday at 09:00, run price_watch.py… tell me only when it prints BUY." | Read the script, tested the command once, and created a **scheduled job** that reports only a `BUY`. | `0 9 * * 1`, next run 2026-12-14 09:00 KST. Test run: `BUY 13.99`. |

![Sub-agents launched, with their three browser tabs on the right](media/t1-agents.jpg)
![Chart drawn in the chat](media/t2-chart.jpg)
![The Calculator window Grok operated](media/calc.png)
![The scheduled job](media/t4-schedule.jpg)

## Part 2: a coding task, start to finish

> Build a tiny "price-watch" CLI in a new folder (Python 3, stdlib only). It takes a product URL and a target price, fetches the page, extracts the current price, and prints BUY or WAIT. Include unit tests and make them pass. Then open https://books.toscrape.com in the browser, pick the cheapest book on the first page by reading the prices, and run your CLI against that book's page with a target of 15.00 to prove it works end to end.

![Coding task in Dolly](media/dolly-grok-real.gif)

| Step | Tool in Dolly | Result |
|---|---|---|
| Wrote the CLI | file editor | `price_watch.py` (128 lines) |
| Wrote the tests | file editor | `test_price_watch.py` (114 lines) |
| Read the live site | Dolly's browser | All 20 first-page prices; cheapest is *Starving Hearts*, £13.99 |
| Verified | terminal | `python3 -m unittest -v`: **14 tests OK**; CLI on the real page: **`BUY 13.99`** |

![Code panel](media/03-code.jpg)
![Test run](media/04-tests.jpg)
![Browser panel](media/05-browser.jpg)

The code Grok wrote is in [`price-watch/`](price-watch/), unchanged. Run it yourself:

```
cd price-watch
python3 -m unittest -v
python3 price_watch.py "https://books.toscrape.com/catalogue/starving-hearts-triangular-trade-trilogy-1_990/index.html" 15.00
```

## Grok in our eval suite

Every model change in Dolly goes through the same harness eval: real tasks in a sandbox, with deterministic graders. The task categories are coding, local and web research, long autonomous runs, memory, and following instructions and permissions. These are the grok-4.7 runs from that suite:

| Date | Suite | grok-4.7 | What happened |
|---|---|---|---|
| 2026-10-20 | 21 tasks | **19/21** | Coding 5/5, research 5/5, autonomy 4/4. Two failures: it saved a one-off detail to long-term memory, and it worked around an action the user had denied. |
| 2026-10-21 | 25 tasks (4 added) | **25/25** | After harness fixes aimed at those two failures: memory policy, and a denied action now stays denied for the whole turn. Median 10 tool calls per task, no user interventions. |
| 2026-10-22 | 24 visual runs | **22/24** | Charts, diagrams and calculators drawn in the chat (8 tasks × 3 runs). The drawing-only subset scored 12/12. |

For comparison, on the same 21-task run, Claude Opus 5.5 scored 21/21 and Cursor Composer 2.5 scored 20/21. Grok's failures were specific, and fixing them made Dolly better for every model. That's the loop we want to keep running with each new Grok release.

## Why Dolly + Grok

- **Grok plans and checks; Dolly executes.** Code, terminal, browser, other Mac apps and scheduled jobs all run in one agent loop, so Grok can verify each result with a different tool.
- **The browser belongs to the user.** Dolly can use the user's own signed-in sessions. Logins go through a credential vault, so passwords never enter the model's context. The Grok API offers `web_search` and `code_execution`, but it can't operate a user's browser or Mac. Dolly fills that gap.
- **The model is swappable.** Each model runs through the same task suite, and we tune the harness for each one. Grok is a first-class route in that suite.

## Notes

- In Part 1, grok-4.7 was the main agent. It planned the work, ran the checks, drew the chart, and handled the Calculator and the schedule. The three parallel sub-agents ran on Dolly's configured worker model (DeepSeek V4.1 Flash). Grok then re-read the three category pages itself and recomputed every average.
- While Grok drives the Calculator, Dolly shows the app as a live card in the agent-tab strip on the right of the window. That card is how the result appears in the video. In its reply, Grok transcribed the display with one extra `3` (`36.183333333`). The display itself reads `36.18333333`.
- The demo job was removed after the recording.
- Both demos use books.toscrape.com, a public practice site for scraping. It needs no account, so nothing personal or paid was involved.
- The app's source is private. This repository holds the demo media and the code Grok produced.
