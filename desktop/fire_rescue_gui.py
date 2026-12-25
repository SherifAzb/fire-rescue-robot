"""Fire Rescue Robot - Tkinter GUI. Run: python fire_rescue_gui.py"""

import random, heapq
import tkinter as tk
from tkinter import ttk
from collections import deque

MOVES = {'w': (-1, 0), 's': (1, 0), 'a': (0, -1), 'd': (0, 1)}

def build_path(parent, start, goal):
    path, node = [], goal
    while node != start:
        path.append(node)
        node = parent[node]
    return path[::-1]

def neighbors(cell, rows, cols):
    r, c = cell
    for dr, dc in MOVES.values():
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            yield (nr, nc)

def bfs(start, goal, size, passable):
    """Queue (FIFO): يضمن أقصر طريق"""
    queue = deque([(start, 0)])
    parent = {start: None}
    expanded = 0
    while queue:
        node, depth = queue.popleft()
        expanded += 1
        if node == goal:
            return build_path(parent, start, goal), expanded
        for nxt in neighbors(node, *size):
            if nxt not in parent and passable(nxt, depth + 1):
                parent[nxt] = node
                queue.append((nxt, depth + 1))
    return None, expanded

def dfs(start, goal, size, passable):
    """Stack (LIFO): بيمشي في العمق، ومش بيضمن أقصر طريق"""
    stack = [(start, None, 0)]
    parent = {}
    best = {}      # أقل عدد خطوات وصلنا بيه لكل خانة
    expanded = 0
    while stack:
        node, par, depth = stack.pop()
        # نرجع للخانة تاني بس لو وصلناها من طريق أقصر (النار بتخلي الوقت مهم)
        if node in best and depth >= best[node]:
            continue
        best[node] = depth
        parent[node] = par
        expanded += 1
        if node == goal:
            return build_path(parent, start, goal), expanded
        for nxt in neighbors(node, *size):
            if (nxt not in best or depth + 1 < best[nxt]) and passable(nxt, depth + 1):
                stack.append((nxt, node, depth + 1))
    return None, expanded

def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def greedy(start, goal, size, passable):
    """Priority Queue حسب h(n) فقط"""
    frontier = [(manhattan(start, goal), start, 0)]
    parent = {start: None}
    expanded = 0
    while frontier:
        _, node, depth = heapq.heappop(frontier)
        expanded += 1
        if node == goal:
            return build_path(parent, start, goal), expanded
        for nxt in neighbors(node, *size):
            if nxt not in parent and passable(nxt, depth + 1):
                parent[nxt] = node
                heapq.heappush(frontier, (manhattan(nxt, goal), nxt, depth + 1))
    return None, expanded

ALGORITHMS = {'BFS': bfs, 'DFS': dfs, 'Greedy': greedy}

