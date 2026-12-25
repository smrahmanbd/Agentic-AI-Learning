"""Module 3.8: Scaling, governance and your capstone design
Review load at scale, and risk-based flagging. Runs offline with the standard library only."""
def review_hours(runs, flagged_share, minutes):
    return runs * flagged_share * minutes / 60

for runs in (2000, 20000):
    h = review_hours(runs, 0.10, 2)
    print(f"{runs:6d} runs/day, 10% flagged: {h:5.1f} hours = {h / 8:.2f} reviewers")

# risk-based flagging: review by what the action can do, not at a flat rate
mix = {"read or look up": (0.70, 0.00), "draft for a person": (0.22, 0.02),
       "send inside the organisation": (0.06, 0.25), "act on the road or the public": (0.02, 1.00)}
runs, minutes, total = 20000, 2, 0
for kind, (share, flag) in mix.items():
    n = runs * share * flag
    total += n
    print(f"{kind:30s} share {share:4.0%} flagged {flag:4.0%} -> {n:5.0f} reviews")
h = total * minutes / 60
print(f"risk-based: {total:.0f} reviews = {h:.1f} hours = {h / 8:.2f} reviewers; every public-facing action is seen")
print(f"overall flagged share: {total / runs:.1%}")
