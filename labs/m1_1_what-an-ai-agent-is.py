"""Module 1.1: What an AI agent is
A four-step agent loop with a scripted model. Runs offline with the standard library only."""
# The "model" here is a script, so the run is the same every time and needs no internet.
SCRIPT = ["get_camera Highway40", "get_incidents Highway40", "get_sensor Highway40", "DONE crash in lane 2, speed 18 km/h"]
TOOLS = {"get_camera": lambda road: "stopped vehicle in lane 2",
         "get_incidents": lambda road: "crash reported 14:05",
         "get_sensor": lambda road: "mean speed 18 km/h"}
S, a = 500, 300                      # tokens of instructions; tokens added per step
context, total = S, 0
for step, decision in enumerate(SCRIPT, 1):
    total += context                 # the model rereads everything so far
    name, arg = decision.split(" ", 1)
    if name == "DONE":
        print(f"step {step}: read {context} tokens -> report: {arg}")
        break
    print(f"step {step}: read {context} tokens -> {name}({arg}) -> {TOOLS[name](arg)}")
    context += a
print("total tokens read:", total)
