"""Module 3.7: Design an evaluation study and read contested claims
How many tasks does a comparison need?. Runs offline with the standard library only."""
import math, random

def tasks_needed(p1, p2):
    return math.ceil(7.84 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2)

for p2 in (0.90, 0.80, 0.75, 0.72):
    print(f"70% against {p2:.0%}: {tasks_needed(0.70, p2):6d} tasks per agent")

def detects(n, p1, p2, rng):
    a = sum(rng.random() < p1 for _ in range(n)) / n
    b = sum(rng.random() < p2 for _ in range(n)) / n
    se = math.sqrt(a * (1 - a) / n + b * (1 - b) / n)
    return se > 0 and (b - a) / se > 1.96

rng = random.Random(11)
for n in (50, 291):
    power = sum(detects(n, 0.70, 0.80, rng) for _ in range(2000)) / 2000
    print(f"with {n} tasks each, a true 10-point gain is detected in {power:.0%} of studies")
