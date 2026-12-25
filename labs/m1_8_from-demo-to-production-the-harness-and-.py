"""Module 1.8: From demo to production: the harness and the value
Is the agent worth it?. Runs offline with the standard library only."""
def by_hand(minutes, wage):
    return minutes / 60 * wage

def with_agent(run_cost, check_minutes, usable, minutes, wage):
    checking = check_minutes / 60 * wage
    redo = (1 - usable) * by_hand(minutes, wage)     # failures are redone by hand
    return run_cost + checking + redo

hand = by_hand(20, 60)
for check in (5, 10, 15):
    agent = with_agent(0.5, check, 0.80, 20, 60)
    print(f"checking {check:2d} min: by hand {hand:.1f} | with agent {agent:.1f} | saved {hand - agent:.1f} riyals")

MAX_STEPS = 8                                        # one harness limit, in code
steps = 0
while steps < MAX_STEPS:
    steps += 1                                       # a confused agent would loop forever without this
print("stopped after", steps, "steps")
