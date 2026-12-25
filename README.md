# Agentic AI in three goes

An open, interactive course on **agentic AI**: language models that work in a loop, use tools, remember, plan and act. You go through the whole subject three times, each time deeper, with a traffic control room as the running example.

| Go | Level | Modules | Focus |
|---|---|---|---|
| 1 · Foundations | Introductory | 8 | What an agent is; tokens and the context window; tools; memory and retrieval; four control patterns; coordinator and workers; why agents fail; the harness and the value sum |
| 2 · Build and implement | Intermediate | 8 | Write the loop; reasoning, structured output and cost; schemas, MCP and retries; build retrieval; plan-and-execute and reflection; orchestrate three agents; evaluation statistics; traces and budgets |
| 3 · Research frontier | Advanced | 8 | When not to build an agent; small and large models; prompt injection; graphs and long memory; voting and pattern failures; many agents or one; designing a study; scale and governance |

**Live site (after GitHub Pages is switched on):** https://smrahmanbd.github.io/Agentic-AI-Learning/

The course covers the subject matter of five books (see `books.html`) in its own words; it does not reproduce them:
Grootendorst and Alammar, *An Illustrated Guide to AI Agents*; Gullí, *Agentic Design Patterns*; Noring, *Building Production-Ready AI Agents*; Biswas and Talukdar, *Building Agentic AI Systems*; Liu, *Agentic AI Playbook*.

## How it teaches

- **Ibn Khaldun's graded passes** set the order: three goes over the same eight themes.
- **Feynman's plain-language test** sets the wording: every module starts from an everyday picture and ends with a teach-back prompt.
- **Bloom's taxonomy** sets the assessment: every question is tagged with its level and has an answer.

Every module has the same eleven parts: why it matters, everyday picture, build it up, worked example, real example, see it (diagram and explorer), where the picture breaks, try it (Python), check yourself (quiz, open questions, teach-back, worked problem), remember it, reading list.

## What else is on the site

- **Pick the pattern** (`game.html`): 30 timed rounds in three levels; match a task to the right pattern.
- **Question bank** (`questions.html`, `downloads/question-bank.csv`): 240 questions with answers, filterable by go, Bloom level and type.
- **Memory stories** (`stories.html`): one chained story per go, with a recall mode.
- **Books map** (`books.html`): chapters of the five books by course theme.
- **Study guide** (`study-guide/`): Markdown for study away from the screen, with a hand-worked run of the agent loop and all answers.
- **Labs** (`labs/`): every module's code as a script, plus `agent_mock_or_real.py`, the loop with a switch between a mock model and a real one.

## Build

```bash
python3 build.py          # validates everything, then writes the site
python3 -m http.server    # open http://localhost:8000
```

`build.py` needs Python 3.10+ and Node (used only to check the explorer formulas). It stops with an error if:

- any code example fails to run (the captured output is what the pages show);
- any number in a worked example or worked problem differs from its recomputed value (`checks=` in the module source);
- any explorer's starting readout differs from its worked example (`expect=` in the explorer spec);
- any quiz item does not have exactly one correct option, or a quiz spans fewer than three Bloom levels.

## Structure

- `content/go1.py`, `go2.py`, `go3.py`: the source of every module, one `mod(...)` call each. `content/h.py` holds the helpers; `content/extras.py` holds game rounds, memory stories, the books map and the hand-worked procedure.
- `build.py`: validation and page generation. Add a page to the navigation in `topbar()`. Bump `VER` when a file in `assets/` changes.
- `assets/css/site.css`: the design tokens (road-sign colours, Overpass and Source Serif 4) and every layout. `assets/js/site.js`: theme switch, quizzes, explorers, the loop demo, the game, stories and question filters. No libraries.
- Generated: `index.html`, `go*.html`, `modules/`, `game.html`, `questions.html`, `stories.html`, `books.html`, `study-guide/`, `downloads/`, `labs/m*.py`. Edit the sources, not these.

## Questions by Bloom level

| Go | Remember | Understand | Apply | Analyze | Evaluate | Create | Total |
|---|---|---|---|---|---|---|---|
| 1 | 16 | 24 | 16 | 8 | 8 | 8 | 80 |
| 2 | 0 | 16 | 24 | 24 | 8 | 8 | 80 |
| 3 | 0 | 8 | 16 | 24 | 24 | 8 | 80 |

## Notes

- Explorers and code use small exact calculations with illustrative numbers (for example US$3 and US$15 per million tokens). They teach the ideas and are not measurements of any product or price list.
- Real examples are summarised in the course's own words and labelled by kind: benchmark, research prototype, simulation, vendor report. Check arXiv identifiers and figures against the originals before citing.
- Statements about the state of the field are as of December 2026 and will age.
- The chapter list for Liu's *Agentic AI Playbook* was not publicly available when the books map was made; that column is approximate.
- Independent teaching material by Syed Masiur Rahman (KFUPM).
