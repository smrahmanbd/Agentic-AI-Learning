"""Module 3.6: When many agents beat one, and when they do not
Speed-up, ceiling and coordination. Runs offline with the standard library only."""
def speedup(f, n):
    return 1 / ((1 - f) + f / n)

f = 0.8
print(f"ceiling with unlimited agents: {1 / (1 - f):.1f}x")
for n in (1, 2, 4, 8, 16, 64):
    print(f"{n:3d} agents: best case {speedup(f, n):.2f}x | all-to-all channels {n * (n - 1) // 2:5d} | via coordinator {n}")

def with_overhead(f, n, loss_per_channel=0.004):
    """Best-case speed-up reduced by a small loss for every channel that must be kept in step."""
    return speedup(f, n) * max(0, 1 - loss_per_channel * n * (n - 1) / 2)

best = max(range(1, 33), key=lambda n: with_overhead(f, n))
print("with a 0.4% loss per channel, the best team size is", best, "agents at", round(with_overhead(f, best), 2), "x")
print("and 32 agents give", round(with_overhead(f, 32), 2), "x")
