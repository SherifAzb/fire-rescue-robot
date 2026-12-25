"""نسخة الويب من لعبة روبوت الإنقاذ من الحريق - واجهة Streamlit عربية."""

import json
import os
import time

import streamlit as st
import streamlit.components.v1 as components

from game import ALGORITHMS, LEVELS, MOVES, FireRescue, RescueAgent, neighbors

LEVEL_AR = {'Easy': 'سهل', 'Medium': 'متوسط', 'Hard': 'صعب'}

st.set_page_config(page_title="روبوت الإنقاذ من الحريق", page_icon="🚒", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Tajawal', 'Segoe UI', sans-serif;
}
[data-testid="stAppViewContainer"], .stApp { direction: rtl; background: #0f1424; }
[data-testid="stHeader"] { background: transparent; height: 0; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stDecoration"] { display: none; }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1180px; }

h1, h2, h3, h4, p, span, label, div { text-align: right; }

.fr-title { font-size: 2.1rem; font-weight: 800; color: #eef0f6; margin: 0; line-height: 1.3; }
.fr-sub { color: #98a2c0; font-size: .95rem; margin: .35rem 0 0 0; }
.fr-team { color: #d4af37; font-size: .85rem; margin: .4rem 0 1.2rem 0; }

.fr-card {
    background: #1b2236; border: 1px solid #2a3352; border-radius: 16px;
    padding: 14px 18px; margin-bottom: 14px;
}
.fr-card h4, div[data-testid="stVerticalBlockBorderWrapper"] h4 {
    margin: 0 0 10px 0; color: #d4af37 !important; font-size: .95rem;
    font-weight: 700; padding: 0;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #1b2236; border: 1px solid #2a3352 !important;
    border-radius: 16px; padding: 14px 18px 16px; margin-bottom: 14px;
}

.fr-board {
    display: grid; gap: 3px; direction: ltr;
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
    position: absolute; bottom: 0; left: 3px; font-size: .55rem;
    color: #58627d; font-weight: 500; direction: ltr;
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
           border-bottom: 1px dashed #2a3352; font-size: .92rem; }
.fr-stat:last-child { border-bottom: 0; }
.fr-stat span:first-child { color: #98a2c0; }
.fr-stat span:last-child { color: #eef0f6; font-weight: 700; }
.fr-num { color: #d4af37; }

.fr-banner { border-radius: 12px; padding: 12px 16px; font-weight: 700; margin: 12px 0 0 0; }
.fr-win { background: rgba(31,138,99,.18); border: 1px solid #1f8a63; color: #7fe0b4; }
.fr-lose { background: rgba(229,57,53,.15); border: 1px solid #e53935; color: #ff9b98; }
.fr-over { background: rgba(212,175,55,.12); border: 1px solid #d4af37; color: #e7cf88; }

.fr-prio { font-size: .85rem; color: #c9d1e6; padding: 3px 0; }
.fr-prio b { color: #e6c35c; }

.fr-key { display: inline-block; background: #0f1424; border: 1px solid #2a3352;
          border-radius: 6px; padding: 1px 7px; margin: 0 3px; font-size: .8rem; color: #d4af37; }

.stButton > button {
    background: #1b2236; color: #eef0f6; border: 1px solid #2a3352;
    border-radius: 10px; font-weight: 700; font-family: 'Tajawal', sans-serif;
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
  <span><i class="fr-lg fr-lg-wall"></i>حيطة</span>
  <span><i class="fr-lg fr-lg-fire"></i>نار</span>
  <span><i class="fr-lg fr-lg-person"></i>شخص محبوس</span>
  <span><i class="fr-lg fr-lg-robot"></i>الروبوت</span>
  <span><i class="fr-lg fr-lg-exit"></i>باب الخروج</span>
  <span><i class="fr-lg fr-lg-path"></i>الطريق المقترح</span>
</div>
"""


# ---------------------------------------------------------------- حالة اللعبة
def new_game(seed=None):
    if seed is not None:
        st.session_state.seed = int(seed)
    st.session_state.game = FireRescue(seed=st.session_state.seed,
                                       **LEVELS[st.session_state.level])
    st.session_state.agent = RescueAgent(st.session_state.algo)
    st.session_state.hint_path = []
    st.session_state.auto_run = False


if 'game' not in st.session_state:
    st.session_state.seed = 3
    st.session_state.level = 'Medium'
    st.session_state.algo = 'BFS'
    new_game()


def move(key):
    g = st.session_state.game
    if g.over:
        return
    st.session_state.hint_path = []
    dr, dc = MOVES[key]
    target = (g.robot[0] + dr, g.robot[1] + dc)
    if target not in g.walls and target in neighbors(g.robot, *g.size):
        g.step(target)


def wait_turn():
    g = st.session_state.game
    if not g.over:
        st.session_state.hint_path = []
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


def restart_same():
    new_game(st.session_state.seed)


# ---------------------------------------------------------------- رأس الصفحة
st.markdown("""
<div>
  <p class="fr-title">روبوت الإنقاذ من الحريق</p>
  <p class="fr-sub">مشروع مادة الذكاء الاصطناعي — وكيل ذكي بيخطط طريقه جوه مبنى ولعان،
  باستخدام BFS و DFS و Greedy Best-First.</p>
  <p class="fr-team">سما داود · ريوان باسم · شريف أيمن · طه أشرف · سلمى محمد</p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- الإعدادات
c1, c2, c3, c4, c5 = st.columns([1.1, 1, 1.1, 1, 1])

with c1:
    level = st.selectbox('المستوى', list(LEVELS), index=list(LEVELS).index(st.session_state.level),
                         format_func=lambda k: LEVEL_AR[k])
with c2:
    mode = st.selectbox('الوضع', ['يدوي', 'الوكيل يلعب'])
with c3:
    algo = st.selectbox('الخوارزمية', list(ALGORITHMS), index=list(ALGORITHMS).index(st.session_state.algo))
with c4:
    seed = st.number_input('رقم الخريطة', min_value=0, max_value=9999,
                           value=int(st.session_state.seed), step=1)
with c5:
    st.write('')
    if st.button('خريطة جديدة', use_container_width=True):
        new_game((int(seed) * 7919 + 13) % 10000)

if level != st.session_state.level or algo != st.session_state.algo or int(seed) != st.session_state.seed:
    st.session_state.level, st.session_state.algo = level, algo
    new_game(int(seed))

game = st.session_state.game
agent = st.session_state.agent
agent_mode = mode == 'الوكيل يلعب'

# خطوة واحدة تلقائية في وضع الوكيل
if st.session_state.auto_run and agent_mode and not game.over:
    game.step(agent.act(game))
    st.session_state.hint_path = []


# ---------------------------------------------------------------- رسم الخريطة
def board_html(g, path):
    times = g.fire_times()
    order = sorted(g.people, key=lambda p: (times.get(p, 10 ** 9), p))
    rank = {p: i + 1 for i, p in enumerate(order)}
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
                inner = f'P{rank[pos]}'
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
        if game.dead:
            st.markdown('<div class="fr-banner fr-lose">الروبوت اتحرق! جرّب خريطة تانية أو غيّر الخوارزمية.</div>',
                        unsafe_allow_html=True)
        elif game.saved == game.total:
            st.markdown(f'<div class="fr-banner fr-win">المهمة خلصت — أنقذت كل الأشخاص '
                        f'({game.saved} من {game.total}) في {game.turn} دور.</div>',
                        unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="fr-banner fr-over">انتهت المهمة — أنقذت {game.saved} '
                        f'من {game.total} في {game.turn} دور.</div>', unsafe_allow_html=True)

with col_side:
    times = game.fire_times()
    left = lambda p: times[p] - game.turn if p in times else None
    order = sorted(game.people, key=lambda p: (times.get(p, 10 ** 9), p))
    rank = {p: i + 1 for i, p in enumerate(order)}

    stats = [
        ('الدور', f'<span class="fr-num">{game.turn}</span> / 300'),
        ('اتنقذوا', f'{game.saved} من {game.total}'),
        ('اتحرقوا', game.lost),
        ('شايل شخص؟', 'أيوه' if game.carrying else 'لأ'),
        ('الخانات المفحوصة', agent.expanded),
    ]
    rows = ''.join(f'<div class="fr-stat"><span>{k}</span><span>{v}</span></div>' for k, v in stats)
    st.markdown(f'<div class="fr-card"><h4>الحالة</h4>{rows}</div>', unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown('<div style="color:#d4af37;font-weight:700;font-size:.95rem;margin:0 0 10px 0">التحكم</div>',
                    unsafe_allow_html=True)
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
            st.button('مساعدة', key='hint_btn', on_click=show_hint, use_container_width=True,
                      disabled=game.over)
        with b2:
            st.button('من الأول', key='restart', on_click=restart_same, use_container_width=True)

        if agent_mode:
            label = 'وقف' if st.session_state.auto_run else 'شغّل الوكيل'
            st.button(label, key='auto_btn', on_click=toggle_auto, use_container_width=True,
                      disabled=game.over and not st.session_state.auto_run)
            st.button('خطوة واحدة', key='step', on_click=agent_step, use_container_width=True,
                      disabled=game.over)
    prio = ''
    for p in order:
        eta = left(p)
        when = 'خارج مسار النار' if eta is None else f'النار توصل بعد {eta} دور'
        prio += f'<div class="fr-prio"><b>P{rank[p]}</b> — صف {p[0] + 1}، عمود {p[1] + 1} — {when}</div>'
    if not prio:
        prio = '<div class="fr-prio">مفيش حد جوه.</div>'
    st.markdown(f'<div class="fr-card"><h4>أولوية الإنقاذ</h4>{prio}</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="fr-card"><h4>الكيبورد</h4>'
        '<div class="fr-prio"><span class="fr-key">↑</span><span class="fr-key">W</span> فوق · '
        '<span class="fr-key">↓</span><span class="fr-key">S</span> تحت</div>'
        '<div class="fr-prio"><span class="fr-key">←</span><span class="fr-key">A</span> شمال · '
        '<span class="fr-key">→</span><span class="fr-key">D</span> يمين</div>'
        '<div class="fr-prio"><span class="fr-key">Space</span> انتظار · '
        '<span class="fr-key">H</span> مساعدة</div></div>',
        unsafe_allow_html=True)

# ---------------------------------------------------------------- كيبورد
KEY_JS = """
<script>
(function () {
  var p = window.parent, d = p.document;
  if (p.__frKeyBound) return;
  p.__frKeyBound = true;
  var map = {ArrowUp: '▲', w: '▲', ArrowDown: '▼', s: '▼', ArrowLeft: '◀', a: '◀',
             ArrowRight: '▶', d: '▶', ' ': '⏸', x: '⏸', h: 'مساعدة'};
  p.addEventListener('keydown', function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    var t = e.target, tag = (t && t.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select' ||
        (t && t.isContentEditable)) return;
    var key = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    var label = map[key];
    if (!label) return;
    var buttons = Array.prototype.slice.call(d.querySelectorAll('button'));
    var hit = buttons.filter(function (b) {
      return (b.innerText || '').trim() === label && !b.disabled;
    });
    if (!hit.length) return;
    e.preventDefault(); e.stopPropagation();
    hit[hit.length - 1].click();
  }, true);
})();
</script>
"""
components.html(KEY_JS, height=0)

# ---------------------------------------------------------------- الشرح
with st.expander('إزاي اللعبة شغالة؟ (الخوارزميات والـ Agent)'):
    st.markdown("""
**فكرة اللعبة.** مبنى على شبكة، فيه حريق بيبدأ من خانة واحدة وينتشر كل `fire_delay` دور
في الأربع اتجاهات، والحيطان بتوقف النار. الروبوت بيبدأ من باب الخروج، ولازم يوصل لكل شخص
ويرجّعه للباب **واحد واحد** قبل ما النار توصلهم أو توصله.

**الوكيل (PEAS).** الأداء: عدد الأشخاص اللي اتنقذوا وعدد الخطوات. البيئة: شبكة فيها حيطان
ونار وأشخاص وباب خروج. المتحركات: فوق/تحت/يمين/شمال أو انتظار. الحساسات: الوكيل شايف
الخريطة كلها (Fully Observable). النوع: **Goal-based Agent** بيشتغل في حلقة **Sense → Think → Act**.

**BFS** — طابور FIFO، بيضمن أقصر طريق. مستخدم في حاجتين: أقصر طريق آمن للروبوت، وحساب
ميعاد وصول النار لكل خانة (Multi-source BFS).

**DFS** — مكدس LIFO، بيمشي في العمق. مستخدم في التأكد إن كل الأشخاص ممكن الوصول لهم وقت
توليد الخريطة، وكخيار للروبوت (طرقه أطول ولفّافة).

**Greedy Best-First** — طابور أولوية بمسافة مانهاتن `h(n)` بس. بيفحص خانات أقل بكتير،
بس مش بيضمن أقصر طريق.

**قرار الوكيل في كل دور.** لو شايل شخص، هدفه باب الخروج. لو مش شايل، بيحسب لكل شخص طريق
رايح وطريق راجع آمنين من النار، ويبدأ **باللي النار هتوصله الأول** (ولو اتنين متساويين
يختار الرحلة الأقصر). ولو مفيش هدف آمن، بيرجع ناحية الباب أو يبعد عن النار.
""")

if os.path.exists('results.json'):
    with st.expander('مقارنة الخوارزميات (100 خريطة، مستوى Medium)'):
        data = json.load(open('results.json', encoding='utf-8'))
        st.table({name: {'نسبة الإنقاذ %': f"{v['saved_pct']:.1f}",
                         'متوسط الأدوار': f"{v['avg_turns']:.1f}",
                         'متوسط الخانات المفحوصة': f"{v['avg_expanded']:.0f}",
                         'مرات احتراق الروبوت': str(v['deaths'])}
                  for name, v in data.items()})

# ---------------------------------------------------------------- تشغيل تلقائي
if st.session_state.auto_run and agent_mode and not game.over:
    time.sleep(0.35)
    st.rerun()
elif st.session_state.auto_run and game.over:
    st.session_state.auto_run = False
