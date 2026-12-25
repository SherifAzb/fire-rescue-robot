"""محرك لعبة روبوت الإنقاذ من الحريق + خوارزميات البحث.

النسخة دي منقولة من الـ notebook بنفس المنطق بالظبط:
نفس BFS و DFS و Greedy، ونفس كلاس اللعبة وكلاس الوكيل،
بس من غير أي حاجة خاصة بالرسم (matplotlib / tkinter) عشان تشتغل على الويب.
"""

import heapq
import random
from collections import deque

MOVES = {'w': (-1, 0), 's': (1, 0), 'a': (0, -1), 'd': (0, 1)}

LEVELS = {'Easy': dict(people=3, wall_ratio=0.18, fire_delay=10),
          'Medium': dict(people=4, wall_ratio=0.22, fire_delay=7),
          'Hard': dict(people=6, wall_ratio=0.22, fire_delay=5)}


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

        # رقم ثابت لكل شخص (P1..Pn) عشان اللي بيتنقذ ما يغيّرش أرقام الباقيين
        self.ids = {p: i + 1 for i, p in enumerate(sorted(self.people))}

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

    def status(self):
        return (f"Turn: {self.turn} | Saved: {self.saved}/{self.total} | "
                f"Lost: {self.lost} | Carrying: {'Yes' if self.carrying else 'No'}")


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
