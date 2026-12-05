# Merge Quest — a ForkFest Adventure

A tiny command-line **choose-your-own-adventure game** in Python 3. You play a
first-time contributor at **ForkFest**, a fictional open-source festival:
explore the venue, help fellow hackers, collect items and karma, and try to
shine on Demo Day.

Built as an entry for the **MLH Global Hack Week: Open Source Week** challenge
*"Use GitHub Copilot to Build a Simple Application"*, written with AI coding
assistance (GitHub Copilot) and human direction.

## Requirements

- Python 3 (standard library only — no third-party dependencies)

## How to run

```sh
python3 adventure.py          # play the game
python3 adventure.py --help   # show command-line help
```

Type the number of your choice at each step and press Enter. Some choices are
**locked** until you have the right item or enough karma — helping people and
exploring pays off. Pressing Ctrl-C or closing the input stream ends the game
gracefully.

## Tests

```sh
python3 test_adventure.py
```

The checks verify that every story reference resolves, every node is reachable
from the start, every path terminates at an ending, the story has at least 12
decision nodes and at least 3 endings (including a "best" ending), and that the
item/score gating in the engine behaves correctly.

## How it works

- `adventure.py` — the whole game. The story lives in the `NODES` dict at the
  top, completely separate from the engine (`Player`, `choice_available`,
  `apply_choice`, `play`), so the story can be edited without touching code.
- `test_adventure.py` — automated checks, runnable with plain `python3`.

### Mechanics

- **Karma (score):** earned by helping people — fixing Wi-Fi, mentoring a
  beginner, debugging the VR demo. High karma unlocks the best ending.
- **Inventory:** coffee, a sticker pack, Git skills, a working robot, and more.
  Some choices only appear as available once you carry the right item.

## Story map (brief)

- **Start** → sponsor **booths** (sticker trade / VR demo), the **workshop**
  tent (Git deep-dive / mentor a beginner), or the hackathon **hall**
  (robot team / pitch / fix the Wi-Fi).
- Everything converges on the **plaza**, then the **robot** project
  (debug the motor code or rewrite it), your own **pitch** (better with
  coffee!), the **evening** session (night coding, lightning talks), and
  **Demo Day prep**.
- **Judging** branches by what you bring: demo the robot or present your app —
  with **6+ karma** either one can earn the best ending.
- **Endings (4):**
  - *Community Champion* — the best ending: great demo + a day spent helping.
  - *Shipped It* — a good ending: your demo lands.
  - *Here for the Community* — no trophy, but friends and stickers galore.
  - *FOMO* — you went home early. There's always next year.

## License

MIT — fork it, remix it, ship your own festival.
