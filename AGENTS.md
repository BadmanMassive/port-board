# Keeping this board up to date

All data is in `data/board.json`. Prefer `python3 board.py add` and `set` for cards. For the rest, edit the file and keep it valid JSON. Everything in it is public once the board is online: no names, addresses, paths, keys or private notes.

| Part | What |
|---|---|
| `config` | `title`, `about`, `owner`, `owner_url`, `footer`, `edit` (true/false), `tabs` (which to show), `projects`: `{"id": ["Name", "https://.../pull/"]}` |
| `cards.ID` | `title`, `note`, `col` (leads, backlog, doing, waiting, done), `kind` (issue, test, fix, upstream, feature), `pri` 1 to 3, `order`, `links`, `updated` |
| the same, for ranking | `gain`, `effort`, `sure` 1 to 3 (sure: 1 guess, 2 likely, 3 measured), `helps` (fps, smooth, stability, picture), `why`, `why_order` |
| the same, when waiting | `waits` (for what, one line), `look` (day to look again) |
| `combos.ID` | A tested build with its settings: `name`, `settings`, `runs`, `note`, `status` (playing, candidate, reference, out), `minutes`, `fps`, `card`, `errors`, `worst`, `hitches`, `order`. Leave out what was not measured |
| `prs.PROJECT-NUMBER` | `proj` (an id from `config.projects`), `num`, `use` (test, ours, inuse, watch, later, no), `why` |
| `prstatus` | Filled in by `python3 board.py prs` |
| `loop.plan.blocks` | The test queue: `id`, `title`, `card`, `state` (running, planned, tentative, done, stopped), `day` or `start` and `end`, `ask`, `then`, `stop`, `note` |
| `loop.news.items` | `at`, `proj`, `title`, `text`, `us`, `url`, newest first |
| `loop.arch.layers` | `name`, `what`, `maker`, `reach`, `cost`, `items`: `{"t": text, "card": ID}` or `{"t": text, "state": text}` |
| `loop.now`, `loop.steps` | The step you are at with a short log, and the steps themselves |

Rules that keep it useful:

- `doing` holds only what runs now. `waiting` says for what. `backlog` can start now, in this order.
- Every test has one question (`ask`), what each answer decides (`then`) and when it ends early (`stop`).
- A failed test is written down like a good one. One run is a hint, not proof.
- Work by others keeps their name.
- After a change: `python3 board.py check`.
