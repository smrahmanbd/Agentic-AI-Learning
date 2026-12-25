"""Game rounds, memory stories, the books map and the hand-worked central procedure."""

# (level, scenario, options with the correct one FIRST, why). The page shuffles the options.
GAME = [
 (1, "Every morning at six the system fetches the counts, writes a summary and emails it. The steps never change.", ["Prompt chain", "Agent loop", "Team of agents"], "Fixed steps in a fixed order are a chain. Nothing needs deciding along the way."),
 (1, "Fire reports go to one desk, breakdowns to another, floods to a third.", ["Routing", "Reflection", "Parallel work"], "Classify the input, then send it to the handler built for that kind: routing."),
 (1, "Check the cameras, the patrol radio and the hospital route at the same time, then combine.", ["Parallel work", "Prompt chain", "Routing"], "Independent checks run side by side and are merged: parallelization."),
 (1, "A second call checks the draft notice against a checklist and the first call rewrites it.", ["Reflection", "Retrieval", "Routing"], "Write, check against a standard, revise: reflection."),
 (1, "Before answering, the system searches the procedures and pastes the best three pages into the prompt.", ["Retrieval", "Reflection", "Step limit"], "Search first, then let the model write from what was found: retrieval-augmented generation."),
 (1, "An operator must press Approve before the message appears on the roadside sign.", ["Human in the loop", "Tool use", "Parallel work"], "A person approves a risky action before it happens."),
 (1, "The surrounding program refuses to let a run go beyond ten steps.", ["Step limit", "Routing", "Retrieval"], "A hard stop enforced outside the model: a budget in the harness."),
 (1, "A lead agent hands three sub-tasks to three helpers and merges their short reports.", ["Coordinator and workers", "Prompt chain", "Reflection"], "One agent splits and combines; others each do a part in their own window."),
 (1, "The model writes get_speed('H40'). The program runs it and hands back '18 km/h'.", ["Tool use", "Retrieval", "Human in the loop"], "The model asks for a function by name; the program runs it and returns the result."),
 (1, "Nobody knows what to check next until each result comes in, so the model chooses one step at a time.", ["Agent loop", "Prompt chain", "Routing"], "When the next step depends on the last result, the model must choose as it goes: the agent loop."),

 (2, "Translate a fixed warning template into Arabic and English, then shorten it to fit the sign. Always the same three steps.", ["A three-step chain", "An agent with ten tools", "Five agents voting"], "Known steps in a known order need only a chain. Anything more adds cost and ways to fail."),
 (2, "Speed on one road has dropped. It could be a crash, weather, roadworks or a faulty sensor.", ["An agent loop with read-only tools", "A fixed three-step chain", "One model call with no tools"], "The next check depends on what the last one found, so the model must choose steps. Read-only tools keep it safe."),
 (2, "Two hundred incident files must each be checked for the same missing field by tomorrow.", ["Parallel workers, one file each", "One agent reading all files in one window", "A critic reviewing a single summary"], "The items are independent and alike. Split them, run side by side and merge."),
 (2, "Operators ask questions about a 400-page manual that is revised every month.", ["Retrieve the relevant pages for each question", "Paste the whole manual into every prompt", "Rely on what the model already knows"], "Retrieval fits the window, costs little and follows each revision. The model alone has never seen your manual."),
 (2, "The sensor service times out about one call in ten.", ["Retry passing failures, a few times", "Turn on more thinking", "Add a second agent"], "A timeout is a passing failure. Three attempts lift success from 90% to 99.9%."),
 (2, "The model keeps sending a road name where a sensor number is required.", ["Check the input against a schema and return a clear error", "Retry the same call three times", "Raise the step limit"], "A wrong input fails every time. A schema check with a helpful message lets the model correct itself."),
 (2, "Nine requests in ten are simple lookups, one in ten needs real analysis, and the bill is too high.", ["Route the easy ones to a small model and pass hard ones up", "Send everything to the largest model", "Send everything to the smallest model"], "Most of the saving is in the easy share. Escalation protects the hard cases."),
 (2, "Public warnings sometimes go out without the detour.", ["A critic that checks each draft against a written checklist", "A larger context window", "More worker agents"], "A missing required item is exactly what a checklist catches. Window size and team size do not address it."),
 (2, "Now and then a run loops for eighty steps and costs several dollars.", ["Hard budgets on steps and tokens", "A longer system prompt asking it to stop", "A knowledge graph"], "Only a limit enforced by the harness is certain to stop a runaway run. A request in the prompt may be ignored."),
 (2, "A prompt was edited last week and something that used to work broke without anyone noticing.", ["Rerun a fixed test set after every change", "Ask the model whether it still works", "Add a third reflection round"], "A regression test set catches what a change breaks before users do."),

 (3, "A vendor shows its agent beating yours 84% to 76% on 60 tasks.", ["Not established yet: the gap is inside the margin for 60 tasks", "Adopt the vendor's agent at once", "Dismiss the result as dishonest"], "With 60 tasks each rate is uncertain by about ten points. Ask for hundreds of tasks at equal budgets."),
 (3, "A team proposes eight agents debating to answer 'what is the speed limit on Highway 40?'.", ["Over-built: one tool call answers it", "Sound: debate improves every answer", "Sound if the agents use different models"], "A lookup needs a lookup. Eight agents multiply cost and failure points for no gain."),
 (3, "On a hard diagnosis task a single attempt is right 40% of the time. Someone suggests taking the majority of five attempts.", ["Voting would make it worse; improve the single attempt first", "Voting will lift it well above 40%", "Voting changes nothing"], "Below 50%, a majority is wrong more often than one attempt: about 32% here."),
 (3, "An agent reads public web pages and can also send notices to the public without approval.", ["Remove or gate the sending power; do not rely on the model to resist planted text", "Add a sentence telling it to ignore web instructions", "Give it a larger model"], "Untrusted content plus an outward action is the dangerous pair. Permissions and approval do not depend on the model's judgment."),
 (3, "Simulator results show a language-model signal controller beating fixed-time plans.", ["Promising, but not yet evidence for deployment", "Proof that it will improve city traffic", "Worthless because it is a simulation"], "Simulation is the right first stage. Sensor faults, controller hardware, safety limits and field trials are still open."),
 (3, "Reviewers approve 99.8% of flagged actions in about five seconds each.", ["Oversight has become automatic: re-aim the flags by risk", "The agent is clearly safe", "Hire faster reviewers"], "Instant, uniform approval means people are no longer judging. Fewer, better-aimed flags restore real review."),
 (3, "A knowledge graph is proposed for a store where every question is a single procedure lookup.", ["Not worth building: plain retrieval answers single-fact questions", "Worth it: graphs always retrieve better", "Worth it if the graph is large"], "Graphs earn their cost on questions that chain several facts. For one-hop lookups they add upkeep and error."),
 (3, "A workflow solves 70% of cases for 3,000 tokens. An agent solves 90% for 12,400. Each solved case saves an operator ten minutes.", ["Build the agent: each extra solved case costs about 14 cents", "Keep the workflow: the agent is three times dearer", "Impossible to decide from these numbers"], "Marginal cost is 47,000 tokens per extra solved case, far below the value of ten minutes of staff time."),
 (3, "Three defences each stop 90% of injection attempts, and the team claims 99.9% protection.", ["The claim assumes the defences fail separately, which is unlikely", "The claim is correct arithmetic and therefore safe", "Three defences are too many"], "Defences that all rely on spotting odd wording tend to fail together. The true figure may be near 90%."),
 (3, "Four fifths of a job can run in parallel. The team wants to go from 16 agents to 64 to finish sooner.", ["Little to gain: 16 already give 4 times, and the ceiling is 5", "Four times as many agents will be four times as fast", "It will be slower with any number above 16, by law"], "The serial fifth caps the speed-up at five. More agents mostly add coordination."),
]

