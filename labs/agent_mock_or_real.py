"""The agent loop from module 2.1 with a switch between a mock model and a real one.

Default: the mock model, so the run is free, offline and identical every time.
    python3 labs/agent_mock_or_real.py

Real model (not exercised by the course build; check your provider's current documentation first):
    export ANTHROPIC_API_KEY=...        # your key
    export AGENT_MODEL=...              # a model name from your provider's model list
    python3 labs/agent_mock_or_real.py --real
The real path uses only the standard library and asks the model to reply in one line of JSON.
"""
import json, os, sys, urllib.request

TOOLS = {"camera": lambda road: "stopped truck in lane 2", "incidents": lambda road: "crash reported 14:05", "speed": lambda road: "18 km/h"}
SYSTEM = ("You are a traffic assistant. Tools: camera(road), incidents(road), speed(road). "
          'Reply with ONE line of JSON and nothing else: {"tool": "<name>", "road": "<road>"} to use a tool, '
          'or {"final": "<two-sentence report>"} when you have enough evidence.')


def mock_model(context):
    seen = " ".join(context)
    for tool in ("camera", "incidents", "speed"):
        if tool + ":" not in seen:
            return json.dumps({"tool": tool, "road": "Highway 40"})
    return json.dumps({"final": "Crash in lane 2 since 14:05. Traffic is moving at 18 km/h."})


def real_model(context):
    body = json.dumps({"model": os.environ["AGENT_MODEL"], "max_tokens": 300, "system": SYSTEM,
                       "messages": [{"role": "user", "content": "\n".join(context)}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={
        "x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["content"][0]["text"].strip()


def run_agent(goal, model, max_steps=8):
    context = [goal]
    for step in range(1, max_steps + 1):
        reply = model(context)
        try:
            action = json.loads(reply)
        except json.JSONDecodeError:
            context.append("error: reply was not valid JSON; reply with one line of JSON only"); continue
        if "final" in action:
            print(f"step {step}: final"); return action["final"]
        tool = action.get("tool")
        result = TOOLS[tool](action.get("road", "")) if tool in TOOLS else f"error: unknown tool {tool!r}"
        print(f"step {step}: {tool} -> {result}")
        context.append(f"{tool}: {result}")
    return "Stopped: step limit reached without an answer."


if __name__ == "__main__":
    use_real = "--real" in sys.argv
    if use_real and not (os.environ.get("ANTHROPIC_API_KEY") and os.environ.get("AGENT_MODEL")):
        sys.exit("Set ANTHROPIC_API_KEY and AGENT_MODEL first, or run without --real to use the mock model.")
    print(run_agent("Why is Highway 40 slow?", real_model if use_real else mock_model))
