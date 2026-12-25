"""Fire Rescue Robot - Streamlit web version of the AI course project."""

import json
import pathlib
import time

import streamlit as st

from game import ALGORITHMS, LEVELS, MOVES, FireRescue, RescueAgent, neighbors

st.set_page_config(page_title="Fire Rescue Robot", page_icon="🚒", layout="wide")

RESULTS = pathlib.Path(__file__).with_name('results.json')

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif;
}
[data-testid="stAppViewContainer"], .stApp { background: #0f1424; }
[data-testid="stHeader"] { background: transparent; height: 0; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stDecoration"] { display: none; }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1180px; }

.fr-title { font-size: 2.1rem; font-weight: 800; color: #eef0f6; margin: 0; line-height: 1.25;
            letter-spacing: -.02em; }
.fr-sub { color: #98a2c0; font-size: .95rem; margin: .35rem 0 0 0; }
.fr-team { color: #d4af37; font-size: .85rem; margin: .45rem 0 1.2rem 0; letter-spacing: .2px; }

.fr-card {
    background: #1b2236; border: 1px solid #2a3352; border-radius: 16px;
    padding: 14px 18px; margin-bottom: 14px;
}
.fr-card h4 { margin: 0 0 10px 0; color: #d4af37; font-size: .78rem; font-weight: 700;
              text-transform: uppercase; letter-spacing: .08em; }

.st-key-controls {
    background: #1b2236; border: 1px solid #2a3352 !important;
    border-radius: 16px; padding: 14px 18px 16px; margin-bottom: 14px;
}
.st-key-dpad [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; }
.st-key-dpad [data-testid="stColumn"] { min-width: 0; }

.fr-board {
    display: grid; gap: 3px;
    background: #2a3352; padding: 8px; border-radius: 16px;
    border: 1px solid #d4af37; box-shadow: 0 12px 30px rgba(0,0,0,.45);
}
.fr-cell {
    position: relative; border-radius: 6px; display: flex;
    align-items: center; justify-content: center;
    aspect-ratio: 1 / 1; font-weight: 700; font-size: clamp(.55rem, 1.1vw, .85rem);
    background: #141a2e; color: #eef0f6;
}
.fr-wall { background: #6b7490; border-radius: 3px; }
.fr-fire { background: #e53935; box-shadow: inset 0 0 10px #7f1d1d; }
.fr-person { background: #e6c35c; color: #141a2e; border-radius: 50%; margin: 5px; }
.fr-exit { background: #1f8a63; color: #fff; font-size: clamp(.42rem, .75vw, .6rem); letter-spacing: .5px; }
.fr-robot { background: #2f7df6; color: #fff; box-shadow: 0 0 0 2px #d4af37 inset; }
.fr-path { background: #4b3f72; box-shadow: inset 0 0 0 1px #8b78c9; }
.fr-eta {
    position: absolute; bottom: 0; left: 3px; font-size: .65rem;
    color: #7b86a5; font-weight: 500;
}

.fr-legend { display: flex; flex-wrap: wrap; gap: 16px; margin: 12px 2px 4px;
             color: #98a2c0; font-size: .82rem; }
.fr-legend span { display: inline-flex; align-items: center; gap: 6px; }
.fr-lg { width: 13px; height: 13px; border-radius: 3px; display: inline-block; }
.fr-lg-wall { background: #6b7490; }
.fr-lg-fire { background: #e53935; }
.fr-lg-person { background: #e6c35c; border-radius: 50%; }
.fr-lg-robot { background: #2f7df6; box-shadow: 0 0 0 2px #d4af37 inset; }
.fr-lg-exit { background: #1f8a63; }
.fr-lg-path { background: #4b3f72; }

.fr-stat { display: flex; justify-content: space-between; padding: 5px 0;
           border-bottom: 1px dashed #2a3352; font-size: .9rem; }
.fr-stat:last-child { border-bottom: 0; }
.fr-stat span:first-child { color: #98a2c0; }
.fr-stat span:last-child { color: #eef0f6; font-weight: 700; }
.fr-num { color: #d4af37; }

.fr-banner { border-radius: 12px; padding: 12px 16px; font-weight: 600; margin: 12px 0 0 0; }
.fr-win { background: rgba(31,138,99,.18); border: 1px solid #1f8a63; color: #7fe0b4; }
.fr-lose { background: rgba(229,57,53,.15); border: 1px solid #e53935; color: #ff9b98; }
.fr-over { background: rgba(212,175,55,.12); border: 1px solid #d4af37; color: #e7cf88; }

.fr-prio { font-size: .85rem; color: #c9d1e6; padding: 3px 0; }
.fr-prio b { color: #e6c35c; }

.fr-key { display: inline-block; background: #0f1424; border: 1px solid #2a3352;
          border-radius: 6px; padding: 1px 7px; margin: 0 3px 0 0; font-size: .78rem; color: #d4af37; }

.stButton > button {
    background: #1b2236; color: #eef0f6; border: 1px solid #2a3352;
    border-radius: 10px; font-weight: 600; font-family: 'Inter', sans-serif;
    transition: all .12s ease;
}
.stButton > button:hover { border-color: #d4af37; color: #d4af37; background: #222b45; }
.stButton > button:focus { box-shadow: none !important; }
.stButton > button:disabled { color: #5a6379; border-color: #232a3f; }
div[data-testid="stSelectbox"] label, div[data-testid="stNumberInput"] label {
    color: #98a2c0; font-size: .85rem;
}
[data-testid="stExpander"] { border: 1px solid #2a3352; border-radius: 14px; background: #1b2236; }
[data-testid="stExpander"] summary { color: #d4af37; font-weight: 700; }
[data-testid="stExpander"] p, [data-testid="stExpander"] li { color: #c9d1e6; }
</style>
""", unsafe_allow_html=True)

LEGEND = """
<div class="fr-legend">
  <span><i class="fr-lg fr-lg-wall"></i>Wall</span>
  <span><i class="fr-lg fr-lg-fire"></i>Fire</span>
  <span><i class="fr-lg fr-lg-person"></i>Trapped person</span>
  <span><i class="fr-lg fr-lg-robot"></i>Robot</span>
  <span><i class="fr-lg fr-lg-exit"></i>Exit</span>
  <span><i class="fr-lg fr-lg-path"></i>Suggested path</span>
</div>
"""


# ---------------------------------------------------------------- game state
def new_game():
    st.session_state.game = FireRescue(seed=st.session_state.seed,
                                       **LEVELS[st.session_state.level])
    st.session_state.agent = RescueAgent(st.session_state.algo)
    st.session_state.hint_path = []
    st.session_state.auto_run = False


def next_map():
    st.session_state.seed = (st.session_state.seed * 7919 + 13) % 10000
    new_game()


st.session_state.setdefault('seed', 3)
st.session_state.setdefault('level', 'Medium')
st.session_state.setdefault('algo', 'BFS')
st.session_state.setdefault('mode', 'Manual')
if 'game' not in st.session_state:
    new_game()


def move(key):
    g = st.session_state.game
    if g.over:
        return
    st.session_state.hint_path = []
    st.session_state.agent.path = []
    dr, dc = MOVES[key]
    target = (g.robot[0] + dr, g.robot[1] + dc)
    if target not in g.walls and target in neighbors(g.robot, *g.size):
        g.step(target)


def wait_turn():
    g = st.session_state.game
    if not g.over:
        st.session_state.hint_path = []
        st.session_state.agent.path = []
        g.step(g.robot)


def show_hint():
    g = st.session_state.game
    if not g.over:
        st.session_state.agent.act(g)
        st.session_state.hint_path = list(st.session_state.agent.path)


def toggle_auto():
    st.session_state.auto_run = not st.session_state.auto_run


def agent_step():
    g = st.session_state.game
    if not g.over:
        st.session_state.hint_path = []
        g.step(st.session_state.agent.act(g))


# ---------------------------------------------------------------- header
st.markdown("""
<div>
  <p class="fr-title">Fire Rescue Robot</p>
  <p class="fr-sub">Artificial Intelligence course project — a goal-based agent that plans its way
  through a burning building with BFS, DFS and Greedy Best-First search.</p>
  <p class="fr-team">Sama Dawood · Rewan Basem · Sherif Ayman · Taha Ashraf · Salma Mohamed</p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- settings
c1, c2, c3, c4, c5 = st.columns([1.1, 1, 1.1, 1, 1])

with c1:
    st.selectbox('Level', list(LEVELS), key='level', on_change=new_game)
with c2:
    st.selectbox('Mode', ['Manual', 'Agent'], key='mode')
with c3:
    st.selectbox('Algorithm', list(ALGORITHMS), key='algo', on_change=new_game)
with c4:
    st.number_input('Map seed', min_value=0, max_value=9999, step=1,
                    key='seed', on_change=new_game)
with c5:
    st.write('')
    st.button('New map', on_click=next_map, use_container_width=True)

game = st.session_state.game
agent = st.session_state.agent
agent_mode = st.session_state.mode == 'Agent'

# one automatic step while the agent plays
if st.session_state.auto_run and agent_mode and not game.over:
    game.step(agent.act(game))
    st.session_state.hint_path = []
    if game.over:
        st.session_state.auto_run = False
if st.session_state.auto_run and not agent_mode:
    st.session_state.auto_run = False


# ---------------------------------------------------------------- board
def board_html(g, path):
    times = g.fire_times()
    cells = []
    for r in range(g.rows):
        for c in range(g.cols):
            pos = (r, c)
            cls, inner = 'fr-cell', ''
            if pos in g.walls:
                cls += ' fr-wall'
            elif pos in g.fire:
                cls += ' fr-fire'
            elif pos == g.robot:
                cls += ' fr-robot'
                inner = 'R+P' if g.carrying else 'R'
            elif pos == g.exit:
                cls += ' fr-exit'
                inner = 'EXIT'
            elif pos in g.people:
                cls += ' fr-person'
                inner = f'P{g.ids[pos]}'
            elif pos in path:
                cls += ' fr-path'
            if (pos not in g.walls and pos not in g.fire and pos not in g.people
                    and pos in times and 0 < times[pos] - g.turn <= g.fire_delay * 2):
                inner += f'<span class="fr-eta">{times[pos] - g.turn}</span>'
            cells.append(f'<div class="{cls}">{inner}</div>')
    style = f"grid-template-columns: repeat({g.cols}, 1fr);"
    return f'<div class="fr-board" style="{style}">{"".join(cells)}</div>'


col_board, col_side = st.columns([2.3, 1], gap='large')

with col_board:
    st.markdown(board_html(game, st.session_state.hint_path), unsafe_allow_html=True)
    st.markdown(LEGEND, unsafe_allow_html=True)

    if game.over:
        trapped = game.total - game.saved - game.lost
        extra = f' {trapped} left inside.' if trapped > 0 else ''
        if game.dead:
            st.markdown('<div class="fr-banner fr-lose">The robot burned. Try another map '
                        'or a different algorithm.</div>', unsafe_allow_html=True)
        elif game.saved == game.total:
            st.markdown(f'<div class="fr-banner fr-win">Mission complete — all {game.total} '
                        f'people rescued in {game.turn} turns.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="fr-banner fr-over">Mission over — rescued {game.saved} of '
                        f'{game.total} in {game.turn} turns.{extra}</div>', unsafe_allow_html=True)

with col_side:
    times = game.fire_times()
    left = lambda p: times[p] - game.turn if p in times else None
    order = sorted(game.people, key=lambda p: (times.get(p, 10 ** 9), p))

    stats = [
        ('Turn', f'<span class="fr-num">{game.turn}</span> / 300'),
        ('Rescued', f'{game.saved} of {game.total}'),
        ('Lost', game.lost),
        ('Carrying', 'Yes' if game.carrying else 'No'),
    ]
    if agent_mode:
        stats.append(('Nodes expanded', agent.expanded))
    rows = ''.join(f'<div class="fr-stat"><span>{k}</span><span>{v}</span></div>' for k, v in stats)
    st.markdown(f'<div class="fr-card"><h4>Status</h4>{rows}</div>', unsafe_allow_html=True)

    with st.container(border=True, key='controls'):
        st.markdown('<div style="color:#d4af37;font-weight:700;font-size:.78rem;'
                    'text-transform:uppercase;letter-spacing:.08em;margin:0 0 10px 0">Controls</div>',
                    unsafe_allow_html=True)
        with st.container(key='dpad'):
            pad_l, pad_m, pad_r = st.columns(3)
            with pad_m:
                st.button('▲', key='up', on_click=move, args=('w',), use_container_width=True,
                          disabled=agent_mode or game.over)
            pad_l, pad_m, pad_r = st.columns(3)
            with pad_l:
                st.button('◀', key='left', on_click=move, args=('a',), use_container_width=True,
                          disabled=agent_mode or game.over)
            with pad_m:
                st.button('⏸', key='wait', on_click=wait_turn, use_container_width=True,
                          disabled=agent_mode or game.over)
            with pad_r:
                st.button('▶', key='right', on_click=move, args=('d',), use_container_width=True,
                          disabled=agent_mode or game.over)
            pad_l, pad_m, pad_r = st.columns(3)
            with pad_m:
                st.button('▼', key='down', on_click=move, args=('s',), use_container_width=True,
                          disabled=agent_mode or game.over)

        b1, b2 = st.columns(2)
        with b1:
            st.button('Hint', key='hint_btn', on_click=show_hint, use_container_width=True,
                      disabled=game.over)
        with b2:
            st.button('Restart', key='restart', on_click=new_game, use_container_width=True)

        if agent_mode:
            label = 'Pause' if st.session_state.auto_run else 'Run agent'
            st.button(label, key='auto_btn', on_click=toggle_auto, use_container_width=True,
                      disabled=game.over and not st.session_state.auto_run)
            st.button('Single step', key='step', on_click=agent_step, use_container_width=True,
                      disabled=game.over)

    prio = ''
    for p in order:
        eta = left(p)
        when = 'outside the fire path' if eta is None else f'fire reaches in <b>{eta}</b> turns'
        prio += f'<div class="fr-prio"><b>P{game.ids[p]}</b> — {when}</div>'
    if not prio:
        prio = '<div class="fr-prio">Nobody left inside.</div>'
    st.markdown(f'<div class="fr-card"><h4>Rescue priority</h4>{prio}</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="fr-card"><h4>Keyboard</h4>'
        '<div class="fr-prio"><span class="fr-key">↑</span><span class="fr-key">W</span> up &nbsp;·&nbsp; '
        '<span class="fr-key">↓</span><span class="fr-key">S</span> down</div>'
        '<div class="fr-prio"><span class="fr-key">←</span><span class="fr-key">A</span> left &nbsp;·&nbsp; '
        '<span class="fr-key">→</span><span class="fr-key">D</span> right</div>'
        '<div class="fr-prio"><span class="fr-key">Space</span> wait &nbsp;·&nbsp; '
        '<span class="fr-key">H</span> hint</div></div>',
        unsafe_allow_html=True)

# ---------------------------------------------------------------- keyboard
# Uses e.code (physical key position) so it also works on a non-Latin keyboard layout.
KEY_JS = """
<script>
(function () {
  if (window.__frKeyBound) return;
  window.__frKeyBound = true;
  var map = {ArrowUp: '▲', KeyW: '▲', ArrowDown: '▼', KeyS: '▼', ArrowLeft: '◀', KeyA: '◀',
             ArrowRight: '▶', KeyD: '▶', Space: '⏸', KeyX: '⏸', KeyH: 'Hint'};
  document.addEventListener('keydown', function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
    var t = e.target, tag = (t && t.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select' ||
        (t && t.isContentEditable)) return;
    var label = map[e.code];
    if (!label) return;
    var hit = Array.prototype.slice.call(document.querySelectorAll('button')).filter(function (b) {
      return (b.innerText || '').trim() === label && !b.disabled;
    });
    if (!hit.length) return;
    e.preventDefault(); e.stopPropagation();
    hit[hit.length - 1].click();
  }, true);
})();
</script>
"""
st.html(KEY_JS, unsafe_allow_javascript=True)

# ---------------------------------------------------------------- explainer
with st.expander('How the game works (algorithms and the agent)'):
    st.markdown("""
**The game.** A building on a grid, with one fire that spreads every `fire_delay` turns in the four
directions; walls stop it. The robot starts at the exit door and has to reach each trapped person
and carry them back **one at a time** before the fire reaches them or the robot.

**The agent (PEAS).** Performance: people rescued, robot alive, fewer steps. Environment: a grid with
walls, fire, people and an exit. Actuators: move up / down / left / right, or wait. Sensors: the agent
sees the whole map (fully observable). Type: **goal-based agent** running **Sense → Think → Act**.

**BFS** — FIFO queue, so it guarantees the shortest path. Used twice: the robot's shortest safe route,
and the arrival time of the fire at every cell (multi-source BFS).

**DFS** — LIFO stack, goes deep. Used to confirm that every person is reachable when a map is
generated, and as an option for the robot. This version is depth-improving: it revisits a cell when it
reaches it by a shorter route, because time matters once the fire is spreading.

**Greedy Best-First** — priority queue on the Manhattan heuristic `h(n)` only. It expands far fewer
cells, but it does not guarantee the shortest path, and it can miss a safe route that BFS would find,
because it closes a cell the first time it sees it. That trade-off is the point of the comparison.

**The agent's decision each turn.** Carrying someone: the goal is the exit. Not carrying: for every
person it computes an outbound and a return route that are both safe from the fire, then goes for the
one the fire reaches first (shortest trip breaks ties). With no safe target it retreats towards the
exit or away from the fire.
""")

if RESULTS.exists():
    with st.expander('Algorithm comparison (100 maps, Medium level)'):
        data = json.loads(RESULTS.read_text(encoding='utf-8'))
        st.table({name: {'Saved %': f"{v['saved_pct']:.1f}",
                         'Avg turns': f"{v['avg_turns']:.1f}",
                         'Avg nodes expanded': f"{v['avg_expanded']:.0f}",
                         'Robot deaths': str(v['deaths'])}
                  for name, v in data.items()})

# ---------------------------------------------------------------- auto play
if st.session_state.auto_run and agent_mode and not game.over:
    time.sleep(0.35)
    st.rerun()