# One chained story per go: (key term, absurd picture that leads into the next one).
STORIES = {
 1: ("The roundabout that would not let go", [
  ("Agent loop", "A goat circles a roundabout, sniffing each exit, kicking a button and reading the sign that lights up, round and round until a sign says EXIT. As it leaves, it bumps into a window."),
  ("Tokens and the context window", "On the window sill a toucan pecks words into crumbs and lines them up; when the sill is full the oldest crumbs fall off and land in an open toolbox."),
  ("Tools", "The toolbox is full of telephones. A parrot that cannot leave its perch squawks a number, and a butler on roller skates dials it and skates the answer over to a filing cabinet."),
  ("Memory and retrieval", "An elephant opens the cabinet, which stretches to the horizon, pulls out just three folders with its trunk and drops them on a tiny desk. The folders are held together by paperclips."),
  ("Control patterns", "The paperclips link into a chain, slide down a splitting slide into parallel swimming lanes, and each swimmer checks their goggles in a mirror held by a conductor."),
  ("Coordinator and workers", "The conductor stands on a traffic island waving a baton at three ants, each carrying its own little window and shouting a one-line report. Their shouts startle a row of penguins."),
  ("Reliability and guardrails", "Ten penguins pass a melting ice cube down the line, each licking off a twentieth, and a lifeguard blows a whistle before the last penguin can throw what is left at a racehorse."),
  ("Harness and value", "The racehorse stands in a harness hung with a stopwatch, a notebook and a piggy bank, while its jockey checks on a calculator whether the race paid for the hay."),
 ]),
 2: ("The workshop of ridiculous machines", [
  ("Writing the loop", "A cook stirs a pot while reading a notebook that unrolls across the floor like a carpet; a STOP-sign timer rings at step eight and the carpet rolls out of the door into a taxi."),
  ("Reasoning and structured output", "In the taxi an engineer scribbles on scratch paper pouring out of the meter, which charges for every scribble, then stamps a tidy form and posts it into a wall socket."),
  ("Schemas, MCP and retries", "The socket is shaped like a handshake and fits every plug in the city; beside it a telephone happily redials a busy line but melts on a wrong number, dripping onto a paper guillotine."),
  ("Chunks, search and budgets", "The guillotine chops a manual into index cards that overlap like roof tiles; a magpie picks the five shiniest and drops them at the feet of a road supervisor."),
  ("Planning and reflection", "The supervisor nails a plan as long as a scarf to a traffic cone, while an inspector with a mirror for a face ticks a clipboard and hands the scarf to an editor."),
  ("Briefs and summaries", "The editor fires paper slips from a toaster at three reporters; two slips say the same thing, two reporters collide, and the third dribbles a basketball out of the newsroom."),
  ("Evaluation statistics", "The player must sink eight shots in a row through a hoop made of a bent ruler while a referee holds error bars like goalposts; the last ball bounces onto a passing lorry."),
  ("Traces and budgets", "The lorry trails a tachograph like a toilet roll, its fuel card snaps shut like a mousetrap, and a checklist is stapled to the driver's hat."),
 ]),
 3: ("The night shift at the edge of the map", [
  ("When not to build an agent", "A traffic officer in full uniform directs an empty junction at three in the morning beside a humming signal, while a banker's scale weighs the whistle against one solved problem. The scale tips toward a hospital."),
  ("Small and large models", "At the hospital door a triage nurse pulls a railway lever, sending toy cars down a wide cheap ramp and a few up a golden staircase; one ambulance slips down the cheap ramp and lands in a mail tray."),
  ("Prompt injection", "In the tray a letter sprouts a tiny megaphone and shouts orders at a clerk, while three sieves stacked like a wedding cake catch most of the shouting and a spider catches the rest."),
  ("Graphs and long memory", "The spider walks its web from a broken bridge to a junction to a control box, while an elephant behind it throws out week-old newspapers that flutter up to a traffic light."),
  ("Voting and its limits", "On the light sit five identical owls hooting their votes; they copy the first owl, so five green lamps all mean the same wrong thing, and the noise wakes nine ants."),
  ("Many agents or one", "The nine ants, each with a walkie-talkie, heave at one grain of rice in a storm of crackling, while a lone ant carries nine crumbs down nine streets to a farm."),
  ("Designing a study", "The farmer splits 291 tiny fields with a giant ruler and feeds only the left halves, while a toy traffic light in a snow globe insists it has fixed the whole city. The harvest goes to a bakery."),
  ("Scale and governance", "The baker tastes loaves on a conveyor belt that speeds up until they blur, and a red mushroom-shaped STOP button grows beside one named person's hand."),
 ]),
}

