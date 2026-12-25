"""Module 2.4: Build retrieval: chunks, search and a context budget
Chunk, score with cosine similarity, and measure. Runs offline with the standard library only."""
import math, re
from collections import Counter

def chunk(words, size, overlap):
    step = size - overlap
    return [words[i:i + size] for i in range(0, max(1, len(words) - overlap), step)]

def cosine(a, b):
    ca, cb = Counter(a), Counter(b)
    dot = sum(ca[w] * cb[w] for w in ca)
    return dot / (math.sqrt(sum(v * v for v in ca.values())) * math.sqrt(sum(v * v for v in cb.values())))

words = lambda s: re.findall(r"[a-z0-9]+", s.lower())
notes = ["Lane closure on Highway 40 needs patrol approval and two warning signs",
         "Highway patrol contact numbers and shift times",
         "Closure of a lane for roadworks: place warning signs 500 m ahead",
         "Canteen menu and opening hours"]
q = words("How do I close a lane on Highway 40? Which warning signs?")
ranked = sorted(range(len(notes)), key=lambda i: cosine(q, words(notes[i])), reverse=True)
for i in ranked: print(round(cosine(q, words(notes[i])), 3), notes[i])

retrieved, useful = set(ranked[:2]), {0, 2}
print("precision:", len(retrieved & useful) / len(retrieved), "| recall:", len(retrieved & useful) / len(useful))
print("chunks for a 12,000-token manual:", len(chunk(list(range(12000)), 500, 100)))
