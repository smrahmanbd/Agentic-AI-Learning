"""Module 2.2: The engine in detail: reasoning, structured output and cost
Validate a structured reply and ask again. Runs offline with the standard library only."""
import json

SCHEMA = {"cycle_s": int, "green_split": float, "reason": str}

def validate(text):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        return None, f"not valid JSON: {e.msg}"
    for field, kind in SCHEMA.items():
        if field not in data:             return None, f"missing field {field}"
        if not isinstance(data[field], kind): return None, f"{field} should be {kind.__name__}"
    return data, "ok"

replies = ["Cycle 90 seconds, split 0.55",                                   # free text
           '{"cycle_s": "90", "green_split": 0.55, "reason": "peak flow"}',     # wrong type
           '{"cycle_s": 90, "green_split": 0.55, "reason": "peak flow"}']       # good
for attempt, text in enumerate(replies, 1):
    data, msg = validate(text)
    print(f"attempt {attempt}: {msg}")
    if data: break                        # otherwise the error message goes back to the model
print("used:", data)

def cents(inp, out, think=0, pin=3, pout=15):
    return (inp * pin + (out + think) * pout) / 1e4
print("cost without thinking:", cents(4000, 300), "cents | with:", cents(4000, 300, 2000), "cents")
