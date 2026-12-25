"""مقارنة الخوارزميات على نفس الخرائط وحفظ النتيجة في results.json.

شغّله بـ: python analysis.py
"""

import json

from game import ALGORITHMS, LEVELS, FireRescue, RescueAgent


def evaluate(algorithm, games=100, level='Medium'):
    saved = turns = expanded = total = deaths = 0
    for seed in range(games):
        game, agent = FireRescue(seed=seed, **LEVELS[level]), RescueAgent(algorithm)
        while not game.over:
            game.step(agent.act(game))
        saved += game.saved
        total += game.total
        turns += game.turn
        deaths += game.dead
        expanded += agent.expanded
    return {'saved_pct': round(100 * saved / total, 1),
            'avg_turns': round(turns / games, 1),
            'avg_expanded': round(expanded / games, 1),
            'deaths': int(deaths)}


if __name__ == '__main__':
    results = {name: evaluate(name) for name in ALGORITHMS}
    with open('results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    for name, values in results.items():
        print(name, values)
