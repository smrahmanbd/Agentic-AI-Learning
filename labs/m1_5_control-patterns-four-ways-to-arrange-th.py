"""Module 1.5: Control patterns: four ways to arrange the steps
Chain or parallel: count the seconds. Runs offline with the standard library only."""
def chain(n, s):
    return n * s, n                    # seconds, model calls

def parallel(n, s, m):
    return s + m, n + 1                # slowest branch plus the merge; one extra call

for n in (1, 3, 6):
    c_time, c_calls = chain(n, 4)
    p_time, p_calls = parallel(n, 4, 1)
    print(f"{n} subtasks: chain {c_time:2d} s ({c_calls} calls) | parallel {p_time} s ({p_calls} calls) | saved {c_time - p_time} s")

def route(kind):                       # routing: send each input to its own handler
    return {"crash": "incident desk", "breakdown": "recovery desk"}.get(kind, "duty officer")
for kind in ("crash", "breakdown", "flooding"):
    print(kind, "->", route(kind))
