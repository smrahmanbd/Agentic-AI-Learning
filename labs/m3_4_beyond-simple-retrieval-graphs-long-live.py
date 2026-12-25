"""Module 3.4: Beyond simple retrieval: graphs, long-lived memory and open problems
Two-hop question: search versus walking a graph. Runs offline with the standard library only."""
docs = {"d1": "Bridge B-3 on Highway 40 is closed for repairs",
        "d2": "Junction J-12 lies downstream of bridge B-3",
        "d3": "Junction J-12 is run by controller C-7",
        "d4": "Controller C-9 runs junction J-30"}
question = "Which controller runs the junction downstream of the closed bridge on Highway 40?"

def overlap(q, text):
    w = lambda s: set(s.lower().replace("?", "").split())
    return len(w(q) & w(text))
ranked = sorted(docs, key=lambda d: overlap(question, docs[d]), reverse=True)
print("one-shot top 2:", ranked[:2], "-> contains the controller fact:", "d3" in ranked[:2])

GRAPH = {("B-3", "status"): "closed", ("B-3", "downstream"): "J-12", ("J-12", "controller"): "C-7", ("J-30", "controller"): "C-9"}
entity = "B-3"                                   # hop 0: the closed bridge
for relation in ("downstream", "controller"):    # hops 1 and 2: follow edges
    entity = GRAPH[(entity, relation)]
    print("follow", relation, "->", entity)
print("answer:", entity)
for h in (1, 2, 3, 4):
    print(h, "facts at 70% each:", round(100 * 0.7 ** h, 1), "%")
