# Dolly × Grok: a coding agent with its own browser

![Grok 4.7 working inside the Dolly desktop app](media/dolly-grok-real.gif)

**Dolly** is a desktop AI agent for macOS. A single conversation can write and run code in a real terminal, edit files, and drive a real browser, then check its own work.

This recording is the **actual Dolly app**, unedited apart from the caption bar and fast-forwarding through Grok's thinking time. The model is **grok-4.7**. Grok decided every step, and Dolly ran it.

Full-resolution video: [`media/dolly-grok-real.mp4`](media/dolly-grok-real.mp4) (46 s)

## The task (one message, 2026-12-10)

> Build a tiny "price-watch" CLI in a new folder (Python 3, stdlib only). It takes a product URL and a target price, fetches the page, extracts the current price, and prints BUY or WAIT. Include unit tests and make them pass. Then open https://books.toscrape.com in the browser, pick the cheapest book on the first page by reading the prices, and run your CLI against that book's page with a target of 15.00 to prove it works end to end.

## What Grok did in Dolly

| Step | Tool in Dolly | Result |
|---|---|---|
| Wrote the CLI | file editor | `price_watch.py` (128 lines) |
| Wrote the tests | file editor | `test_price_watch.py` (114 lines) |
| Read the live site | Dolly's browser | All 20 first-page prices; cheapest is *Starving Hearts*, £13.99 |
| Verified | terminal | `python3 -m unittest -v`: **14 tests OK**; CLI on the real page: **`BUY 13.99`** |

The whole job took about 2.5 minutes, most of it Grok's planning.

**Code, tests and the live browser in one window:**

![Code panel](media/03-code.jpg)
![Test run](media/04-tests.jpg)
![Browser panel](media/05-browser.jpg)

The code Grok wrote is in [`price-watch/`](price-watch/), unchanged. Run it yourself:

```
cd price-watch
python3 -m unittest -v
python3 price_watch.py "https://books.toscrape.com/catalogue/starving-hearts-triangular-trade-trilogy-1_990/index.html" 15.00
```

## Why Dolly + Grok

- **Coding and the web in one loop.** Grok writes the code, then checks it against the live page in the same conversation.
- **Dolly's browser is a real browser that belongs to the user.** It can use the user's own signed-in sessions. Logins go through a credential vault, so passwords never enter the model's context. The Grok API has `web_search` and `code_execution`, but it can't operate a user's browser or local machine. Dolly fills that gap.
- **The model is swappable.** We run every model through the same task suite and tune the harness for each model. Grok is a first-class route in that suite.

## Notes

- This demo uses books.toscrape.com, a public practice site for scraping. It needs no account, so nothing personal or paid is involved.
- Recorded on macOS on 2026-12-10. The app's source is private; this repository holds the demo and the code Grok produced.
