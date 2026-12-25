"""Module 2.1: Write the agent loop yourself
A complete agent loop with a mock model. Runs offline with the standard library only."""
def mock_model(context):
    """Stands in for a language model: picks the next action from what has been observed so far."""
    seen = " ".join(context)
    if "camera:" not in seen:    return ("call", "camera", "Highway 40")
    if "incidents:" not in seen: return ("call", "incidents", "Highway 40")
    if "speed:" not in seen:     return ("call", "speed", "Highway 40")
    return ("final", "Crash in lane 2 since 14:05; traffic at 18 km/h.", None)

TOOLS = {"camera": lambda r: "stopped truck in lane 2", "incidents": lambda r: "crash reported 14:05", "speed": lambda r: "18 km/h"}

def run_agent(goal, max_steps=8):
    context, trace = ["You are a traffic assistant.", goal], []
    for step in range(1, max_steps + 1):
        kind, a, b = mock_model(context)
        if kind == "final":
            trace.append((step, "final", a)); return a, trace
        if a not in TOOLS:
            result = "error: unknown tool"
        else:
            result = TOOLS[a](b)
        context.append(f"{a}: {result}")           # the observation the model reads next time
        trace.append((step, a, result))
    return "Stopped: step limit reached without an answer.", trace

answer, trace = run_agent("Why is Highway 40 slow?")
for row in trace: print(row)
print("answer:", answer)
print("with max_steps=2:", run_agent("Why is Highway 40 slow?", 2)[0])
S, a, n = 500, 300, 10
print("tokens read over 10 steps:", n * S + a * n * (n - 1) // 2)
