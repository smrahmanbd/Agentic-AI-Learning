"""Module 2.5: Implement plan-and-execute and reflection
Plan, execute, check and revise. Runs offline with the standard library only."""
TOOLS = {"get_incident": lambda: {"road": "Highway 40", "km": 12, "cause": "crash", "lanes": 1},
         "get_detour":   lambda: "Exit 11 to Ring Road"}

def planner(goal):                                   # one call writes the whole plan
    return ["get_incident", "get_detour", "write_notice"]

def writer(facts, feedback):
    text = f"{facts['cause'].title()} on {facts['road']}."
    if "location" in feedback: text += f" Near km {facts['km']}."
    if "detour" in feedback:   text += f" Use {facts['detour']}."
    return text

def critic(text):                                    # checks against a written checklist
    checklist = {"location": "km", "detour": "Use "}
    return [item for item, marker in checklist.items() if marker not in text]

facts = {}
for step in planner("Write a public notice for the Highway 40 incident"):
    if step == "get_incident": facts.update(TOOLS[step]())
    elif step == "get_detour": facts["detour"] = TOOLS[step]()
feedback = []
for round_no in range(1, 4):
    draft = writer(facts, feedback)
    faults = critic(draft)
    print(f"round {round_no}: {draft!r} | faults: {faults}")
    if not faults: break
    feedback += faults
q, r = 0.6, 3
print("pass within 3 rounds:", round(1 - (1 - q) ** r, 3), "| average calls:", round(2 * (1 - (1 - q) ** r) / q, 2))