class FireRescue:
    def __init__(self, rows=11, cols=15, people=4, wall_ratio=0.22,
                 fire_delay=7, seed=None):
        self.size = (rows, cols)
        self.rows, self.cols = rows, cols
        self.fire_delay = fire_delay
        rng = random.Random(seed)
        self.exit = (0, 0)
        cells = [(r, c) for r in range(rows) for c in range(cols)]

        # نولد خرائط لحد ما DFS يأكد إن كل الأشخاص ممكن الوصول لهم
        while True:
            self.walls = {x for x in cells if x != self.exit and rng.random() < wall_ratio}
            free = [x for x in cells if x not in self.walls and manhattan(x, self.exit) > 5]
            if len(free) < people + 1:
                continue
            chosen = rng.sample(free, people + 1)
            self.people = set(chosen[:people])
            fire_start = chosen[people]
            open_cell = lambda cell, step: cell not in self.walls
            if (manhattan(fire_start, self.exit) > 10 and
                    all(dfs(self.exit, p, self.size, open_cell)[0] for p in self.people)):
                break

        self.fire = {fire_start}
        self.robot = self.exit
        self.carrying = False
        self.turn = self.saved = self.lost = 0
        self.total = people
        self.dead = False

    def fire_times(self):
        """رقم الدور اللي النار هتوصل فيه كل خانة"""
        times = {cell: self.turn for cell in self.fire}
        queue = deque(self.fire)
        next_spread = (self.turn // self.fire_delay + 1) * self.fire_delay
        while queue:
            node = queue.popleft()
            t = next_spread if node in self.fire else times[node] + self.fire_delay
            for nxt in neighbors(node, *self.size):
                if nxt not in self.walls and nxt not in times:
                    times[nxt] = t
                    queue.append(nxt)
        return times

    def step(self, move):
        """move = خانة مجاورة، أو نفس مكان الروبوت للانتظار"""
        if move not in self.walls and move in neighbors(self.robot, *self.size):
            self.robot = move
        self.turn += 1

        if self.robot in self.fire:
            self.dead = True
            return
        if self.robot == self.exit and self.carrying:
            self.carrying = False
            self.saved += 1
        if self.robot in self.people and not self.carrying:
            self.people.remove(self.robot)
            self.carrying = True

        if self.turn % self.fire_delay == 0:
            self.fire |= {n for f in self.fire for n in neighbors(f, *self.size)
                          if n not in self.walls}
            burned = self.people & self.fire
            self.people -= burned
            self.lost += len(burned)
            if self.robot in self.fire:
                self.dead = True

    @property
    def over(self):
        if self.dead or self.turn >= 300:
            return True
        # لو مش شايل حد ومفيش حد ينفع يتنقذ، الروبوت بينسحب والمهمة تنتهي
        return not self.carrying and not self.can_rescue()

    def can_rescue(self):
        times = self.fire_times()
        def trip(start, goal, offset):
            safe = lambda c, step: (c not in self.walls and
                                    self.turn + offset + step < times.get(c, 10**9))
            return bfs(start, goal, self.size, safe)[0]
        for person in self.people:
            go = trip(self.robot, person, 0)
            if go is not None and trip(person, self.exit, len(go)) is not None:
                return True
        return False

class RescueAgent:
    def __init__(self, algorithm='BFS'):
        self.search = ALGORITHMS[algorithm]
        self.expanded = 0
        self.path = []

    def find(self, game, start, goal, times, offset=0):
        # الخانة آمنة لو الروبوت هيوصلها قبل النار
        def safe(cell, step):
            return cell not in game.walls and game.turn + offset + step < times.get(cell, 10**9)
        path, n = self.search(start, goal, game.size, safe)
        self.expanded += n
        return path

    def plan_is_valid(self, game, times):
        """هل الخطة القديمة لسه تنفع نكمل عليها؟"""
        if self.path and self.path[0] == game.robot:   # الخطوة دي اتنفذت
            self.path = self.path[1:]
        if not self.path or self.path[0] not in neighbors(game.robot, *game.size):
            return False
        goal = self.path[-1]
        if game.carrying:
            if goal != game.exit:
                return False
        elif goal not in game.people:
            return False
        return all(cell not in game.walls and game.turn + i < times.get(cell, 10**9)
                   for i, cell in enumerate(self.path, 1))

    def act(self, game):
        times = game.fire_times()                     # Sense
        # لو فيه خطة شغالة نكملها، بدل ما نحسب طريق جديد كل خطوة ونلف حوالين نفسنا
        if self.plan_is_valid(game, times):
            return self.path[0]
        self.path = []
        if game.carrying:                             # Think
            self.path = self.find(game, game.robot, game.exit, times) or []
        else:
            options = []
            for person in sorted(game.people):
                go = self.find(game, game.robot, person, times)
                if go is None:
                    continue
                back = self.find(game, person, game.exit, times, offset=len(go))
                if back is not None:
                    # الأولوية: اللي النار هتوصله الأول، ولو اتساووا الرحلة الأقصر
                    options.append((times.get(person, 10**9), len(go) + len(back), go))
            if options:
                self.path = min(options)[2]
            elif game.robot != game.exit:
                self.path = self.find(game, game.robot, game.exit, times) or []
        if self.path:                                 # Act
            return self.path[0]
        spots = [game.robot] + [n for n in neighbors(game.robot, *game.size) if n not in game.walls]
        return max(spots, key=lambda c: times.get(c, 10**9))

LEVELS = {'Easy': dict(people=3, wall_ratio=0.18, fire_delay=10),
          'Medium': dict(people=4, wall_ratio=0.22, fire_delay=7),
          'Hard': dict(people=6, wall_ratio=0.22, fire_delay=5)}

CELL = 46
COLORS = {'bg': '#141a2e', 'grid': '#2a3352', 'wall': '#6b7490', 'fire': '#e53935',
          'person': '#e6c35c', 'exit': '#1f8a63', 'robot': '#2f7df6', 'path': '#4b3f72'}
THEME = {'window': '#0f1424', 'panel': '#1b2236', 'text': '#eef0f6', 'gold': '#d4af37'}


def apply_theme(root):
    bg, panel, text, gold = THEME.values()
    root.configure(bg=bg)
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('.', background=bg, foreground=text, fieldbackground=panel,
                    bordercolor=gold, lightcolor=panel, darkcolor=panel,
                    arrowcolor=gold, insertcolor=text)
    style.configure('TButton', background=panel, foreground=gold, padding=(10, 4))
    style.map('TButton', background=[('active', '#2c3654')],
              foreground=[('disabled', '#6b7288')])
    style.map('TCombobox', fieldbackground=[('readonly', panel)],
              foreground=[('readonly', text)])
    root.option_add('*TCombobox*Listbox.background', panel)
    root.option_add('*TCombobox*Listbox.foreground', text)
KEYS = {'up': 'w', 'w': 'w', 'down': 's', 's': 's',
        'left': 'a', 'a': 'a', 'right': 'd', 'd': 'd'}


class App:
    def __init__(self, root):
        self.root = root
        root.title('Fire Rescue Robot')
        root.resizable(False, False)
        self.job = None
        apply_theme(root)

        top = ttk.Frame(root, padding=8)
        top.grid(row=0, column=0, columnspan=2, sticky='w')
        self.mode = tk.StringVar(value='Agent')
        self.algo = tk.StringVar(value='BFS')
        self.seed = tk.StringVar(value='3')
        self.level = tk.StringVar(value='Medium')

        ttk.Label(top, text='Mode').pack(side='left')
        mode = ttk.Combobox(top, textvariable=self.mode, values=['Agent', 'Manual'],
                            state='readonly', width=8)
        mode.pack(side='left', padx=(4, 12))
        ttk.Label(top, text='Algorithm').pack(side='left')
        algo = ttk.Combobox(top, textvariable=self.algo, values=list(ALGORITHMS),
                            state='readonly', width=8)
        algo.pack(side='left', padx=(4, 12))
        ttk.Label(top, text='Level').pack(side='left')
        level = ttk.Combobox(top, textvariable=self.level, values=list(LEVELS),
                             state='readonly', width=8)
        level.pack(side='left', padx=(4, 12))
        ttk.Label(top, text='Map seed').pack(side='left')
        seed = ttk.Entry(top, textvariable=self.seed, width=6)
        seed.pack(side='left', padx=(4, 12))
        ttk.Button(top, text='Restart', command=self.restart, takefocus=False).pack(side='left')
        ttk.Button(top, text='New map', command=self.new_map, takefocus=False).pack(side='left', padx=4)

        for box in (mode, algo, level):
            box.bind('<<ComboboxSelected>>', lambda e: self.restart())
        seed.bind('<Return>', lambda e: self.restart())

        self.canvas = tk.Canvas(root, bg=COLORS['bg'], highlightthickness=3,
                                highlightbackground=THEME['gold'], highlightcolor=THEME['gold'])
        self.canvas.grid(row=1, column=0, padx=8, pady=(0, 8))

        side = ttk.Frame(root, padding=8, width=240)
        side.grid(row=1, column=1, sticky='n')
        self.stats = ttk.Label(side, font=('Segoe UI', 12), justify='left')
        self.stats.pack(anchor='w')
        ttk.Label(side, text='Rescue priority\n(turns until fire arrives)',
                  font=('Segoe UI', 10, 'bold')).pack(anchor='w', pady=(14, 4))
        self.priority = tk.Listbox(side, width=28, height=6, takefocus=False,
                                   font=('Consolas', 10), activestyle='none',
                                   bg=THEME['panel'], fg=THEME['gold'], highlightthickness=1,
                                   highlightbackground=THEME['gold'], borderwidth=0)
        self.priority.pack(anchor='w')

        self.thinking = ttk.Label(side, font=('Segoe UI', 10), wraplength=230, justify='left')
        self.thinking.pack(anchor='w', pady=(8, 0))

        controls = ttk.Frame(side)
        controls.pack(anchor='w', pady=14)
        self.play_btn = ttk.Button(controls, command=self.toggle, takefocus=False)
        self.play_btn.grid(row=0, column=0)
        self.step_btn = ttk.Button(controls, text='Step', command=self.agent_step, takefocus=False)
        self.step_btn.grid(row=0, column=1, padx=4)
        ttk.Label(side, text='Speed').pack(anchor='w')
        self.speed = tk.IntVar(value=5)
        tk.Scale(side, from_=1, to=10, orient='horizontal', variable=self.speed,
                 length=200, takefocus=False, bg=THEME['window'],
                 fg=THEME['text'], troughcolor=THEME['panel'], highlightthickness=0,
                 activebackground=THEME['gold']).pack(anchor='w')
        ttk.Label(side, justify='left', text=(
            '\nManual mode:\n  Arrows / WASD : move\n  Space / X : wait\n'
            '  H : hint from the agent')).pack(anchor='w')
        self.message = ttk.Label(side, foreground=THEME['gold'], font=('Segoe UI', 12, 'bold'), wraplength=230)
        self.message.pack(anchor='w', pady=10)

        root.bind('<Key>', self.on_key)
        self.restart()

    # ---------- game control ----------
    def stop(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None

    def new_map(self):
        self.seed.set(str(random.randrange(10000)))
        self.restart()

    def restart(self):
        self.stop()
        try:
            seed = int(self.seed.get())
        except ValueError:
            seed = 3
            self.seed.set('3')
        self.game = FireRescue(seed=seed, **LEVELS[self.level.get()])
        self.agent = RescueAgent(self.algo.get())
        self.path = []
        self.plan = None      # (الهدف، عدد الخطوات الباقية)
        self.canvas.config(width=self.game.cols * CELL, height=self.game.rows * CELL)
        self.root.focus_set()
        self.draw()

    def toggle(self):
        if self.job:
            self.stop()
            self.draw()
        elif self.mode.get() == 'Agent' and not self.game.over:
            self.tick()

    def tick(self):
        self.job = None
        self.advance()
        if not self.game.over:
            self.job = self.root.after(1100 - 100 * self.speed.get(), self.tick)
        self.draw()

    def advance(self):
        move = self.agent.act(self.game)
        self.game.step(move)
        self.path = self.agent.path[1:]
        self.plan = (self.agent.path[-1], len(self.path)) if self.agent.path else (None, 0)

    def agent_step(self):
        if self.mode.get() == 'Agent' and not self.game.over:
            self.stop()
            self.advance()
            self.draw()

    def on_key(self, event):
        if isinstance(event.widget, ttk.Entry):   # typing in the seed box
            return
        if self.mode.get() != 'Manual' or self.game.over:
            return
        key, game = event.keysym.lower(), self.game
        if key == 'h':
            self.agent.act(game)
            self.path = self.agent.path
            self.plan = (self.path[-1], len(self.path)) if self.path else (None, 0)
        elif key in ('space', 'x'):
            game.step(game.robot)
            self.path, self.plan = [], None
        elif key in KEYS:
            dr, dc = MOVES[KEYS[key]]
            target = (game.robot[0] + dr, game.robot[1] + dc)
            if target in game.walls or target not in neighbors(game.robot, *game.size):
                return
            game.step(target)
            self.path, self.plan = [], None
        else:
            return
        self.draw()

    # ---------- drawing ----------
    def cell(self, pos, color, pad=0, oval=False, text='', text_color='black'):
        r, c = pos
        box = (c * CELL + pad, r * CELL + pad, (c + 1) * CELL - pad, (r + 1) * CELL - pad)
        shape = self.canvas.create_oval if oval else self.canvas.create_rectangle
        shape(*box, fill=color, outline=COLORS['grid'])
        if text:
            self.canvas.create_text(c * CELL + CELL / 2, r * CELL + CELL / 2, text=text,
                                    fill=text_color, font=('Segoe UI', 11, 'bold'))

    def draw(self):
        game, over = self.game, self.game.over
        times = game.fire_times()
        left = lambda p: times[p] - game.turn if p in times else None
        order = sorted(game.people, key=lambda p: (times.get(p, 10**9), p))
        rank = {p: i + 1 for i, p in enumerate(order)}

        self.canvas.delete('all')
        for r in range(game.rows):
            for c in range(game.cols):
                pos = (r, c)
                color = (COLORS['wall'] if pos in game.walls else
                         COLORS['fire'] if pos in game.fire else
                         COLORS['path'] if pos in self.path else COLORS['bg'])
                self.cell(pos, color)
        self.cell(game.exit, COLORS['exit'], text='EXIT', text_color='white')
        for p in order:
            self.cell(p, COLORS['person'], pad=6, oval=True, text=f'P{rank[p]}')
        self.cell(game.robot, COLORS['robot'], pad=4, text='R+P' if game.carrying else 'R',
                  text_color='white')

        self.stats.config(text=(f'Turn: {game.turn}\nSaved: {game.saved}/{game.total}\n'
                                f'Lost: {game.lost}\nCarrying: {"Yes" if game.carrying else "No"}\n'
                                f'Expanded nodes: {self.agent.expanded}'))
        if self.plan is None:
            thought = '-'
        elif self.plan[0] is None:
            thought = 'No safe path: avoiding fire'
        else:
            goal, steps = self.plan
            target = ('EXIT' if goal == game.exit else
                      f'P{rank[goal]}' if goal in rank else 'person (picked up)')
            thought = f'{target}, {steps} steps left'
        self.thinking.config(text=f'Agent target: {thought}')
        self.priority.delete(0, 'end')
        for p in order:
            eta = left(p)
            self.priority.insert('end', f'P{rank[p]}  row {p[0]:>2}, col {p[1]:>2}  '
                                        f'{"safe" if eta is None else eta}')

        agent_mode = self.mode.get() == 'Agent'
        self.play_btn.config(text='Pause' if self.job else 'Start',
                             state='normal' if agent_mode and not over else 'disabled')
        self.step_btn.config(state='normal' if agent_mode and not over else 'disabled')
        if over:
            self.stop()
            result = 'The robot burned!' if game.dead else 'Mission over.'
            self.message.config(text=f'{result}\nRescued {game.saved} of {game.total}')
        else:
            self.message.config(text='')


if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()
