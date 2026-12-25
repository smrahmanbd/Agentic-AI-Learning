"""Module 2.8: Run it for real: traces, budgets and a deployment checklist
A budget guard and a trace. Runs offline with the standard library only."""
import json

class BudgetExceeded(Exception): pass

class Harness:
    def __init__(self, max_steps, max_tokens):
        self.max_steps, self.max_tokens, self.tokens, self.trace = max_steps, max_tokens, 0, []
    def step(self, tool, tokens_read, ms, result):
        if len(self.trace) >= self.max_steps:        raise BudgetExceeded("step limit reached")
        if self.tokens + tokens_read > self.max_tokens: raise BudgetExceeded("token budget reached")
        self.tokens += tokens_read
        self.trace.append({"step": len(self.trace) + 1, "tool": tool, "tokens": tokens_read, "ms": ms, "result": result})

h = Harness(max_steps=15, max_tokens=5000)
script = [("camera", 500, 900, "truck in lane 2"), ("incidents", 800, 300, "crash 14:05"),
          ("speed", 1100, 9000, "18 km/h"), ("detour", 1400, 400, "Exit 11"), ("notify", 1700, 350, "sent")]
try:
    for tool, tokens, ms, result in script:
        h.step(tool, tokens, ms, result)
except BudgetExceeded as e:
    print("stopped:", e)
for row in h.trace: print(json.dumps(row))
slowest = max(h.trace, key=lambda r: r["ms"])
print("tokens used:", h.tokens, "| slowest step:", slowest["tool"], slowest["ms"], "ms")
print("monthly cost: US$", 2000 * 0.07 * 30, "| worst case at 15 steps:", 15 * 500 + 300 * 105, "tokens")
