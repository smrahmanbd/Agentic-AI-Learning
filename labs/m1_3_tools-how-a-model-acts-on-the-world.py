"""Module 1.3: Tools: how a model acts on the world
A tool list and a dispatcher. Runs offline with the standard library only."""
import json

def get_speed(road):   return {"road": road, "kmh": 18}
def list_incidents(road): return [{"road": road, "type": "crash", "lane": 2}]

TOOLS = {
    "get_speed": (get_speed, "Current mean speed on a road. Input: road (text)."),
    "list_incidents": (list_incidents, "Open incidents on a road. Input: road (text)."),
}

def run(call_text):
    """call_text is what the model wrote. We check it before running anything."""
    call = json.loads(call_text)
    if call["tool"] not in TOOLS:
        return {"error": "unknown tool " + call["tool"]}
    return TOOLS[call["tool"]][0](**call["input"])

for written in ['{"tool": "get_speed", "input": {"road": "Highway 40"}}',
                '{"tool": "close_road", "input": {"road": "Highway 40"}}']:
    print(written, "->", run(written))
print("tokens for 12 tools over 6 calls:", 12 * 150 * 6)
