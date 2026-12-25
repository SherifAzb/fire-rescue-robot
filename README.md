# Fire Rescue Robot

A grid game where a robot has to rescue trapped people from a burning building, one at a time,
before the fire reaches them. The robot is a goal-based agent that plans its own routes with
**BFS**, **DFS** and **Greedy Best-First search**.

Built for the Artificial Intelligence course at the Faculty of Computers and Artificial Intelligence.

**Play it online: [sherifazb.github.io/fire-rescue-robot](https://sherifazb.github.io/fire-rescue-robot/)**
— the fast version, a single HTML page. Keyboard control (arrows / `W A S D`, `Space` to wait, `H` for a
hint, `R` to restart, `N` for a new map, `M` for sound), sound effects and instant moves with no server
round trip.

The same game also runs as a Streamlit app:
[fire-rescue-robot.streamlit.app](https://fire-rescue-robot.streamlit.app/), which is where a score is
saved to the shared leaderboard. Both layouts are built around a 390×844 screen (iPhone 13): the board,
the full control pad and the action buttons fit on one screen without scrolling.

---

## Screenshots

| Start — the robot begins at the exit door | Hint — the agent's safe route is drawn |
|---|---|
| ![Start of the game](screenshots/01-start.png) | ![Agent hint path](screenshots/03-hint.png) |

| The agent playing, with the fire spreading | End of the mission |
|---|---|
| ![Agent playing](screenshots/04-agent-running.png) | ![End of the mission](screenshots/05-agent-end.png) |

On a phone (iPhone 13, 390×844): the board, the control pad and the action buttons fit on one screen.

<img src="screenshots/mobile-top.png" width="290" alt="Fire Rescue Robot on an iPhone 13">

---

## The game

A building on a grid. The fire starts in one cell and spreads every few turns in the four directions;
walls stop it. The robot starts at the exit, must reach each trapped person, pick them up and carry
them back to the exit — **one at a time** — before the fire reaches them or the robot.

The mission ends when everyone is rescued, the robot burns, nobody can be rescued safely any more,
or the 300-turn limit is reached.

| Symbol | Meaning |
|---|---|
| `R` blue | Robot (`R+P` while carrying someone) |
| `P1`–`P4` yellow | Trapped person, numbered in priority order |
| `EXIT` green | Exit door |
| Red | Fire |
| Grey | Wall |
| Purple | The route the agent suggests |

Small numbers in the corners are the turn on which the fire reaches that cell.

---

## How to play

**Manual mode.** Use the arrow pad: up, down, left, right, and the pause button in the middle to wait a
turn without moving. *Hint* asks the agent for a safe route, *New map* jumps to a fresh building, and the
🔊 button beside it turns the sound off and on.

**Agent mode.** Switch the mode to *Agent*, choose an algorithm, and press *Run agent* to watch it play,
or *Single step* to advance one turn at a time.

**Settings.**

| Control | Effect |
|---|---|
| Level | Easy (3 people, slow fire), Medium (4 people), Hard (6 people, fast fire) |
| Algorithm | Which search the agent uses: BFS, DFS or Greedy |
| Map seed | Regenerates the same map, so a case can be reproduced or compared |
| New map | Jumps to a fresh map |

---

## Sound and the leaderboard

**Sound.** Moving, picking someone up, a rescue, a person lost to the fire, the win and the loss each
have a short sound. They are generated in Python as small WAV clips and played by the app itself, so
there are no audio files in the repository and nothing extra to load. Browsers only allow sound after
the page has been touched, so the first tap on a button starts it; the 🔊 button mutes everything.

**Leaderboard.** When a mission ends, type your name and press *Save score*. The score is

```
points = people rescued × 1000 + (300 − turns) × 5 + 250 if the robot survived
```

and the entry keeps your name, points, people rescued, turns, level and mode. Entries are written to
[`scores.json`](https://github.com/SherifAzb/fire-rescue-leaderboard/blob/main/scores.json) in a separate
public repository through the GitHub API, so the table is shared by everyone who plays and survives app
restarts and redeploys — it is real storage, not a placeholder. The app reads the same file to show the
top six. If GitHub cannot be reached the card says so and the result stays on the screen; nothing is
faked.

The app needs one secret for this, `GITHUB_TOKEN`, with contents write access to that repository.
Without it the leaderboard shows as offline and the game still plays.

---

## Algorithms

Every search function returns `(path, expanded)`: the cells from the step after the start to the goal
(`None` if there is no route), and how many cells the algorithm examined.

| Algorithm | Where it is used in the game |
|---|---|
| **BFS** | The robot's shortest safe route, and the arrival time of the fire at every cell (multi-source BFS) |
| **DFS** | Checking that every person is reachable when a map is generated, and as an option for the robot |
| **Greedy Best-First** | A fast route using only the Manhattan heuristic `h(n)` |

**BFS** uses a FIFO queue, so it guarantees the shortest path. **DFS** uses a LIFO stack and goes deep,
so its routes are longer. **Greedy** uses a priority queue on `h(n)` alone: it expands far fewer cells
but does not guarantee the shortest path.

### The agent (PEAS)

- **Performance:** people rescued, robot alive, fewer steps.
- **Environment:** a grid with walls, fire, people and an exit — fully observable, deterministic, dynamic.
- **Actuators:** move up / down / left / right, or wait.
- **Sensors:** the agent sees the whole map.
- **Agent type:** goal-based, running the **Sense → Think → Act** loop every turn.

Each turn: if it is carrying someone, the goal is the exit. Otherwise it computes an outbound and a
return route for every person, keeps only the pairs that are safe from the fire, and goes for the
person the fire reaches first (the shortest trip breaks ties). If no safe target exists, it retreats
towards the exit or moves away from the fire.

### Comparison

These numbers are not estimates. `analysis.py` plays 100 maps per algorithm on the same seeds at Medium
level and averages the results; the output is stored in `results.json` and shown inside the app.

| Algorithm | Rescue rate | Avg. turns | Avg. cells expanded |
|---|---|---|---|
| BFS | 54.0% | 54.2 | 1,050 |
| Greedy | 52.5% | 54.3 | 327 |
| DFS | 33.0% | 67.6 | 2,294 |

BFS rescues the most people because it always finds the shortest safe route. Greedy is almost as good
while examining about a third of the cells. DFS is weakest here: its routes are long and winding, and
the fire outruns them.

Two properties worth knowing before reading the table as a verdict:

- **DFS here is depth-improving.** It revisits a cell when it reaches it by a shorter route, because
  time matters once the fire is spreading. That is why its expanded-cell count is high.
- **Greedy is incomplete under fire deadlines.** It closes a cell the first time it sees it, so it can
  miss a safe route that BFS would find. That trade-off is the point of the comparison.

---

## How it was built

The project started as a **Jupyter notebook** holding the algorithms, the game and the analysis, then
gained a **Tkinter** desktop interface. The online version is the same engine behind a web interface,
because Tkinter cannot run on a server.

1. **Engine (`game.py`)** — the notebook code moved across unchanged: `bfs`, `dfs`, `greedy`, the
   `FireRescue` game class and the `RescueAgent` class, with the drawing removed.
2. **Web interface (`app.py`)** — Streamlit, with the same colour palette as the desktop version. The
   board is drawn in HTML/CSS instead of matplotlib, so it stays fast and sharp in the browser.
3. **Analysis (`analysis.py`)** — plays 100 maps per algorithm and writes `results.json`, which the app
   reads for its comparison table.

Both versions share the same rules: the same fire spread, the same fire-arrival timing, the same rescue
priorities and the same expanded-cell counter.

```
fire-rescue-robot/
├── app.py                      # web version (Streamlit)
├── leaderboard.py              # persistent leaderboard (GitHub-backed JSON file)
├── game.py                     # game engine + BFS / DFS / Greedy
├── analysis.py                 # algorithm comparison over 100 maps
├── results.json                # output of the comparison
├── screenshots/                # screenshots used above
├── desktop/
│   ├── fire_rescue_robot.ipynb # original notebook (Arabic: explanation, analysis, game)
│   └── fire_rescue_gui.py      # original desktop version (Tkinter)
└── requirements.txt
```

**Which version is which:** `desktop/fire_rescue_gui.py` is the desktop game (Tkinter), run locally with
`python desktop/fire_rescue_gui.py`. `app.py` is the web version that runs on the link above. The
notebook in `desktop/` is the original coursework and is kept in Arabic as it was submitted.

---

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py                # web version (leaderboard needs a GITHUB_TOKEN secret)
python analysis.py                  # recompute the comparison table
python desktop/fire_rescue_gui.py   # desktop version (requires Tkinter)
```

---

## Team

Course project, built by all five of us:

- Sama Dawood
- Rewan Basem
- Sherif Ayman
- Taha Ashraf
- Salma Mohamed
