"""Fire Rescue Robot - Streamlit web version of the AI course project."""

import json
import os
import pathlib
import time

import streamlit as st

import leaderboard as lb
from game import ALGORITHMS, LEVELS, MOVES, FireRescue, RescueAgent, neighbors

from html import escape as html_escape

st.set_page_config(page_title="Fire Rescue Robot", page_icon="🚒", layout="wide")

RESULTS = pathlib.Path(__file__).with_name('results.json')

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif;
    -webkit-tap-highlight-color: transparent;
    -webkit-text-size-adjust: 100%;
    text-size-adjust: 100%;
}
[data-testid="stAppViewContainer"], .stApp { background: #0d1220; }
[data-testid="stHeader"] { background: transparent; height: 0; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stDecoration"] { display: none; }
.block-container { padding: 1.4rem 1.4rem 3rem; max-width: 1200px; }

/* ---------------------------------------------------------------- header */
.fr-head { display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap; margin-bottom: 2px; }
.fr-title { font-size: 1.85rem; font-weight: 800; color: #f2f4fa; margin: 0;
            letter-spacing: -.03em; line-height: 1.15; }
.fr-tag { font-size: .7rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;
          color: #d4af37; border: 1px solid #3a3320; background: #1d1a10;
          border-radius: 999px; padding: 3px 10px; }
.fr-sub { color: #8b95b3; font-size: .9rem; margin: .3rem 0 0 0; max-width: 62ch; }
.fr-team { color: #6f7a99; font-size: .8rem; margin: .35rem 0 1.1rem 0; letter-spacing: .02em; }

/* ---------------------------------------------------------------- hud */
.hud { display: flex; gap: 8px; flex-wrap: wrap; margin: 0 0 10px 0; }
.hud-item { flex: 1 1 0; min-width: 82px; background: #151c2e; border: 1px solid #232c44;
            border-radius: 12px; padding: 8px 12px; }
.hud-k { display: block; font-size: .62rem; letter-spacing: .1em; text-transform: uppercase;
         color: #6f7a99; font-weight: 600; }
.hud-v { display: block; font-size: 1.02rem; font-weight: 700; color: #eef1f8;
         font-variant-numeric: tabular-nums; }
.hud-v em { font-style: normal; color: #5c6683; font-weight: 500; font-size: .8rem; }
.hud-v.hot { color: #ffb35c; }
.hud-bar { height: 4px; border-radius: 99px; background: #1c2437; overflow: hidden; margin: 0 0 14px 0; }
.hud-bar i { display: block; height: 100%; border-radius: 99px;
             background: linear-gradient(90deg, #d4af37, #f0d27a); transition: width .3s ease; }

/* ---------------------------------------------------------------- board */
.fr-board {
    display: grid; gap: 3px; width: 100%; max-width: 780px; margin: 0 auto;
    background: #1b2336; padding: 7px; border-radius: 18px;
    border: 1px solid #2d3a57; box-shadow: 0 18px 40px rgba(0,0,0,.45);
}
.fr-cell {
    position: relative; border-radius: 5px; display: flex;
    align-items: center; justify-content: center;
    aspect-ratio: 1 / 1; font-weight: 700;
    font-size: clamp(7px, 1.15vw, 13px);
    background: #111a2c; color: #eef1f8;
    transition: background-color .18s ease, box-shadow .18s ease;
}
.fr-wall { background: #4a5470; border-radius: 3px; box-shadow: inset 0 -2px 0 rgba(0,0,0,.25); }
.fr-fire { background: radial-gradient(circle at 50% 55%, #ff6a52 0%, #e53935 55%, #a81f1f 100%);
           box-shadow: 0 0 10px rgba(229,57,53,.45); }
.fr-person { background: radial-gradient(circle at 50% 35%, #f6d97a, #e6c35c 70%);
             color: #3a2f0a; border-radius: 50%; margin: 8%; box-shadow: 0 2px 6px rgba(0,0,0,.3); }
.fr-exit { background: linear-gradient(180deg, #27a377, #177a56); color: #eafff7;
           font-size: clamp(5px, .72vw, 9px); letter-spacing: .06em; }
.fr-robot { background: radial-gradient(circle at 50% 30%, #63a1ff, #2f7df6 60%, #1b56bd 100%);
            color: #fff; box-shadow: 0 0 0 2px #d4af37, 0 0 14px rgba(47,125,246,.5);
            animation: fr-pulse 1.8s ease-in-out infinite; }
.fr-path { background: #3b3263; box-shadow: inset 0 0 0 1px #6f5fae; }
.fr-eta { position: absolute; bottom: 1px; left: 3px; font-size: .58rem; color: #6c7699;
          font-weight: 500; font-variant-numeric: tabular-nums; }
@keyframes fr-pulse { 0%, 100% { box-shadow: 0 0 0 2px #d4af37, 0 0 10px rgba(47,125,246,.35); }
                      50% { box-shadow: 0 0 0 2px #f0d27a, 0 0 20px rgba(47,125,246,.7); } }

.fr-carry::before { content: ''; position: absolute; top: -1px; right: -1px; width: 7px; height: 7px;
                    border-radius: 50%; background: #f0d27a; box-shadow: 0 0 6px rgba(240,210,122,.9); }
.fr-legend { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px 16px;
             margin: 12px auto 0; max-width: 780px; color: #8b95b3; font-size: .76rem; }
.fr-legend span { display: inline-flex; align-items: center; gap: 6px; }
.fr-lg { width: 11px; height: 11px; border-radius: 3px; display: inline-block; }
.fr-lg-wall { background: #4a5470; }
.fr-lg-fire { background: #e53935; }
.fr-lg-person { background: #e6c35c; border-radius: 50%; }
.fr-lg-robot { background: #2f7df6; box-shadow: 0 0 0 2px #d4af37 inset; }
.fr-lg-exit { background: #1f8a63; }
.fr-lg-path { background: #3b3263; }

/* ---------------------------------------------------------------- cards */
.fr-card { background: #151c2e; border: 1px solid #232c44; border-radius: 14px;
           padding: 12px 14px; margin-bottom: 12px; }
.fr-card h4 { margin: 0 0 8px 0; color: #8b95b3; font-size: .66rem; font-weight: 700;
              text-transform: uppercase; letter-spacing: .1em; }

.st-key-controls { background: #151c2e; border: 1px solid #232c44 !important;
                   border-radius: 14px; padding: 12px 14px 14px; margin-bottom: 12px; }
.st-key-dpad [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; gap: .4rem; }
.st-key-dpad [data-testid="stColumn"] { min-width: 0; }

.fr-banner { border-radius: 12px; padding: 11px 14px; font-weight: 600; font-size: .9rem;
             margin: 12px 0 0 0; text-align: center; }
.fr-win { background: rgba(31,138,99,.16); border: 1px solid #1f8a63; color: #86e6bb; }
.fr-lose { background: rgba(229,57,53,.14); border: 1px solid #b5352f; color: #ff9f9c; }
.fr-over { background: rgba(212,175,55,.1); border: 1px solid #4a3f1d; color: #e7cf88; }

.fr-prio { display: flex; justify-content: space-between; gap: 10px; font-size: .82rem;
           color: #b9c2da; padding: 4px 0; border-bottom: 1px dashed #232c44; }
.fr-prio:last-child { border-bottom: 0; }
.fr-prio b { color: #e6c35c; font-weight: 700; }
.fr-prio span:last-child { color: #8b95b3; font-variant-numeric: tabular-nums; }
.fr-prio span.hot { color: #ffb35c; }

.fr-kbd { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: .74rem; color: #8b95b3; }
.fr-kbd span { display: inline-flex; align-items: center; gap: 3px; white-space: nowrap; }
.fr-kbd i { font-style: normal; background: #0d1220; border: 1px solid #232c44; border-radius: 5px;
           padding: 0 6px; color: #b9c2da; font-weight: 600; }
.fr-key { display: inline-block; background: #0d1220; border: 1px solid #232c44;
          border-radius: 6px; padding: 1px 7px; font-size: .74rem; color: #b9c2da; }

/* ---------------------------------------------------------------- motion */
@keyframes fr-flicker {
    0%, 100% { box-shadow: 0 0 8px rgba(229,57,53,.45); filter: brightness(1); }
    50%      { box-shadow: 0 0 20px rgba(255,120,70,.8); filter: brightness(1.22); }
}
.fr-fire { animation: fr-flicker 1.5s ease-in-out infinite; }

@keyframes fr-beacon { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.07); } }
.fr-person { animation: fr-beacon 2.6s ease-in-out infinite; }
.fr-person.fr-danger { background: radial-gradient(circle at 50% 35%, #ffd9a0, #ff9a4d 70%);
                       box-shadow: 0 0 0 2px #ff6a52, 0 0 14px rgba(255,106,82,.65);
                       animation: fr-beacon .9s ease-in-out infinite; }

@keyframes fr-ring {
    0%   { box-shadow: 0 0 0 2px #d4af37, 0 0 0 0 rgba(47,125,246,.55); }
    100% { box-shadow: 0 0 0 2px #d4af37, 0 0 0 13px rgba(47,125,246,0); }
}
.fr-robot { animation: fr-ring 1.7s ease-out infinite; }

@keyframes fr-trail { from { background-position: 0 0; } to { background-position: 12px 0; } }
.fr-path { background-image: repeating-linear-gradient(90deg, #7b68c4 0 4px, #3b3263 4px 8px);
           background-size: 12px 100%; animation: fr-trail 1.1s linear infinite; }

.fr-board { position: relative; }
.fr-board::after { content: ''; position: absolute; inset: 0; border-radius: inherit;
                   pointer-events: none;
                   box-shadow: inset 0 0 70px rgba(229,57,53,.10), inset 0 0 14px rgba(0,0,0,.55); }

@keyframes fr-pop { from { opacity: 0; transform: translateY(6px) scale(.97); }
                    to   { opacity: 1; transform: none; } }
.fr-banner { animation: fr-pop .35s ease-out; }

/* ---------------------------------------------------------------- leaderboard */
.lb-row { display: grid; grid-template-columns: 22px 1fr auto; gap: 8px; align-items: center;
          padding: 5px 6px; border-radius: 8px; font-size: .82rem; color: #b9c2da;
          border-bottom: 1px dashed #232c44; }
.lb-row:last-child { border-bottom: 0; }
.lb-rank { color: #6f7a99; font-weight: 700; font-variant-numeric: tabular-nums; }
.lb-name { color: #eef1f8; font-weight: 600; }
.lb-sub { color: #6f7a99; font-size: .7rem; }
.lb-pts { color: #f0d27a; font-weight: 700; font-variant-numeric: tabular-nums; }
.lb-me { background: rgba(212,175,55,.10); border-bottom-color: transparent; }
.lb-note { color: #5c6683; font-size: .68rem; margin-top: 8px; line-height: 1.35; }

/* ---------------------------------------------------------------- widgets */
.stButton > button {
    background: #1a2338; color: #eef1f8; border: 1px solid #2a3552;
    touch-action: manipulation;
    border-radius: 12px; font-weight: 600; font-family: 'Inter', sans-serif;
    transition: transform .08s ease, border-color .12s ease, background .12s ease;
    min-height: 44px;
}
.stButton > button:hover { border-color: #d4af37; color: #f0d27a; background: #202b45; }
.stButton > button:active { transform: scale(.97); }
.stButton > button:focus { box-shadow: none !important; }
.stButton > button:disabled { color: #4d566f; border-color: #1d2537; background: #141b2b; }
div[data-testid="stSelectbox"] label, div[data-testid="stNumberInput"] label {
    color: #6f7a99; font-size: .76rem; font-weight: 600;
    letter-spacing: .06em; text-transform: uppercase;
}
/* keep the board at full opacity while a fragment reruns - stops the flicker */
[data-stale="true"], [data-testid="stVerticalBlock"] [style*="opacity: 0.33"] {
    opacity: 1 !important; transition: none !important;
}
[data-testid="stExpander"] { border: 1px solid #232c44; border-radius: 14px; background: #151c2e; }
[data-testid="stExpander"] summary { color: #b9c2da; font-weight: 600; font-size: .88rem; }
[data-testid="stExpander"] p, [data-testid="stExpander"] li { color: #a8b1c9; font-size: .88rem; }

/* ---------------------------------------------------------------- mobile (iPhone 13 = 390x844) */
@media (max-width: 820px) {
    .block-container { padding: .7rem .75rem 1.6rem; }
    .fr-title { font-size: 1.28rem; }
    .fr-sub { display: none; }
    .fr-team { font-size: .62rem; margin: .1rem 0 .45rem 0; line-height: 1.35; }
    .fr-tag { font-size: .6rem; padding: 2px 8px; }
    [data-testid="stVerticalBlock"] { gap: .5rem; }
    .hud { gap: 5px; margin-bottom: 8px; }
    .hud-item { min-width: 0; flex: 1 1 0; padding: 4px 7px; border-radius: 10px; }
    .hud-k { font-size: .52rem; letter-spacing: .05em; }
    .hud-v { font-size: .86rem; }
    .hud-bar { margin-bottom: 8px; }
    .fr-card { margin-bottom: 8px; padding: 10px 12px; }
    .st-key-controls { margin-bottom: 6px; padding: 6px 9px 8px; }
    .st-key-dpad [data-testid="stVerticalBlock"] { gap: .22rem; }
    .st-key-dpad [data-testid="stHorizontalBlock"] { gap: .35rem; }
    .st-key-maincols [data-testid="stHorizontalBlock"] { gap: .15rem; }
    .fr-legend { margin-top: 4px; gap: 2px 9px; font-size: .64rem; }
    div[data-testid="stSelectbox"] label, div[data-testid="stNumberInput"] label {
        font-size: .6rem; margin-bottom: -6px;
    }
    div[data-testid="stSelectbox"] input, div[data-testid="stNumberInput"] input {
        font-size: 16px !important;
    }
    .fr-board { gap: 2px; padding: 4px; border-radius: 14px; }
    .fr-cell { border-radius: 3px; font-size: clamp(7px, 2.35vw, 11px); }
    .fr-eta { display: none; }
    .fr-exit { font-size: 5px; }
    .fr-legend { gap: 4px 10px; font-size: .68rem; }
    .fr-desktop-only { display: none !important; }

    /* settings and main layout stack to one column on a phone */
    .st-key-settings [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: .5rem; }
    .st-key-settings [data-testid="stColumn"] { flex: 1 1 45% !important; min-width: 45% !important; }
    .st-key-maincols [data-testid="stHorizontalBlock"] { flex-direction: column; gap: .6rem; }
    .st-key-maincols [data-testid="stColumn"] { width: 100% !important; flex: 1 1 auto !important;
                                                min-width: 100% !important; }

    /* thumb-sized controls */
    .stButton > button { min-height: 54px; font-size: 1.05rem; border-radius: 14px; }
    .st-key-dpad .stButton > button { min-height: 46px; font-size: 1.15rem; }
    .st-key-dpad [data-testid="stColumn"],
    .st-key-actions [data-testid="stColumn"] { width: auto !important; min-width: 0 !important;
                                               flex: 1 1 0 !important; }
    .st-key-dpad [data-testid="stHorizontalBlock"],
    .st-key-actions [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; gap: .35rem; }
    .st-key-actions .stButton > button { min-height: 50px; font-size: .92rem; padding: 0 4px; }
    .fr-card, .st-key-controls { border-radius: 16px; }
}
</style>
""", unsafe_allow_html=True)

LEGEND = """
<div class="fr-legend">
  <span><i class="fr-lg fr-lg-wall"></i>Wall</span>
  <span><i class="fr-lg fr-lg-fire"></i>Fire</span>
  <span><i class="fr-lg fr-lg-person"></i>Person</span>
  <span><i class="fr-lg fr-lg-robot"></i>Robot</span>
  <span><i class="fr-lg fr-lg-exit"></i>Exit</span>
  <span><i class="fr-lg fr-lg-path"></i>Path</span>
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

st.session_state.setdefault('muted', False)
st.session_state.setdefault('player_name', '')


def toggle_mute():
    st.session_state.muted = not st.session_state.muted


def points(saved, turns, dead):
    """Score for one finished game."""
    return saved * 1000 + max(0, 300 - turns) * 5 + (0 if dead else 250)


def github_token():
    try:
        tok = st.secrets.get('GITHUB_TOKEN', '')
    except Exception:
        tok = ''
    return tok or os.environ.get('GITHUB_TOKEN', '')


def leaderboard_rows(force=False):
    if force or 'lb_rows' not in st.session_state:
        rows, _sha, err = lb.load(github_token())
        st.session_state.lb_rows = rows
        st.session_state.lb_err = err
    return st.session_state.lb_rows, st.session_state.lb_err


def submit_score(name, game, key):
    name = ' '.join((name or '').split())[:16]
    if not name:
        st.warning('Type a name first.')
        return
    row = {'name': name, 'points': points(game.saved, game.turn, game.dead),
           'saved': game.saved, 'total': game.total, 'turns': game.turn,
           'level': st.session_state.level, 'mode': st.session_state.mode,
           'algo': st.session_state.algo, 'ts': int(time.time())}
    rows, err = lb.add(row, github_token())
    if err:
        st.error('Could not save the score (' + err + '). Try again in a moment.')
        return
    st.session_state.lb_rows = rows
    st.session_state.lb_err = None
    st.session_state.saved_for = key
    st.session_state.last_saved = row['ts']
    st.rerun(scope='fragment')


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
  <div class="fr-head">
    <p class="fr-title">Fire Rescue Robot</p>
    <span class="fr-tag">AI course project</span>
  </div>
  <p class="fr-sub">A goal-based agent that plans its way through a burning building with BFS, DFS
  and Greedy Best-First search.</p>
  <p class="fr-team">Sama Dawood · Rewan Basem · Sherif Ayman · Taha Ashraf · Salma Mohamed</p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- settings
with st.container(key='settings'):
    c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
    with c1:
        st.selectbox('Level', list(LEVELS), key='level', on_change=new_game)
    with c2:
        st.selectbox('Mode', ['Manual', 'Agent'], key='mode')
    with c3:
        st.selectbox('Algorithm', list(ALGORITHMS), key='algo', on_change=new_game)
    with c4:
        st.number_input('Map seed', min_value=0, max_value=9999, step=1,
                        key='seed', on_change=new_game)


# ---------------------------------------------------------------- board + controls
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
                if g.carrying:
                    cls += ' fr-carry'
                inner = 'R+P' if g.carrying else 'R'
            elif pos == g.exit:
                cls += ' fr-exit'
                inner = 'EXIT'
            elif pos in g.people:
                cls += ' fr-person'
                eta = times.get(pos)
                if eta is not None and eta - g.turn <= g.fire_delay * 2:
                    cls += ' fr-danger'
                inner = f'P{g.ids[pos]}'
            elif pos in path:
                cls += ' fr-path'
            if (pos not in g.walls and pos not in g.fire and pos not in g.people
                    and pos in times and 0 < times[pos] - g.turn <= g.fire_delay * 2):
                inner += f'<span class="fr-eta">{times[pos] - g.turn}</span>'
            style_attr = ''
            if 'fr-fire' in cls:
                style_attr = f' style="animation-delay:-{((r * 7 + c * 3) % 15) / 10:.1f}s"'
            cells.append(f'<div class="{cls}"{style_attr}>{inner}</div>')
    style = f"grid-template-columns: repeat({g.cols}, 1fr);"
    return f'<div class="fr-board" style="{style}">{"".join(cells)}</div>'


def hud_html(g, agent_mode, agent, muted, hint_len):
    pct = min(100, round(g.turn / 300 * 100, 1))
    items = [('Turn', f'{g.turn}<em> / 300</em>'),
             ('Rescued', f'{g.saved}<em> of {g.total}</em>'),
             ('Lost', str(g.lost)),
             ('Carrying', 'Yes' if g.carrying else 'No')]
    if agent_mode:
        items.append(('Expanded', str(agent.expanded)))
    chips = ''.join(f'<div class="hud-item"><span class="hud-k">{k}</span>'
                    f'<span class="hud-v{" hot" if k == "Lost" and g.lost else ""}">{v}</span></div>'
                    for k, v in items)
    state = (f'<div data-fr-state data-turn="{g.turn}" data-saved="{g.saved}" data-lost="{g.lost}"'
             f' data-over="{1 if g.over else 0}" data-dead="{1 if g.dead else 0}"'
             f' data-total="{g.total}" data-carry="{1 if g.carrying else 0}"'
             f' data-hint="{hint_len}" data-muted="{1 if muted else 0}" hidden></div>')
    return (f'<div class="hud">{chips}</div><div class="hud-bar"><i style="width:{pct}%"></i></div>'
            f'{state}')


@st.fragment
def game_panel():
    game = st.session_state.game
    agent = st.session_state.agent
    agent_mode = st.session_state.mode == 'Agent'

    if st.session_state.auto_run and agent_mode and not game.over:
        game.step(agent.act(game))
        st.session_state.hint_path = []
        if game.over:
            st.session_state.auto_run = False
    if st.session_state.auto_run and not agent_mode:
        st.session_state.auto_run = False

    st.markdown(hud_html(game, agent_mode, agent, st.session_state.muted,
                         len(st.session_state.hint_path)), unsafe_allow_html=True)

    col_board, col_side = st.columns([2.35, 1], gap='large')

    with col_board:
        st.markdown(board_html(game, st.session_state.hint_path), unsafe_allow_html=True)
        st.markdown(LEGEND, unsafe_allow_html=True)

        if game.over:
            pts = points(game.saved, game.turn, game.dead)
            trapped = game.total - game.saved - game.lost
            extra = f' {trapped} left inside.' if trapped > 0 else ''
            if game.dead:
                st.markdown(f'<div class="fr-banner fr-lose">The robot burned. Score {pts}. '
                            'Try another map or a different algorithm.</div>',
                            unsafe_allow_html=True)
            elif game.saved == game.total:
                st.markdown(f'<div class="fr-banner fr-win">Mission complete — all {game.total} '
                            f'people rescued in {game.turn} turns. Score {pts}.</div>',
                            unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="fr-banner fr-over">Mission over — rescued {game.saved} '
                            f'of {game.total} in {game.turn} turns. Score {pts}.{extra}</div>',
                            unsafe_allow_html=True)

    with col_side:
        with st.container(border=True, key='controls'):
            st.markdown('<div style="color:#8b95b3;font-size:.66rem;font-weight:700;'
                        'text-transform:uppercase;letter-spacing:.1em;margin:0 0 5px 0">Controls</div>',
                        unsafe_allow_html=True)
            with st.container(key='dpad'):
                _, pad_m, _ = st.columns(3)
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
                _, pad_m, _ = st.columns(3)
                with pad_m:
                    st.button('▼', key='down', on_click=move, args=('s',), use_container_width=True,
                              disabled=agent_mode or game.over)

            with st.container(key='actions'):
                b1, b2, b3, b4 = st.columns([1, 1, 1, .52])
                with b1:
                    st.button('Hint', key='hint_btn', on_click=show_hint,
                              use_container_width=True,
                              disabled=game.over or st.session_state.auto_run)
                with b2:
                    st.button('Restart', key='restart', on_click=new_game,
                              use_container_width=True)
                with b3:
                    st.button('New map', key='new_map', on_click=next_map,
                              use_container_width=True, disabled=st.session_state.auto_run)
                with b4:
                    st.button('🔇' if st.session_state.muted else '🔊', key='mute',
                              on_click=toggle_mute, use_container_width=True,
                              help='Sound on or off (M)')

            if agent_mode:
                label = 'Pause' if st.session_state.auto_run else 'Run agent'
                st.button(label, key='auto_btn', on_click=toggle_auto, use_container_width=True,
                          disabled=game.over and not st.session_state.auto_run)
                st.button('Single step', key='step', on_click=agent_step, use_container_width=True,
                          disabled=game.over)

        times = game.fire_times()
        order = sorted(game.people, key=lambda p: (times.get(p, 10 ** 9), p))
        prio = ''
        for p in order:
            eta = times[p] - game.turn if p in times else None
            when = 'outside the fire path' if eta is None else f'fire in {eta} turns'
            cls = ' class="hot"' if eta is not None and eta <= game.fire_delay * 2 else ''
            prio += (f'<div class="fr-prio"><b>P{game.ids[p]}</b>'
                     f'<span{cls}>{when}</span></div>')
        if not prio:
            prio = '<div class="fr-prio"><span>Nobody left inside.</span></div>'
        st.markdown(f'<div class="fr-card"><h4>Rescue priority</h4>{prio}</div>',
                    unsafe_allow_html=True)

        rows, lb_err = leaderboard_rows()
        ranked = sorted(rows, key=lambda r: (-int(r.get('points', 0) or 0),
                                             int(r.get('turns', 999) or 999)))
        last = st.session_state.get('last_saved')
        body = ''
        for i, r in enumerate(ranked[:6], 1):
            mine = ' lb-me' if last and r.get('ts') == last else ''
            body += (f'<div class="lb-row{mine}"><span class="lb-rank">{i}</span>'
                     f'<span><span class="lb-name">{html_escape(str(r.get("name", ""))[:16])}</span>'
                     f'<br><span class="lb-sub">{r.get("saved", 0)}/{r.get("total", 0)} rescued · '
                     f'{r.get("turns", 0)} turns · '
                     f'{html_escape(str(r.get("level", "")))}</span></span>'
                     f'<span class="lb-pts">{int(r.get("points", 0) or 0)}</span></div>')
        if not body:
            body = ('<div class="lb-row"><span class="lb-rank">–</span>'
                    '<span class="lb-sub">No scores yet. Finish a game and be the first.</span>'
                    '<span></span></div>')
        st.markdown('<div class="fr-card"><h4>Leaderboard</h4>' + body +
                    '<div class="lb-note">Scores are saved to a public GitHub file, so they '
                    'stay after the app restarts.</div></div>', unsafe_allow_html=True)
        if lb_err:
            st.caption('Leaderboard is offline right now — your result stays on this screen.')

        if game.over:
            game_key = (st.session_state.seed, st.session_state.level, st.session_state.algo,
                        st.session_state.mode, game.turn, game.saved, game.lost)
            if st.session_state.get('saved_for') == game_key:
                st.caption('Your score is on the board.')
            else:
                with st.form('save_score'):
                    name = st.text_input('Your name', max_chars=16, key='player_name',
                                         placeholder='Type your name')
                    if st.form_submit_button('Save score', use_container_width=True):
                        submit_score(name, game, game_key)

        st.markdown(
            '<div class="fr-card fr-desktop-only"><h4>Keyboard</h4>'
            '<div class="fr-kbd">'
            '<span><i>↑</i><i>W</i>up</span><span><i>↓</i><i>S</i>down</span>'
            '<span><i>←</i><i>A</i>left</span><span><i>→</i><i>D</i>right</span>'
            '<span><i>Space</i>wait</span><span><i>H</i>hint</span><span><i>M</i>sound</span>'
            '</div></div>',
            unsafe_allow_html=True)

    if st.session_state.auto_run and agent_mode and not game.over:
        time.sleep(0.25)
        st.rerun(scope='fragment')


game_panel()

# ---------------------------------------------------------------- keyboard
# Uses e.code (physical key position) so it also works on a non-Latin keyboard layout.
LIVE_JS = r"""
<script>
(function () {
  var p = window.parent;
  if (!p || !p.document || p.__frLiveInjected) return;
  p.__frLiveInjected = true;
  var code = `
(function () {
  if (window.__frLive) return;
  var S = window.__frLive = { ctx: null, muted: false, last: null };

  function unlock() {
    try {
      if (!S.ctx) {
        var AC = window.AudioContext || window.webkitAudioContext;
        if (AC) S.ctx = new AC();
      }
      if (S.ctx && S.ctx.state === 'suspended') { S.ctx.resume(); }
    } catch (e) {}
  }
  ['pointerdown', 'touchstart', 'keydown'].forEach(function (ev) {
    document.addEventListener(ev, unlock, true);
  });

  function tone(freq, at, dur, type, gain, sweep) {
    if (!S.ctx) return;
    var t0 = S.ctx.currentTime + at;
    var o = S.ctx.createOscillator();
    var g = S.ctx.createGain();
    o.type = type || 'sine';
    o.frequency.setValueAtTime(freq, t0);
    if (sweep) { o.frequency.exponentialRampToValueAtTime(sweep, t0 + dur); }
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(gain, t0 + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g);
    g.connect(S.ctx.destination);
    o.start(t0);
    o.stop(t0 + dur + 0.03);
  }

  var SOUNDS = {
    move: function () { tone(392, 0, 0.09, 'triangle', 0.05, 300); },
    pickup: function () { tone(523, 0, 0.08, 'sine', 0.05); tone(700, 0.07, 0.1, 'sine', 0.05); },
    rescue: function () { tone(659, 0, 0.1, 'sine', 0.06); tone(880, 0.09, 0.1, 'sine', 0.06);
                          tone(1175, 0.18, 0.18, 'sine', 0.06); },
    lost: function () { tone(300, 0, 0.35, 'sawtooth', 0.05, 90); },
    hint: function () { tone(988, 0, 0.06, 'sine', 0.035); },
    win: function () { tone(523, 0, 0.12, 'triangle', 0.06); tone(659, 0.12, 0.12, 'triangle', 0.06);
                       tone(784, 0.24, 0.12, 'triangle', 0.06); tone(1047, 0.36, 0.26, 'triangle', 0.06); },
    lose: function () { tone(392, 0, 0.2, 'triangle', 0.06, 300); tone(196, 0.18, 0.45, 'triangle', 0.06, 110); }
  };

  function play(name) {
    if (S.muted || !S.ctx) return;
    var fn = SOUNDS[name];
    if (fn) { try { fn(); } catch (e) {} }
  }

  function readState() {
    var el = document.querySelector('[data-fr-state]');
    if (!el) return null;
    var d = el.dataset;
    return {
      turn: parseInt(d.turn, 10) || 0,
      saved: parseInt(d.saved, 10) || 0,
      lost: parseInt(d.lost, 10) || 0,
      total: parseInt(d.total, 10) || 0,
      hint: parseInt(d.hint, 10) || 0,
      over: d.over === '1',
      dead: d.dead === '1',
      carry: d.carry === '1',
      muted: d.muted === '1'
    };
  }

  function check() {
    var cur = readState();
    if (!cur) return;
    S.muted = cur.muted;
    var prev = S.last;
    S.last = cur;
    if (!prev) return;
    if (cur.over && !prev.over) { play(cur.saved >= cur.total ? 'win' : 'lose'); return; }
    if (cur.saved > prev.saved) { play('rescue'); return; }
    if (cur.lost > prev.lost) { play('lost'); return; }
    if (cur.hint > prev.hint) { play('hint'); return; }
    if (cur.turn > prev.turn) { play(cur.carry !== prev.carry ? 'pickup' : 'move'); }
  }

  var timer = null;
  var obs = new MutationObserver(function () {
    clearTimeout(timer);
    timer = setTimeout(check, 40);
  });
  obs.observe(document.body, {
    childList: true, subtree: true, attributes: true,
    attributeFilter: ['data-turn', 'data-saved', 'data-lost', 'data-over', 'data-hint',
                      'data-muted', 'data-carry']
  });
  setTimeout(check, 400);

  var keys = { ArrowUp: '▲', KeyW: '▲', ArrowDown: '▼', KeyS: '▼', ArrowLeft: '◀', KeyA: '◀',
               ArrowRight: '▶', KeyD: '▶', Space: '⏸', KeyX: '⏸', KeyH: 'Hint', KeyM: 'mute' };
  document.addEventListener('keydown', function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
    var t = e.target, tag = ((t && t.tagName) || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select' || (t && t.isContentEditable)) return;
    var label = keys[e.code];
    if (!label) return;
    var hit = Array.prototype.slice.call(document.querySelectorAll('button')).filter(function (b) {
      var txt = (b.innerText || '').trim();
      if (label === 'mute') return txt === '🔊' || txt === '🔇';
      return txt === label && !b.disabled;
    });
    if (!hit.length) return;
    e.preventDefault();
    e.stopPropagation();
    hit[hit.length - 1].click();
  }, true);
})();
`;
  var el = p.document.createElement('script');
  el.textContent = code;
  (p.document.body || p.document.documentElement).appendChild(el);
})();
</script>
"""

st.iframe(LIVE_JS, height=1)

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
