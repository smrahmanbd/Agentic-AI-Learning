"""Module 1.2: The model as engine: tokens and the context window
Budget a context window. Runs offline with the standard library only."""
def tokens(words):            # rule of thumb for English: 1 token is about 0.75 words
    return round(words / 0.75)

window = 8000
parts = {"instructions": 400, "tool descriptions": 600, "conversation": 1200}
for i in range(1, 4):
    parts[f"field report {i}"] = tokens(600)

used = sum(parts.values())
for name, t in parts.items():
    print(f"{name:20s}{t:6d}")
print(f"{'used':20s}{used:6d}")
print(f"{'left':20s}{window - used:6d}")
extra = (window - used) // tokens(600)
print("more reports that would fit:", extra)
