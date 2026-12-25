"""Module 2.6: Orchestrate three agents and read their messages
A coordinator, three workers and a message log. Runs offline with the standard library only."""
LOG = []
def send(sender, receiver, text):
    LOG.append((sender, receiver, text)); return text

def worker(name, brief):
    send("coordinator", name, brief)
    found = {"cameras": "truck stopped in lane 2 at km 12", "patrol": "unit 7 on scene, lane 2 closed",
             "detours": "Exit 11 to Ring Road adds 6 min"}[name]
    return send(name, "coordinator", found)

def coordinator(goal):
    briefs = {"cameras": "Find what is blocking Highway 40, km 10 to 14. Cameras only. Reply in one sentence.",
              "patrol":  "Get patrol status for Highway 40 km 12. Radio log only. Reply in one sentence.",
              "detours": "Find the best detour around Highway 40 km 12. Routing tool only. Reply in one sentence."}
    summaries = [worker(name, brief) for name, brief in briefs.items()]
    missing = [w for w, s in zip(briefs, summaries) if not s]      # verify before combining
    return "INCOMPLETE: " + str(missing) if missing else goal + ": " + "; ".join(summaries)

print(coordinator("Highway 40 status"))
for sender, receiver, text in LOG: print(f"{sender:>11} -> {receiver:<11} {text}")
w, ctx, b, s = 3, 4000, 200, 300
print("one agent:", 1000 + w * ctx, "| coordinator window:", 1000 + w * (b + s), "| total:", 1000 + w * (b + s) + w * ctx)