# (title, authors, note, url)
BOOKS = [
 ("An Illustrated Guide to AI Agents", "Maarten Grootendorst and Jay Alammar (O'Reilly)", "Ten chapters in two parts: the anatomy of an agent, then specialised agents. Strongest on pictures and on how the model itself works.", "https://www.oreilly.com/library/view/an-illustrated-guide/9798341662681/"),
 ("Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems", "Antonio Gullí (Springer)", "Twenty-one patterns, one per chapter, each with runnable code. Use it as the pattern reference.", "https://link.springer.com/book/10.1007/978-3-032-01402-3"),
 ("Building Production-Ready AI Agents", "Christoffer Noring (Packt)", "From a first model call through tool calling, RAG and ReAct to testing, deployment and the agent harness.", "https://github.com/PacktPublishing/Building-Production-Ready-AI-Agents"),
 ("Building Agentic AI Systems", "Anjanava Biswas and Wrick Talukdar (Packt)", "Three parts: foundations, design techniques, then trust, safety and applications.", "https://www.packtpub.com/en-us/product/9781803238753"),
 ("Agentic AI Playbook: A Practical Guide to Design, Build and Scale AI Agents", "Helena Liu", "A practitioner's guide organised around design, build and scale. Contents page not publicly available; mapping is approximate.", "https://www.amazon.sa/-/en/Agentic-AI-Playbook-Practical-Design/dp/B0GW9GFGY6"),
]

