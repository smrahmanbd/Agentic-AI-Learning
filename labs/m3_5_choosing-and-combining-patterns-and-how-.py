"""Module 3.5: Choosing and combining patterns, and how they fail
Majority voting: gain, cost and correlation. Runs offline with the standard library only."""
from math import comb
import random

def majority(p, n):
    return sum(comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range((n + 1) // 2, n + 1))

for p in (0.7, 0.4):
    print(f"p = {p}: one attempt {p:.3f} | majority of 5 {majority(p, 5):.3f} | majority of 11 {majority(p, 11):.3f}")

def simulate(p, n, shared, trials=50_000, seed=5):
    """shared = chance that all attempts make the same draw (a common blind spot)."""
    rng, wins = random.Random(seed), 0
    for _ in range(trials):
        if rng.random() < shared:
            votes = [rng.random() < p] * n            # everyone right or wrong together
        else:
            votes = [rng.random() < p for _ in range(n)]
        wins += sum(votes) > n / 2
    return wins / trials

for shared in (0.0, 0.5, 1.0):
    print(f"shared errors {shared:.0%}: majority of 5 at p = 0.7 is right {simulate(0.7, 5, shared):.3f}")
