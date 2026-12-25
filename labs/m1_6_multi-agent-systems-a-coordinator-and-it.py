"""Module 1.6: Multi-agent systems: a coordinator and its workers
Coordinator and three workers. Runs offline with the standard library only."""
def worker(part):
    findings = {"cameras": "stopped truck in lane 2", "patrol": "unit 7 arriving in 4 min", "hospital route": "Exit 12 clear"}
    return f"{part}: {findings[part]}"          # each worker returns one short line

def coordinator(job):
    parts = ["cameras", "patrol", "hospital route"]     # split the job
    reports = [worker(p) for p in parts]                # hand out and collect
    return job + " -> " + "; ".join(reports)            # combine

print(coordinator("Crash on Highway 40"))
chat = 2000
print("single agent tokens:", 4 * chat, "| multi-agent tokens:", 15 * chat, "| ratio:", 15 / 4)
