"""Module 2.7: Write evaluations and read their statistics
Run an evaluation and report it honestly. Runs offline with the standard library only."""
import random, math

def mock_agent(task, rng):
    return rng.random() < task["p"]                 # True = passed; each task has its own difficulty

tasks = [{"name": f"task{i}", "p": p} for i, p in enumerate([0.95, 0.95, 0.9, 0.8, 0.4])]
rng, k = random.Random(7), 10
results = {t["name"]: [mock_agent(t, rng) for _ in range(k)] for t in tasks}

runs = [r for rs in results.values() for r in rs]
p = sum(runs) / len(runs)
margin = 1.96 * math.sqrt(p * (1 - p) / len(runs))
print(f"pass rate {p:.2f} +/- {margin:.2f} over {len(runs)} runs")
for name, rs in results.items():
    print(f"{name}: {sum(rs)}/{k} passed | all {k} passed: {all(rs)}")
print("tasks passed every time:", sum(all(rs) for rs in results.values()), "of", len(tasks))
print("theory for the worked example: margin", round(1.96 * math.sqrt(0.8 * 0.2 / 50), 3), "| pass^8", round(0.8 ** 8, 3))
