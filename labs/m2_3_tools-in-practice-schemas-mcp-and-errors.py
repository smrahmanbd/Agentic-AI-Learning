"""Module 2.3: Tools in practice: schemas, MCP and errors
Schema check, useful errors and retries. Runs offline with the standard library only."""
import re

class Transient(Exception): pass

OUTCOMES = iter(["timeout", "ok", "ok"])          # scripted: the first attempt times out
def read_sensor(sensor_id):
    if next(OUTCOMES) == "timeout": raise Transient("sensor service timed out")
    return {"sensor": sensor_id, "kmh": 18}

def call_tool(sensor_id, attempts=3):
    if not re.fullmatch(r"S-\d{4}", str(sensor_id)):         # schema: reject before running
        return {"error": f"sensor_id must look like S-1234; you sent {sensor_id!r}", "retry": False}
    for attempt in range(1, attempts + 1):
        try:
            return {"result": read_sensor(sensor_id), "attempts": attempt}
        except Transient as e:
            last = str(e)
    return {"error": last, "retry": False}

print(call_tool("Highway 40"))        # permanent: fix the input, do not retry
print(call_tool("S-0412"))            # transient: second attempt succeeds
f, k = 0.10, 3
print("success within 3 attempts:", round(1 - f ** k, 3), "| average attempts:", round((1 - f ** k) / (1 - f), 2))
