"""Module 3.3: Tool safety, prompt injection and agents that talk to agents
Layered defence: independent and correlated. Runs offline with the standard library only."""
import random

def attack_succeeds(rng, layers, correlated):
    if correlated:                       # one draw decides all layers: a clever attack beats them together
        u = rng.random()
        return all(u < p for p in layers)
    return all(rng.random() < p for p in layers)

layers = [0.20, 0.30, 0.10]              # chance an attack passes filter, model, approval
N = 100_000
for correlated in (False, True):
    rng = random.Random(3)
    rate = sum(attack_succeeds(rng, layers, correlated) for _ in range(N)) / N
    print(f"{'fail together ' if correlated else 'independent   '}: {100 * rate:.2f}% of attempts -> {1000 * rate:.0f} per 1,000 documents")
print("theory, independent:", round(1000 * 0.2 * 0.3 * 0.1, 1), "| theory, together:", 1000 * min(layers))

# least privilege: a tool the agent does not have cannot be misused
tools_with_approval = {"read_sensor": False, "draft_notice": False, "send_notice": True}
print("an injected 'send_notice' call needs approval:", tools_with_approval["send_notice"])
