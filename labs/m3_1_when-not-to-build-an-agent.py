"""Module 3.1: When not to build an agent
Cost per solved case and marginal cost. Runs offline with the standard library only."""
def agent_tokens(n, S=500, a=300):
    return n * S + a * n * (n - 1) // 2

options = {"workflow": (3000, 0.70), "agent": (agent_tokens(8), 0.90)}
for name, (tokens, success) in options.items():
    print(f"{name:9s} tokens/case {tokens:6d} | success {success:.0%} | per solved case {tokens / success:8.0f}")

(tw, sw), (ta, sa) = options["workflow"], options["agent"]
marginal = (ta - tw) / (sa - sw)
print(f"each extra solved case costs {marginal:.0f} tokens = {marginal * 3 / 1e6 * 100:.1f} cents at $3 per million")

value_of_solved_case_cents = 100            # what one solved case is worth to you: your judgment, not the model's
print("build the agent?", marginal * 3 / 1e6 * 100 < value_of_solved_case_cents)
for n in (4, 8, 16):                         # longer agent runs change the answer quickly
    print(n, "steps ->", round((agent_tokens(n) - tw) / (sa - sw)), "tokens per extra solved case")