# One row per theme, one cell per book in the order of BOOKS.
BOOKMAP = [
 ["Ch. 1 Introduction", "Introductory material: what makes a system agentic", "Ch. 1 Introduction", "Ch. 1 Fundamentals of generative AI; ch. 2 Principles of agentic systems; ch. 3 Essential components", "Design: what agents are and when to use them"],
 ["Ch. 2 Large language models; ch. 3 Reasoning LLMs", "Ch. 17 Reasoning techniques; appendix A Advanced prompting", "Ch. 3 and 4 on LLMs and building with them", "Ch. 1 Fundamentals of generative AI", "Build: choosing and prompting models"],
 ["Ch. 5 Tool usage, learning and protocols", "Ch. 5 Tool use; ch. 10 MCP; ch. 12 Exception handling and recovery; ch. 15 Inter-agent communication (A2A)", "Ch. 5 Tool calling", "Ch. 5 Enabling tool use and planning", "Build: connecting agents to systems"],
 ["Ch. 4 Memory", "Ch. 8 Memory management; ch. 9 Learning and adaptation; ch. 14 Knowledge retrieval (RAG)", "Ch. 6 RAG; ch. 7 Advanced RAG; the GraphRAG chapter", "Ch. 3 Essential components of intelligent agents", "Build: knowledge and memory"],
 ["Ch. 6 Planning and reflection", "Ch. 1 Prompt chaining; ch. 2 Routing; ch. 3 Parallelization; ch. 4 Reflection; ch. 6 Planning; ch. 20 Prioritization; ch. 21 Exploration and discovery", "Ch. 8 The ReAct pattern; ch. 10 and 11 on architecture and planning", "Ch. 4 Reflection and introspection; ch. 7 Effective agentic system design techniques", "Design: workflows and patterns"],
 ["Ch. 8 Multi-agent systems", "Ch. 7 Multi-agent; ch. 15 Inter-agent communication (A2A)", "Ch. 12 Agent orchestration and autonomy; multi-agent patterns", "Ch. 6 The coordinator, worker and delegator approach", "Scale: teams of agents"],
 ["Ch. 7 Evaluating agents", "Ch. 13 Human-in-the-loop; ch. 18 Guardrails and safety patterns; ch. 19 Evaluation and monitoring", "Ch. 2 Responsible AI; the testing chapters", "Ch. 8 Building trust; ch. 9 Managing safety and ethical considerations", "Design and scale: safe and responsible use"],
 ["Ch. 9 Multi-modal understanding; ch. 10 Code agents and code LLMs", "Ch. 11 Goal setting and monitoring; ch. 16 Resource-aware optimization", "Ch. 9 Building an AI assistant; the deployment and agent-harness chapters", "Ch. 10 Common use cases and applications; ch. 11 Conclusion and future outlook", "Scale: operating and creating value"],
]

CENTRAL = """The task: *find out why Highway 40 is slow and report it*. Instructions and task take 500 tokens. Each step adds about 300 tokens (the decision plus the tool result). Work through it with a pencil before reading the table.

| Time round | The model decides | The program runs | The model observes | Tokens read this time | Running total |
|---|---|---|---|---|---|
| 1 | look at the camera | get_camera(Highway 40) | stopped vehicle in lane 2 | 500 | 500 |
| 2 | check the incident log | get_incidents(Highway 40) | crash reported at 14:05 | 800 | 1,300 |
| 3 | read the speed sensor | get_sensor(Highway 40) | mean speed 18 km/h | 1,100 | 2,400 |
| 4 | enough evidence: report | none | none | 1,400 | 3,800 |

Check: total = n × S + a × n(n − 1)/2 = 4 × 500 + 300 × 6 = 3,800 tokens.

What to notice:

1. The model never ran anything. It wrote requests; the program ran them.
2. Each time round, the model reread everything, which is why the fourth reading (1,400) is nearly three times the first (500).
3. The run stopped because the model judged the goal met. A harness would also stop it at a step limit.
4. If each step were right 95% of the time, the chance that all four were right is 0.95⁴ = 81%. For ten steps it would be 60%.

Now cover the table and rebuild it for a run of five steps with 600 tokens of instructions and 250 added per step. (Answer: readings 600, 850, 1,100, 1,350, 1,600; total 5,500.)
"""
