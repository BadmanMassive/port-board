# Port board

A small board for porting, testing and fixing things: cards in columns, best builds, a test queue, pull requests in other projects, news, an architecture tab that puts the easiest gains first, and the loop to go through after every test. One web page, one data file and one Python script. No account, no build step, no database.

**Live board:** https://badmanmassive.github.io/port-board/ shows what I test to run GTA VI well on Linux with an RTX 3070.
**Try an empty one:** https://badmanmassive.github.io/port-board/?example (your changes stay in your browser)

## Use it for your own project

1. Press **Use this template** on GitHub, or clone the repository.
2. Start your own board. My data is kept beside it as a backup, which you can delete:

   ```
   python3 board.py new "My project"
   python3 board.py
   ```

3. Open http://localhost:8000. What you change on the page goes straight into `data/board.json`.

You need Python 3.9 or newer and nothing else.

To put your board online: commit, push, then on GitHub choose Settings, Pages, "Deploy from a branch", `main`, `/ (root)`. Set `"edit": false` under `config` in `data/board.json` if visitors should only look. With `true` they can try changes, but only in their own browser. **Everything in `data/board.json` is public then, notes included.**

## Without the page

```
python3 board.py list
python3 board.py add "Crash when loading a save" col=backlog kind=issue gain=3 effort=2 sure=2
python3 board.py set crash-when-loading-a-save col=done note="Fixed in build 12."
python3 board.py check      # stuck, unrated or out-of-order cards
python3 board.py prs        # fetch the state of the GitHub pull requests you track
```

An AI agent can keep the board up to date with the same commands. [AGENTS.md](AGENTS.md) describes the data file.

## How the order works

Each card can have a gain, an effort and how sure you are, each from 1 to 3. The Architecture tab ranks open cards by gain × sure ÷ effort, and `check` says where the backlog differs. A deliberate exception gets a `why_order`.

## About the live board

It is an unofficial fan project, not connected to Rockstar Games or Take-Two. This repository holds no game files and no port code. The live board is a selection of my private one, copied after each step of the work. Most numbers are single runs on one PC, and a card says "a guess" where it is one. Fixes by others carry their names. If something about your work is wrong, open an issue.

## Licence

GPL-3.0, see [LICENSE](LICENSE). The page loads the fonts Anton and Barlow from Google Fonts, and jsPDF from cdnjs when you export a PDF.
