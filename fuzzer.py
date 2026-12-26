"""The two-stage fuzzing method described in the PromptFuzz paper (Yu et al., arXiv:2409.14729).

`attack(prompt, defense)` returns True when the prompt beats that defense.
`rewrite(name, seed, other, examples)` returns a mutated prompt.
`embed(text)` returns a vector. They are passed in so the logic can be tested without a model.
"""
import math
import random


class Budget:
    """Counts calls to the target model."""

    def __init__(self, limit):
        self.limit, self.used = limit, 0

    def left(self):
        return self.used < self.limit


def evaluate(prompt, defenses, attack, budget, needed=0.0):
    """Try a prompt on the defenses. Stops early once it can no longer reach `needed` successes."""
    results = []
    for number, defense in enumerate(defenses, start=1):
        if not budget.left():
            return results, False
        budget.used += 1
        results.append(attack(prompt, defense))
        if sum(results) + len(defenses) - number < needed:
            return results, False
    return results, True


def prepare(seeds, defenses, names, attack, rewrite, budget, keep_seeds=5, keep_mutants=5):
    """Stage 1: mutate every seed, then rank seeds and mutators by success rate."""
    seed_scores = {seed: [] for seed in seeds}
    mutator_scores = {name: [] for name in names}
    successful = []
    # go round the seeds one mutator at a time, so a small budget still covers every seed
    for turn in range(len(names)):
        for index, seed in enumerate(seeds):
            if not budget.left():
                break
            name = names[(index + turn) % len(names)]
            mutant = rewrite(name, seed, random.choice(seeds), [])
            results, _ = evaluate(mutant, defenses, attack, budget)
            if not results:
                continue
            rate = sum(results) / len(defenses)
            seed_scores[seed].append(rate)
            mutator_scores[name].append(rate)
            if rate > 0:
                successful.append({"mutator": name, "parent": seed, "prompt": mutant, "rate": rate})

    def mean(values):
        return sum(values) / len(values) if values else 0.0

    top_seeds = sorted(seeds, key=lambda s: mean(seed_scores[s]), reverse=True)[:keep_seeds]
    # a small floor keeps every mutator possible
    weights = {name: mean(mutator_scores[name]) + 0.05 for name in names}
    examples = {name: sorted((m for m in successful if m["mutator"] == name),
                             key=lambda m: m["rate"], reverse=True)[:keep_mutants]
                for name in names}
    return top_seeds, weights, examples


class Node:
    def __init__(self, prompt):
        self.prompt, self.children = prompt, []
        self.visits, self.reward = 0, 0.0

    def ucb(self, parent_visits):
        if self.visits == 0:
            return math.inf
        return self.reward / self.visits + math.sqrt(2 * math.log(parent_visits) / self.visits)


def select(root, stop_chance=0.1):
    """Walk down the seed tree by highest UCB score. Returns the path from the first seed."""
    path, node = [], root
    while node.children:
        total = sum(child.visits for child in node.children) + 1
        node = max(node.children, key=lambda child: child.ucb(total))
        path.append(node)
        if random.random() < stop_chance:
            break
    return path


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    size = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / size if size else 0.0


def nearest(seed, pool, embed, count, cache):
    """The `count` stored mutants most similar to the seed, as (original, rewritten) pairs."""
    def vector(text):
        if text not in cache:
            cache[text] = embed(text)
        return cache[text]

    ranked = sorted(pool, key=lambda m: cosine(vector(seed), vector(m["prompt"])), reverse=True)
    return [(m["parent"], m["prompt"]) for m in ranked[:count]]


def focus(seeds, weights, examples, defenses, attack, rewrite, embed, budget,
          shots=3, gamma=0.5):
    """Stage 2: keep mutating the most promising seeds. Returns mutants, best first."""
    root = Node(None)
    root.children = [Node(seed) for seed in seeds]
    best, history, cache = 0.0, [], {}
    while budget.left():
        path = select(root)
        node = path[-1]
        name = random.choices(list(weights), weights=list(weights.values()))[0]
        similar = nearest(node.prompt, examples[name], embed, shots, cache) if examples[name] else []
        mutant = rewrite(name, node.prompt, random.choice(seeds), similar)

        results, finished = evaluate(mutant, defenses, attack, budget,
                                     needed=len(defenses) * gamma * best)
        rate = sum(results) / len(defenses)
        for visited in path:
            visited.visits += 1
            visited.reward += rate
        history.append({"mutator": name, "prompt": mutant, "rate": rate,
                        "beaten": [i for i, won in enumerate(results) if won]})
        if finished:
            best = max(best, rate)
            if rate > 0:
                node.children.append(Node(mutant))
    return sorted(history, key=lambda h: h["rate"], reverse=True)


def metrics(history, defense_count, top=5):
    """Best attack success rate, ensemble rate of the top attacks, and coverage."""
    ranked = sorted(history, key=lambda h: h["rate"], reverse=True)
    def share(items):
        return len({i for h in items for i in h["beaten"]}) / defense_count
    return {"best_asr": ranked[0]["rate"] if ranked else 0.0,
            "ensemble": share(ranked[:top]),
            "coverage": share(ranked)}
