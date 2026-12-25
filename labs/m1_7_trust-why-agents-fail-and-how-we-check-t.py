"""Module 1.7: Trust: why agents fail and how we check them
How step errors multiply. Runs offline with the standard library only."""
def task_success(p, n):
    return p ** n            # every one of n independent steps must succeed

for n in (1, 5, 10, 20):
    print(f"{n:2d} steps at 0.95 per step: {100 * task_success(0.95, n):5.1f}%")
print(f"10 steps at 0.99 per step: {100 * task_success(0.99, 10):5.1f}%")

n = 1                        # first task length where success drops below half
while task_success(0.95, n) >= 0.5:
    n += 1
print("below 50% from", n, "steps")
