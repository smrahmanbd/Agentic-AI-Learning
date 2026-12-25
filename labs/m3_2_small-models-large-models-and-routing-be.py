"""Module 3.2: Small models, large models and routing between them
Blended cost and quality, with router mistakes. Runs offline with the standard library only."""
def blended(share_easy, cost_small, cost_large):
    return share_easy * cost_small + (1 - share_easy) * cost_large

cost = blended(0.8, 0.2, 2.0)
print(f"blended cost {cost:.2f} cents | saving {100 * (1 - cost / 2.0):.0f}%")

def quality(share_easy, misrouted_hard, small_easy=0.95, small_hard=0.40, large_hard=0.85):
    hard = 1 - share_easy
    return share_easy * small_easy + hard * (1 - misrouted_hard) * large_hard + hard * misrouted_hard * small_hard

print(f"all-large quality  {100 * (0.8 * 0.97 + 0.2 * 0.85):.2f}%")
for m in (0.0, 0.25, 0.5):
    print(f"routing, {m:.0%} of hard cases misrouted: {100 * quality(0.8, m):.2f}%")

# escalation: the small model passes a case up when it fails a check, catching 80% of its own failures on misrouted cases
m, caught = 0.25, 0.8
recovered = 0.2 * m * (1 - 0.40) * caught * 0.85
print(f"with escalation at 25% misrouting: {100 * (quality(0.8, m) + recovered):.2f}%")
