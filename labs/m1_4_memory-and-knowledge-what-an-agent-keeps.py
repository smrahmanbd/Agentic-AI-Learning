"""Module 1.4: Memory and knowledge: what an agent keeps and looks up
Retrieve notes by shared key words. Runs offline with the standard library only."""
STOP = {"the", "for", "on", "of", "a", "is", "what"}
def keywords(text):
    return {w.strip("?.,'").lower() for w in text.split()} - STOP

notes = {"A": "Lane closure procedure for Highway works",
         "B": "Highway patrol contact list",
         "C": "Canteen opening hours"}
question = "Lane closure on Highway 40?"
q = keywords(question)

scores = {}
for name, text in notes.items():
    shared = q & keywords(text)
    scores[name] = len(shared) / len(q)
    print(name, sorted(shared), scores[name])

best = max(scores, key=scores.get)
print("retrieved:", best)
print("tokens: paste all", 50 * 200, "| retrieve 3:", 3 * 200, "| share seen:", 100 * 3 / 50, "%")
