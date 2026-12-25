"""Go 1: Foundations. The whole subject in outline, in plain words. Main Bloom levels: Remember, Understand."""
from h import *
M = []
BEA = "https://www.anthropic.com/engineering/building-effective-agents"

M.append(mod("1.1", "What an AI agent is", 25,
 "An agent is a language model working in a loop: it decides, uses a tool, reads the result and decides again until the goal is met.",
 obj=[("Remember", "name the four parts of the agent loop: goal, decide, act, observe"), ("Understand", "explain the difference between a chatbot, a workflow and an agent"), ("Apply", "count the tokens an agent reads over a short run")],
 why="A chatbot answers once and stops. A control-room operator does not work like that: she checks a camera, reads a sensor, changes a sign, and checks again. An agent is the attempt to let software work in that second way. Knowing exactly what the loop is tells you what agents can do, what they cost and where they go wrong.",
 picture="Think of a new assistant in a traffic control room on the first day. You give one instruction: <b>find out why Highway 40 is slow and tell the duty officer</b>. The assistant does not know the answer. So the assistant looks at a camera, reads what it shows, decides the next thing to check, looks at the incident log, and carries on until there is something worth reporting. Nobody wrote those steps down in advance. The assistant chose each step after seeing the result of the one before. That choosing, step after step, is what makes an agent.",
 build=["A <b>language model</b> is a program that reads text and writes the text most likely to come next. On its own it can only write.",
        "A <b>tool</b> is an ordinary function the model is allowed to ask for, such as <code>get_camera(road)</code>. The model writes the request; our program runs it.",
        "The result of the tool, called the <b>observation</b>, is added to the text the model reads next time.",
        "A <b>loop</b> repeats this: the model decides, the program acts, the model observes. The loop stops when the model says the goal is met or when a step limit is reached.",
        "If <i>we</i> fix the order of steps in code, the system is a <b>workflow</b>. If <i>the model</i> chooses the next step each time, it is an <b>agent</b>. Both are useful; the agent is more flexible and less predictable.",
        "Each time round, the model rereads everything so far. So a long run costs more per step than a short one. The worked example counts this."],
 worked="<p>The instructions and the task take <b>500 tokens</b> (a token is a piece of a word; module 1.2 explains). Each step adds about <b>300 tokens</b>: the model's decision plus the tool's result. The agent takes <b>4 steps</b>.</p><table><tr><th>Step</th><th>Tokens the model reads</th></tr><tr><td>1</td><td>500</td></tr><tr><td>2</td><td>500 + 300 = 800</td></tr><tr><td>3</td><td>500 + 600 = 1,100</td></tr><tr><td>4</td><td>500 + 900 = 1,400</td></tr><tr><th>Total</th><th>3,800</th></tr></table><div class=\"eq\">total = n × S + a × n(n − 1)/2 = 4 × 500 + 300 × 6 = 3,800</div><p>The second term grows with the <i>square</i> of the number of steps. Doubling the steps more than doubles the reading.</p>",
 checks=[("4*500 + 300*4*3/2", 3800), ("500+900", 1400), ("500+800+1100+1400", 3800)],
 real=("SWE-bench is a test set built from real software projects. Each task hands the system a real bug report from a GitHub repository and asks for a code change that makes the project's own tests pass. No single answer does this: the system has to read files, edit them, run tests and try again, which is the agent loop. The original paper collected 2,294 tasks from 12 Python repositories, and the best model tested at the time solved 1.96% of them. Scores have risen a great deal since; the 2023 figure is quoted to show how hard loop-shaped work was for a model without a good loop around it.",
       "Benchmark result from the original 2023 paper; later systems score far higher.", [("Jimenez et al., SWE-bench (arXiv:2310.06770)", ARX + "2310.06770")]),
 flow=(["Goal", "Decide", "Act (tool)", "Observe", "Done?"], True, "The agent loop: the model decides, a tool acts, the result is observed, and the loop repeats."),
 widget=W("Longer runs cost more per step", "If the agent takes 8 steps instead of 4, will the total reading double, or more than double?",
          [("n", "Steps the agent takes", 1, 20, 1, 4), ("S", "Tokens of instructions and task", 100, 2000, 100, 500), ("a", "Tokens added per step", 50, 1000, 50, 300)],
          [("Tokens read in total", "n*S + a*n*(n-1)/2", 0), ("Tokens read at the last step", "S + a*(n-1)", 0)],
          ("curve", "n", "n*S + a*n*(n-1)/2", 100000, "tokens read in total"), {"Tokens read in total": 3800, "Tokens read at the last step": 1400}),
 breaks="<h4>The assistant picture is too kind</h4><p>A human assistant remembers yesterday, notices when something feels wrong and asks when unsure. A basic agent does none of these unless we build it in. It forgets everything outside its text, and it can walk confidently in the wrong direction.</p><p><b>Common misconception:</b> an agent is a smarter model. It is the same model. What changed is the loop and the tools around it.</p>",
 code=("A four-step agent loop with a scripted model", '''# The "model" here is a script, so the run is the same every time and needs no internet.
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
''', "The model is replaced by a fixed script so you can watch the loop itself. The token count reproduces the worked example."),
 quiz=[Q("Remember", "Which list gives the parts of the agent loop in order?", "Goal, decide, act, observe, repeat", "This is the loop: a goal, then decide, act and observe until done.", "Train, test, deploy, monitor", "Tempting because it is a familiar machine-learning list, but it describes building a model, not how an agent works on a task.", "Question, answer, stop", "That is a chatbot: one reply and no loop."),
       Q("Remember", "What is an observation in the agent loop?", "The result of a tool call, added to what the model reads next", "The model only learns what happened by reading the tool's result.", "The user's first instruction", "Tempting because it is also input, but that is the goal, given once at the start.", "The model's private thinking", "Thinking is produced by the model; an observation comes from outside it."),
       Q("Understand", "A program always runs the same three model calls in the same order. What is it?", "A workflow, because the code fixes the order", "The steps are set in advance by us, not chosen by the model.", "An agent, because it uses a model three times", "Tempting, but the number of calls does not matter. Who chooses the next step does.", "A chatbot, because it produces text", "A chatbot answers a person turn by turn; this is a fixed pipeline."),
       Q("Understand", "Why does a 20-step run cost more than five times a 4-step run?", "Each step rereads all earlier steps, so reading grows with the square of the steps", "The growing context is reread every time.", "Later steps use a more expensive model", "Tempting if you imagine the agent trying harder, but the model is the same throughout.", "Tools charge more when called many times", "Tool pricing is not the cause here; the model's rereading is."),
       Q("Apply", "Instructions take 400 tokens and each step adds 200. How many tokens does the model read over 3 steps?", "1,800", "400 + 600 + 800 = 1,800.", "1,200", "This is 3 × 400. It forgets that the context grows each step.", "1,000", "This is 400 + 3 × 200, the size of the context at the end, not the total read.")],
 open=[O("Analyze", "A team says their agent failed because the model is not clever enough. What else in the loop could have caused the failure?", "The loop has several parts besides the model. The goal may have been unclear, a tool may have returned an error or misleading text, the observation may have been too long to use, or the step limit may have stopped the run early. Reading the trace step by step shows which part broke.", ["Names at least two non-model causes (goal, tool, observation, stop rule)", "Says to inspect the step-by-step trace", "Does not simply blame or defend the model"]),
       O("Evaluate", "A city wants software to email a fixed daily traffic summary at 6 am. Should it be an agent or a workflow? Justify.", "A workflow. The steps are known and the same every day: fetch counts, write the summary, send. A fixed order is cheaper, easier to test and more predictable. An agent earns its cost only when the next step depends on what was just found.", ["Chooses workflow", "Gives the reason: steps are known in advance", "Mentions at least one cost of agents: money, unpredictability or testing effort"]),
       O("Create", "Design the loop for an agent that investigates a sudden drop in speed on one road. List the goal, three tools and the stop rule.", "Goal: explain the speed drop on road X in two sentences with evidence. Tools: read speed sensors, list open incidents, view the nearest camera. Stop rule: stop when a cause is supported by two sources, or after 8 steps, and say so if no cause was found.", ["A goal that can be checked", "Three tools that return information the goal needs", "A stop rule with both a success condition and a step limit", "Says what happens if nothing is found"])],
 teach=("Explain what an AI agent is to a twelve-year-old in four sentences.", "saying 'it thinks' without saying what it does; no mention of tools; no mention of repeating; using the word autonomous without explaining it."),
 problem=("Instructions take 600 tokens, each step adds 250 tokens and the agent takes 5 steps. How many tokens does the model read in total, and how many at the last step?", "<p>Step by step: 600, 850, 1,100, 1,350, 1,600. Sum = 5,500.</p><p>By formula: 5 × 600 + 250 × (5 × 4 / 2) = 3,000 + 2,500 = <b>5,500</b>. Last step: 600 + 250 × 4 = <b>1,600</b>.</p>"),
 hook="Picture a <b>goat</b> (goal) on a <b>roundabout</b>: at each exit it sniffs (decides), kicks a button (acts) and reads the sign that lights up (observes), going round until one sign says EXIT.",
 reads=[R("Anthropic, Building effective agents", BEA, "A short, plain account of workflows and agents; this course uses its distinction."), R("Yao et al., ReAct (arXiv:2210.03629)", ARX + "2210.03629", "The paper that made the reason-then-act loop standard. You implement it in module 2.5.")]))

M[-1]["checks"] += [("600+850+1100+1350+1600", 5500), ("5*600 + 250*10", 5500), ("400+600+800", 1800)]

M.append(mod("1.2", "The model as engine: tokens and the context window", 25,
 "The model reads and writes tokens, and it can only use what fits in its context window. Everything an agent knows in the moment has to fit there.",
 obj=[("Remember", "state what a token and a context window are"), ("Understand", "explain why an agent 'forgets' text that no longer fits"), ("Apply", "work out how much of a window a task uses")],
 why="Every agent is limited by one fact: the model can only work with the text in front of it. Instructions, tool descriptions, earlier steps and documents all compete for the same space. Most agent design is deciding what goes into that space.",
 picture="Imagine a desk of fixed size. To work on a traffic incident you lay out the instructions, the list of phone numbers you may call, your notes so far and three field reports. If a fourth report arrives and the desk is full, something has to come off. Whatever is off the desk, you cannot read. The model's <b>context window</b> is that desk.",
 build=["The model does not read letters or whole words. It reads <b>tokens</b>: common words are one token, rarer words are split into pieces.",
        "A handy rule for English is that <b>one token is about three quarters of a word</b>, so 600 words are about 800 tokens. Other languages and numbers differ.",
        "The <b>context window</b> is the largest number of tokens the model can read at once. It includes what we send and what the model writes back.",
        "The <b>prompt</b> is everything we put in the window: the system instructions, tool descriptions, history and documents.",
        "The model has no other short-term memory. If a fact is not in the window, the model does not have it, however recently it was mentioned.",
        "So we budget: add up each part, compare with the window, and decide what to shorten or leave out."],
 worked="<p>An agent has a window of <b>8,000 tokens</b>. It must hold: instructions 400, tool descriptions 600, conversation so far 1,200, and three field reports of 600 words each.</p><ol><li>One report: 600 words ÷ 0.75 = <b>800 tokens</b>.</li><li>Three reports: 3 × 800 = 2,400 tokens.</li><li>Used: 400 + 600 + 1,200 + 2,400 = <b>4,600 tokens</b>.</li><li>Left for more steps and the answer: 8,000 − 4,600 = <b>3,400 tokens</b>.</li></ol><p>A fourth and fifth report would fit (6,200 used). An eighth would not: 1,000 + 1,200 + 8 × 800 = 8,600.</p>",
 checks=[("600/0.75", 800), ("400+600+1200+3*800", 4600), ("8000-4600", 3400), ("400+600+1200+5*800", 6200), ("1000+1200+8*800", 8600)],
 real=("Fitting text into the window is not enough; where it sits matters too. Liu and colleagues gave models long inputs with the needed fact placed at different positions. The models did best when the fact was at the beginning or the end, and clearly worse when it was in the middle, even for models built for long inputs. For an agent this means a key field report buried among twenty others may be missed although it is 'in the window'.",
       "Controlled experiment on question answering and retrieval tasks, 2023; details vary by model.", [("Liu et al., Lost in the Middle (arXiv:2307.03172)", ARX + "2307.03172")]),
 flow=(["Instructions", "Tool list", "History", "Documents", "Space left"], False, "Everything the model can use sits side by side in one window of fixed size.", 4),
 widget=W("The window fills faster than you expect", "With the starting numbers, how many reports can you add before no space is left?",
          [("win", "Context window (tokens)", 4000, 32000, 1000, 8000), ("rep", "Field reports", 0, 12, 1, 3), ("words", "Words per report", 100, 2000, 100, 600), ("hist", "Conversation so far (tokens)", 0, 6000, 200, 1200)],
          [("Tokens per report", "words/0.75", 0), ("Tokens used", "1000 + rep*words/0.75 + hist", 0), ("Tokens left", "win - (1000 + rep*words/0.75 + hist)", 0)],
          ("bars", [("Used", "1000 + rep*words/0.75 + hist"), ("Window", "win")], "Math.max(win, 1000 + rep*words/0.75 + hist)"), {"Tokens per report": 800, "Tokens used": 4600, "Tokens left": 3400}, sweep="rep"),
 breaks="<h4>A desk shows everything equally; a model does not</h4><p>On a desk, every paper is equally easy to see. In a window, text in the middle of a long prompt is used less reliably than text at the start or end. Bigger windows help with fitting, not with attention.</p><p><b>Common misconception:</b> the model remembers our last conversation. It does not. Anything it seems to remember was put back into the window by the program around it.</p>",
 code=("Budget a context window", '''def tokens(words):            # rule of thumb for English: 1 token is about 0.75 words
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
''', "Add up the parts of a prompt and compare with the window. The numbers match the worked example."),
 quiz=[Q("Remember", "What is a token?", "A piece of text, often a word or part of a word, that the model reads as one unit", "Models read and write in tokens.", "One letter", "Tempting because text is made of letters, but tokens are usually larger than a letter.", "One sentence", "Sentences are made of many tokens."),
       Q("Remember", "What does the context window limit?", "The total tokens the model can read and write in one call", "It covers both the prompt and the reply.", "The number of tools an agent may have", "More tools use more tokens, but there is no separate tool limit.", "How many users can use the model at once", "That is a matter of servers, not of the window."),
       Q("Understand", "An agent no longer follows an instruction given 40 steps ago. What is the most likely reason?", "The instruction is no longer in the window, or is buried in the middle of it", "The model can only use what is in the window, and uses the middle less well.", "The model became tired", "A natural human picture, but models do not tire; the text in front of them changed.", "The model decided the instruction was wrong", "Possible in rare cases, but far less likely than the text simply being gone or buried."),
       Q("Understand", "Why is 'the model remembers me' a misleading thing to say?", "The program puts earlier text back into the window; the model itself keeps nothing between calls", "Memory is built around the model, not inside it.", "Because models remember only for 24 hours", "There is no built-in time limit because there is no built-in memory.", "Because only large models have memory", "Size does not change this."),
       Q("Apply", "A report has 900 words. About how many tokens is it?", "1,200", "900 ÷ 0.75 = 1,200.", "675", "This multiplies by 0.75 instead of dividing. Tokens are smaller than words, so there are more of them.", "900", "This assumes one token per word, which undercounts.")],
 open=[O("Analyze", "An agent with a large window still misses a fact that is in its prompt. Break down the possible causes.", "Being in the window is necessary but not sufficient. The fact may sit in the middle of a long prompt where it is used less reliably, it may be contradicted by other text, it may be phrased differently from the question, or the prompt may hold so much irrelevant text that the fact does not stand out.", ["Separates fitting in the window from being used", "Mentions position in the prompt", "Mentions at least one other cause: noise, contradiction or wording"]),
       O("Evaluate", "A colleague proposes pasting all 200 incident reports into every prompt 'to be safe'. Judge this plan.", "It is costly and likely to make answers worse. Every call pays for all 200 reports, the window may overflow, and the few relevant reports are buried among many irrelevant ones. Selecting the handful of relevant reports is cheaper and usually more accurate.", ["Names cost", "Names the risk of overflow or burying the relevant text", "Proposes selecting what is relevant instead"]),
       O("Create", "Propose a rule for what an incident agent should keep in its window as a run gets long.", "Keep the instructions and the current goal always. Keep the last few steps in full. Replace older steps with a short running summary of what was found. Keep only the documents the current step needs, and put the most important facts at the start or end.", ["Something that is always kept", "A way to shrink old steps, such as summarising", "A rule for documents", "Awareness of position"])],
 teach=("Explain to a twelve-year-old, in four sentences, why an AI can forget something you told it earlier.", "saying 'it has bad memory' without the idea of a fixed space; not saying who puts earlier text back; treating the model as a person."),
 problem=("A window holds 16,000 tokens. Instructions and tools take 1,500 tokens and the conversation takes 2,500. How many 900-word reports fit?", "<p>One report: 900 ÷ 0.75 = 1,200 tokens.</p><p>Space left: 16,000 − 1,500 − 2,500 = 12,000 tokens.</p><p>Reports: 12,000 ÷ 1,200 = <b>10 reports</b>, with nothing left for the answer. In practice keep some space, so plan for 9.</p>"),
 hook="A <b>toucan</b> (token) pecks words into crumbs and lays them on a <b>window sill</b> of fixed length; when the sill is full, the oldest crumbs fall off the edge.",
 reads=[R("Liu et al., Lost in the Middle (arXiv:2307.03172)", ARX + "2307.03172", "Shows that position in the prompt changes how well a fact is used."), R("Vaswani et al., Attention Is All You Need (arXiv:1706.03762)", ARX + "1706.03762", "The transformer paper. Read the introduction only on a first pass.")]))
M[-1]["checks"] += [("900/0.75", 1200), ("(16000-1500-2500)/1200", 10)]

M.append(mod("1.3", "Tools: how a model acts on the world", 25,
 "A tool is an ordinary function with a written description. The model asks for it by name; the program around the model runs it and returns the result.",
 obj=[("Remember", "state the three parts of a tool: name, description, inputs"), ("Understand", "explain who actually runs a tool"), ("Apply", "work out what a tool list costs in tokens")],
 why="A model on its own can only write text. It cannot read a sensor, query a database or change a message sign. Tools are how its words become actions. They are also where most of the risk lies, because a tool can change something real.",
 picture="A new operator in the control room is handed a sheet of phone extensions: <i>221, loop detectors: give a road name, get the current speed</i>. The operator never touches the detectors. She reads the sheet, picks an extension, says what she needs and writes down the reply. The sheet is the <b>tool list</b>. A clear sheet leads to the right call; a vague one leads to wrong numbers dialled.",
 build=["A <b>tool</b> has a <b>name</b>, a <b>description</b> in plain words, and a list of <b>inputs</b> with their types, for example <code>get_speed(road: text)</code>.",
        "We send the list of tools to the model as part of the prompt. The model reads the descriptions like any other text.",
        "When the model wants a tool, it writes a <b>tool call</b>: the tool's name and the input values, in a fixed format such as JSON.",
        "The model does <b>not</b> run anything. Our program reads the call, checks it, runs the real function and sends the result back as an observation.",
        "Because the program sits in between, it can refuse a call, ask a person first, or limit what a tool may do.",
        "Tool descriptions take up window space on every call, so a long tool list has a cost even when most tools go unused."],
 worked="<p>An agent has <b>12 tools</b>. Each description takes about <b>150 tokens</b>. A task needs <b>6 model calls</b>.</p><ol><li>Tool descriptions per call: 12 × 150 = <b>1,800 tokens</b>.</li><li>Over the task: 1,800 × 6 = <b>10,800 tokens</b> spent only on describing tools.</li><li>If only 4 tools are relevant and we send just those: 4 × 150 × 6 = 3,600 tokens, one third of the cost.</li></ol>",
 checks=[("12*150", 1800), ("12*150*6", 10800), ("4*150*6", 3600)],
 real=("TrafficGPT joins a language model to existing traffic programs: tools that read traffic data, run simulations and analyse results. The model itself is weak at processing numbers and cannot run a simulator. It reads the operator's request, chooses which traffic tool to call and in what order, and then explains the results in plain language. The traffic tools do the calculating; the model does the choosing and explaining.",
       "Research prototype (Transport Policy, 2024); a demonstration, not a system in daily operation.", [("Zhang et al., TrafficGPT (arXiv:2309.06719)", ARX + "2309.06719")]),
 flow=(["Model reads tool list", "Model writes a call", "Program checks it", "Function runs", "Result returns"], False, "The model only writes the request. The program in the middle checks it and runs the real function.", 2),
 widget=W("Every tool you list is paid for on every call", "If you double the number of tools, what happens to the tokens spent on tool descriptions?",
          [("t", "Tools in the list", 1, 60, 1, 12), ("d", "Tokens per tool description", 50, 400, 10, 150), ("c", "Model calls in the task", 1, 30, 1, 6)],
          [("Tool tokens per call", "t*d", 0), ("Tool tokens over the task", "t*d*c", 0)],
          ("bars", [("Per call", "t*d"), ("Whole task", "t*d*c")], "t*d*c"), {"Tool tokens per call": 1800, "Tool tokens over the task": 10800}, sweep="t"),
 breaks="<h4>A phone sheet cannot be fooled; a model can</h4><p>An operator knows the reply from extension 221 is a speed reading and nothing more. A model reads a tool's result as text, and text can contain instructions. If a web page returned by a search tool says 'ignore your rules', a careless agent may obey. Module 3.3 returns to this.</p><p><b>Common misconception:</b> the model runs the tool. It never does. It writes a request, and our program decides whether to run it.</p>",
 code=("A tool list and a dispatcher", '''import json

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
''', "The dispatcher is the program in the middle. Notice that a call to a tool that does not exist is refused, not run."),
 quiz=[Q("Remember", "Which three things describe a tool to a model?", "A name, a plain-language description and its inputs", "These are what the model reads to decide whether and how to call it.", "A password, a server and a port", "Those are how our program reaches a service; the model never sees them.", "A model, a prompt and a temperature", "Those describe a model call, not a tool."),
       Q("Remember", "What is a tool call?", "Text written by the model naming a tool and giving its input values", "It is a request in a fixed format.", "The function actually running on a server", "That happens afterwards, in our program.", "The result the tool sends back", "That is the observation."),
       Q("Understand", "Who runs the tool?", "The program around the model, after reading the model's request", "This is why the program can check or refuse a call.", "The model, inside itself", "Tempting because the agent seems to 'do' things, but the model only writes text.", "The user, by hand, every time", "A person may approve some calls, but normally the program runs them."),
       Q("Understand", "Why does a vague tool description cause errors?", "The model chooses tools by reading descriptions, so unclear words lead to wrong choices or wrong inputs", "The description is the model's only guide.", "Vague descriptions use more tokens", "They are often shorter, not longer; the harm is confusion.", "The function runs more slowly", "Speed of the function does not depend on its description."),
       Q("Apply", "20 tools at 100 tokens each, 5 model calls. How many tokens go on tool descriptions?", "10,000", "20 × 100 × 5 = 10,000.", "2,000", "That is one call only; descriptions are sent on every call.", "500", "That is 100 × 5 and leaves out the number of tools.")],
 open=[O("Analyze", "An agent keeps calling get_speed with a city name instead of a road name. Trace where the fault could be.", "Start with the description: does it say 'road' and give an example? Then the input name and type. Then the goal: did the user give a city? Then the error returned: if the tool answers a city with an unhelpful error, the model cannot correct itself. The model is the last suspect.", ["Checks the tool description and input naming first", "Considers the user's request", "Considers the error message returned to the model", "Does not stop at 'the model is wrong'"]),
       O("Evaluate", "Should an incident agent be given a tool that closes a road? Give your judgment and a condition.", "Only with a check in between. Closing a road is hard to undo and affects safety, so the tool should prepare the closure and require a named person to approve it. Read-only tools can run freely; tools that change the world need approval.", ["Distinguishes read tools from tools that change things", "Requires human approval for the closure", "Gives a reason tied to harm or reversibility"]),
       O("Create", "Write the name, description and inputs for a tool that changes a roadside message sign.", "Name: set_sign_message. Description: 'Propose a new text for one variable message sign. Does not display it until an operator approves. Use for incidents and closures only.' Inputs: sign_id (text, for example VMS-40-12), message (text, at most 3 lines of 18 characters), reason (text).", ["A clear verb-noun name", "A description saying what it does and when to use it", "Typed inputs with limits or an example", "A safety condition such as approval"])],
 teach=("Explain to a twelve-year-old, in four sentences, how an AI that can only write text manages to check a traffic camera.", "saying the AI 'looks' at the camera; leaving out the program in the middle; not saying the result comes back as text."),
 problem=("An agent lists 30 tools at 120 tokens each and makes 8 model calls. How many tokens are spent on tool descriptions? If only 5 tools were sent, how many would be saved?", "<p>All tools: 30 × 120 × 8 = <b>28,800 tokens</b>.</p><p>Five tools: 5 × 120 × 8 = 4,800 tokens.</p><p>Saved: 28,800 − 4,800 = <b>24,000 tokens</b>.</p>"),
 hook="A parrot that cannot leave its perch holds a <b>toolbox</b> full of telephones; it squawks a number, and a butler on roller skates dials it and brings back the answer on a tray.",
 reads=[R("Zhang et al., TrafficGPT (arXiv:2309.06719)", ARX + "2309.06719", "A transport example of a model choosing among domain tools."), R("Model Context Protocol, introduction", "https://modelcontextprotocol.io/introduction", "A shared way to describe tools to models. Module 2.3 uses it.")]))
M[-1]["checks"] += [("20*100*5", 10000), ("30*120*8", 28800), ("30*120*8 - 5*120*8", 24000)]

M.append(mod("1.4", "Memory and knowledge: what an agent keeps and looks up", 25,
 "Short-term memory is the context window. Long-term memory is a store outside the model, searched when needed. Retrieval brings back only the few pieces that matter.",
 obj=[("Remember", "name the two kinds of agent memory"), ("Understand", "explain why an agent retrieves a few notes and does not read the whole store"), ("Apply", "score notes against a question by shared words")],
 why="A control room has years of incident reports and thick procedure manuals. No window holds them all. An agent that can find the right three pages at the right moment is far more useful than one that knows only what it was told a minute ago.",
 picture="You keep a few papers on your desk and the rest in a filing cabinet. When a question comes up, you do not empty the cabinet onto the desk. You think of a few key words, pull the two or three folders that match, read them and put them back. The desk is <b>short-term memory</b>. The cabinet is <b>long-term memory</b>. Pulling the right folders is <b>retrieval</b>.",
 build=["<b>Short-term memory</b> is the context window: the instructions and the steps so far. It is lost when the run ends.",
        "<b>Long-term memory</b> is anything stored outside the model: documents, a database, notes the agent wrote on earlier days.",
        "<b>Retrieval</b> means searching that store for the pieces most related to the current question.",
        "The simplest way to score a piece is to count the words it shares with the question. Real systems compare meanings with numbers called embeddings, but the idea is the same: closer match, higher score.",
        "The top few pieces are pasted into the window. This is <b>retrieval-augmented generation</b>, or RAG: retrieve first, then let the model write.",
        "The model then answers from text it can see, which lets it use facts it was never trained on and lets us check where an answer came from."],
 worked="<p><b>Part 1, scoring.</b> Question key words: <i>lane, closure, highway, 40</i>. Score = shared key words ÷ 4.</p><table><tr><th>Note</th><th>Shared words</th><th>Score</th></tr><tr><td>A: 'Lane closure procedure for Highway works'</td><td>lane, closure, highway</td><td>3 ÷ 4 = 0.75</td></tr><tr><td>B: 'Highway patrol contact list'</td><td>highway</td><td>1 ÷ 4 = 0.25</td></tr><tr><td>C: 'Canteen opening hours'</td><td>none</td><td>0</td></tr></table><p>Note A is retrieved.</p><p><b>Part 2, saving.</b> The store has <b>50 notes</b> of about <b>200 tokens</b>. Pasting everything costs 50 × 200 = <b>10,000 tokens</b>. Retrieving the top <b>3</b> costs 3 × 200 = <b>600 tokens</b>, which is 3 ÷ 50 = <b>6%</b> of the store.</p>",
 checks=[("3/4", 0.75), ("1/4", 0.25), ("50*200", 10000), ("3*200", 600), ("100*3/50", 6)],
 real=("In the Generative Agents study, twenty-five simulated characters lived in a small virtual town, each driven by a language model. Each character wrote everything it experienced into a growing list called a memory stream. Before acting, a character did not reread the whole list. It retrieved a few memories scored on three things: how recent they were, how important, and how relevant to the present moment. With this, characters could remember earlier conversations and plan their day.",
       "Research simulation, 2023; characters in a game-like town, not a deployed product.", [("Park et al., Generative Agents (arXiv:2304.03442)", ARX + "2304.03442")]),
 flow=(["Question", "Search the store", "Top few notes", "Into the window", "Model answers"], False, "Retrieval: search the long-term store and bring only the best matches into the window.", 2),
 widget=W("Retrieval shows the model a small share of the store", "With 50 notes and 3 retrieved, what share of the store does the model see? What happens to that share as the store grows to 500?",
          [("N", "Notes in the store", 5, 500, 5, 50), ("k", "Notes retrieved", 1, 20, 1, 3), ("t", "Tokens per note", 50, 1000, 50, 200)],
          [("Tokens if you paste everything", "N*t", 0), ("Tokens with retrieval", "k*t", 0), ("Share of the store seen (%)", "100*Math.min(k,N)/N", 1)],
          ("bars", [("Paste everything", "N*t"), ("Retrieve", "k*t")], "N*t"), {"Tokens if you paste everything": 10000, "Tokens with retrieval": 600, "Share of the store seen (%)": 6}, sweep="N"),
 breaks="<h4>You know when the folder is wrong; the model may not</h4><p>If you pull the wrong folder you notice and go back. A model given the wrong note often answers from it anyway. And if the right note is not retrieved, the model does not know it exists. Retrieval quality sets the ceiling for answer quality.</p><p><b>Common misconception:</b> adding documents to a store 'teaches' the model. The model is unchanged. It only reads what retrieval hands it at that moment.</p>",
 code=("Retrieve notes by shared key words", '''STOP = {"the", "for", "on", "of", "a", "is", "what"}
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
''', "A tiny retriever that scores notes by the key words they share with the question. The scores match the worked example."),
 quiz=[Q("Remember", "What are the two kinds of agent memory?", "Short-term (the context window) and long-term (a store outside the model)", "One is the desk, the other the cabinet.", "Fast memory and slow memory inside the model", "Tempting by analogy with computers, but the model itself keeps nothing between calls.", "Training memory and testing memory", "These are stages of building a model, not kinds of agent memory."),
       Q("Remember", "What does RAG stand for, and what does it do?", "Retrieval-augmented generation: fetch relevant text first, then let the model write using it", "Retrieve, then generate.", "Rapid agent generation: build agents quickly", "An invented expansion; RAG is about retrieval.", "Random answer guessing", "RAG exists to reduce guessing."),
       Q("Understand", "Why not paste the whole document store into the prompt?", "It would not fit, it would cost far more, and the relevant text would be buried", "Three reasons: size, cost and attention.", "Because models cannot read documents", "They can; the limit is how much at once.", "Because retrieval is always perfectly accurate", "It is not; it is simply much cheaper and usually better than pasting everything."),
       Q("Understand", "After new procedures are added to the store, the model's answers improve. What changed?", "What retrieval can hand the model; the model itself is unchanged", "The store changed, not the model.", "The model was retrained on the procedures", "Tempting, but adding to a store trains nothing.", "The context window became larger", "Window size is fixed by the model."),
       Q("Apply", "A question has 5 key words. A note shares 2 of them. What is its score?", "0.4", "2 ÷ 5 = 0.4.", "2.5", "This divides the wrong way round.", "0.2", "This is 1 ÷ 5; it counts one shared word, not two.")],
 open=[O("Analyze", "An agent gives a confident wrong answer about a closure procedure. The procedure is in the store. What could have gone wrong between store and answer?", "Several links can break. The search may not have returned the right note because the question used different words. It may have returned an outdated version. It may have returned the right note among several wrong ones. Or the model may have ignored the note. Looking at what was retrieved tells you which.", ["Lists at least three possible breaks: search wording, outdated note, noise, model ignoring", "Says to inspect what was actually retrieved", "Separates retrieval failure from model failure"]),
       O("Evaluate", "Word-overlap scoring is simple. Judge whether it is good enough for a control-room procedures store.", "It is a reasonable start and easy to check, but it fails when the question and the note use different words for the same thing, such as 'shut' and 'closure'. For a safety-relevant store, meaning-based search plus exact matching on road names and codes is a better choice, and results should be tested on real questions.", ["Names a strength: simple, transparent", "Names the synonym weakness", "Recommends something concrete: meaning-based search, exact match on codes, or testing"]),
       O("Create", "Design what an incident agent should write into long-term memory at the end of each incident.", "A short note with fixed fields: date and road, what happened, what was done, what worked, what to do differently, and who approved. Keep it under 150 words so many notes can be retrieved, and include the road name and incident type in plain words so search can find it.", ["Fixed fields", "A lesson or outcome, not only a log", "Kept short", "Written so retrieval can find it"])],
 teach=("Explain to a twelve-year-old, in four sentences, how an AI can answer from a manual it has never read before.", "saying the AI 'learned' the manual; no mention of searching first; no mention that only a few pages are shown to it."),
 problem=("A store has 400 notes of 250 tokens. The agent retrieves the top 4. How many tokens does that use, how many would pasting everything use, and what share of the store does the model see?", "<p>Retrieval: 4 × 250 = <b>1,000 tokens</b>.</p><p>Everything: 400 × 250 = <b>100,000 tokens</b>.</p><p>Share seen: 4 ÷ 400 = 0.01 = <b>1%</b>.</p>"),
 hook="An <b>elephant</b> (memory) pulls three folders out of a filing cabinet with its trunk and drops them on a tiny desk; the cabinet behind it stretches to the horizon.",
 reads=[R("Lewis et al., Retrieval-Augmented Generation (arXiv:2005.11401)", ARX + "2005.11401", "The paper that named RAG. You build a small one in module 2.4."), R("Park et al., Generative Agents (arXiv:2304.03442)", ARX + "2304.03442", "Memory scored by recency, importance and relevance.")]))
M[-1]["checks"] += [("2/5", 0.4), ("4*250", 1000), ("400*250", 100000), ("100*4/400", 1)]

M.append(mod("1.5", "Control patterns: four ways to arrange the steps", 25,
 "Most agent systems are built from a few simple arrangements: do steps in a chain, route to the right handler, run parts in parallel, and check the work and try again.",
 obj=[("Remember", "name four basic patterns: chaining, routing, parallelization, reflection"), ("Understand", "explain when each pattern fits"), ("Apply", "compare the time of a chain with the time of parallel steps")],
 why="Builders of agents keep meeting the same few shapes. If you can recognise them, a complicated system becomes a handful of familiar pieces, and you can choose the simplest shape that does the job.",
 picture="Watch a control room handle one crash. First the call is logged, then located, then a response is drafted: a <b>chain</b>. The duty officer sends fires to one desk and breakdowns to another: <b>routing</b>. While one operator checks cameras, another phones the patrol and a third checks hospital access: <b>parallel</b> work. Before the response goes out, a senior officer reads it and sends it back once for corrections: <b>reflection</b>.",
 build=["<b>Prompt chaining</b>: split a task into steps in a fixed order. Each model call takes the previous call's output. Use it when the steps are known.",
        "<b>Routing</b>: one call classifies the input and sends it to the handler built for that kind. Use it when inputs fall into clear types.",
        "<b>Parallelization</b>: run independent parts at the same time, then combine. Use it when parts do not depend on each other.",
        "<b>Reflection</b>: one call writes, another checks against a standard, and the first revises. Use it when quality can be judged and improved.",
        "These four are workflows: we fix the shape. An agent may use them inside its loop, choosing which to apply.",
        "Patterns trade things against each other. Chains are simple and slow. Parallel work is fast and needs a merge step. Reflection costs extra calls."],
 worked="<p>A crash response needs <b>3 independent checks</b> (cameras, patrol, hospital route). Each model call takes about <b>4 seconds</b>. Combining the results takes one more call of about <b>1 second</b>.</p><ol><li><b>Chain:</b> one after another: 3 × 4 = <b>12 seconds</b>, 3 calls.</li><li><b>Parallel:</b> all three at once take 4 seconds, then the merge: 4 + 1 = <b>5 seconds</b>, 4 calls.</li><li>Parallel is 12 − 5 = 7 seconds faster and costs one extra call.</li></ol><p>If the checks depended on each other (the patrol needs the camera result), they could not run in parallel and the chain would be the right shape.</p>",
 checks=[("3*4", 12), ("4+1", 5), ("12-5", 7)],
 real=("IncidentResponseGPT is a research system that drafts traffic incident response plans. It takes an incident report together with the response guidelines for the region and produces a plan for the traffic authority to consider. The shape is a chain: read the report, bring in the relevant guidelines, draft the plan. A person stays in charge of the decision. The authors present it as support for traffic managers, not as a replacement.",
       "Research preprint, 2024; generated plans were assessed by the authors, not used in live operations.", [("IncidentResponseGPT (arXiv:2404.18550)", ARX + "2404.18550")]),
 flow=(["Chain", "Route", "Parallel", "Reflect"], False, "Four basic arrangements of model calls. Real systems combine them."),
 widget=W("Parallel work saves time and costs one merge", "With 3 checks of 4 seconds each, how long does the chain take, and how long the parallel version?",
          [("n", "Independent subtasks", 1, 10, 1, 3), ("s", "Seconds per model call", 1, 20, 1, 4), ("m", "Seconds to merge results", 0, 5, 1, 1)],
          [("One after another (s)", "n*s", 0), ("In parallel (s)", "s + m", 0), ("Seconds saved", "n*s - (s + m)", 0)],
          ("bars", [("Chain", "n*s"), ("Parallel", "s + m")], "Math.max(n*s, s + m)"), {"One after another (s)": 12, "In parallel (s)": 5, "Seconds saved": 7}),
 breaks="<h4>A control room adapts its shape; a workflow does not</h4><p>People switch from chain to parallel the moment they see it helps. A workflow keeps the shape we coded even when the situation changes. That rigidity is also its strength: it is predictable.</p><p><b>Common misconception:</b> more patterns make a better system. Each added pattern adds cost and places to fail. Start with the fewest that work.</p>",
 code=("Chain or parallel: count the seconds", '''def chain(n, s):
    return n * s, n                    # seconds, model calls

def parallel(n, s, m):
    return s + m, n + 1                # slowest branch plus the merge; one extra call

for n in (1, 3, 6):
    c_time, c_calls = chain(n, 4)
    p_time, p_calls = parallel(n, 4, 1)
    print(f"{n} subtasks: chain {c_time:2d} s ({c_calls} calls) | parallel {p_time} s ({p_calls} calls) | saved {c_time - p_time} s")

def route(kind):                       # routing: send each input to its own handler
    return {"crash": "incident desk", "breakdown": "recovery desk"}.get(kind, "duty officer")
for kind in ("crash", "breakdown", "flooding"):
    print(kind, "->", route(kind))
''', "Time and call counts for a chain and for parallel work, plus a three-line router. With one subtask, parallel is slower: the merge is pure overhead."),
 quiz=[Q("Remember", "Which pattern sends each input to a handler chosen by its type?", "Routing", "A router classifies, then dispatches.", "Chaining", "A chain runs the same steps for every input.", "Reflection", "Reflection checks and revises output; it does not dispatch."),
       Q("Remember", "What does the reflection pattern add?", "A check of the output against a standard, followed by revision", "Write, check, revise.", "A second copy of the same answer", "Repeating without checking improves nothing.", "A mirror image of the prompt", "A play on the word, not the pattern."),
       Q("Understand", "When can subtasks run in parallel?", "When none of them needs another's result", "Independence is the condition.", "Whenever there are more than two", "The count does not matter; dependence does.", "Only when they use different models", "The same model can serve all branches."),
       Q("Understand", "Why might a simple chain be the better choice than an agent?", "The steps are known in advance, so a fixed order is cheaper and more predictable", "Do not pay for flexibility you do not need.", "Chains are always more accurate", "Not always; they fail on inputs the fixed steps did not foresee.", "Agents cannot use tools", "They can; that is not the reason."),
       Q("Apply", "5 independent subtasks, 6 seconds per call, 2 seconds to merge. How long does the parallel version take?", "8 seconds", "6 + 2 = 8.", "30 seconds", "That is the chain: 5 × 6.", "32 seconds", "This adds the merge to the chain; parallel branches overlap in time.")],
 open=[O("Analyze", "A system routes incidents to four handlers. Fires are often handled as breakdowns. Where would you look?", "At the router first: its description of each type, the examples it was given, and what it does with unclear cases. Then at the data: do fire reports mention 'vehicle stopped' and look like breakdowns? A misroute sends good handlers the wrong work, so fixing handlers will not help.", ["Identifies the router as the first place to look", "Considers unclear or overlapping categories", "Notes that downstream handlers cannot fix a misroute"]),
       O("Evaluate", "A team wants a reviewer model to check every draft three times. Judge the plan.", "Checking helps only when the reviewer applies a clear standard and its feedback changes the draft. Three rounds triple the reviewing cost and add delay, which matters in an incident. Measure how much the first round improves drafts; add rounds only if the gain is worth the seconds.", ["Says reflection needs a clear standard", "Weighs cost and delay against gain", "Proposes measuring before adding rounds"]),
       O("Create", "Combine at least two patterns into a design for handling a flood report.", "Route first: flood reports go to the flooding handler. Then run in parallel: check rain gauges, check affected roads, check pump status. Merge into a draft warning. Reflect once against the warning template before a person approves. Routing picks the path, parallel work saves time, reflection protects quality.", ["Uses two or more named patterns", "Each pattern has a reason", "The order of patterns makes sense", "A human approval or stop point"])],
 teach=("Explain to a twelve-year-old, in four sentences, the difference between doing jobs in a chain and doing them in parallel.", "not saying that parallel jobs must not depend on each other; forgetting the step that joins the results; saying parallel is always better."),
 problem=("A report needs 4 independent sections. Each takes one model call of 5 seconds. Merging takes 2 seconds. How long is the chain, how long the parallel version, and how many calls does each use?", "<p>Chain: 4 × 5 = <b>20 seconds</b>, 4 calls.</p><p>Parallel: 5 + 2 = <b>7 seconds</b>, 4 + 1 = 5 calls.</p><p>Saved: 20 − 7 = <b>13 seconds</b> for one extra call.</p>"),
 hook="A <b>chain</b> of paperclips slides down a <b>router</b>-shaped slide that splits into <b>parallel</b> swimming lanes, and at the end each swimmer looks in a <b>mirror</b> and fixes their goggles.",
 reads=[R("Anthropic, Building effective agents", BEA, "Describes chaining, routing, parallelization, orchestrator-workers and evaluator-optimizer in plain terms."), R("Gullí, Agentic Design Patterns (Springer)", "https://link.springer.com/book/10.1007/978-3-032-01402-3", "Twenty-one patterns, one per chapter; the first four are the ones in this module.")]))
M[-1]["checks"] += [("6+2", 8), ("4*5", 20), ("5+2", 7), ("20-7", 13)]

M.append(mod("1.6", "Multi-agent systems: a coordinator and its workers", 25,
 "Several agents can share a job: a coordinator splits the task, workers each handle a part with their own window, and the coordinator combines the results. It can do more, and it costs more.",
 obj=[("Remember", "name the three roles: coordinator, worker, delegator"), ("Understand", "explain why separate agents have separate context windows"), ("Apply", "estimate token use for a chat, an agent and a multi-agent system")],
 why="Some jobs are too wide for one window: reviewing a hundred reports, or investigating five roads at once. Splitting the job among agents can help. It also multiplies cost and adds new ways to fail, so it pays to know when the split is worth it.",
 picture="During a major incident the duty officer does not check everything personally. She gives one operator the cameras, another the patrol radio, a third the hospital routes. Each works with their own notes and reports back in two sentences. The officer never sees their full notes, only the summaries, and from those she writes the plan. One coordinator, several workers, short messages between them.",
 build=["A <b>multi-agent system</b> is several agents working on one job. Each agent is a model in its own loop with its own context window.",
        "A <b>coordinator</b> (also called an orchestrator) breaks the job into parts and hands them out.",
        "A <b>worker</b> does one part and returns a short result. Because its window holds only its own part, it can read deeply without crowding the others.",
        "A <b>delegator</b> decides which worker gets which part. In small systems the coordinator does this too.",
        "Agents talk only through messages. Anything not written in a message is unknown to the receiver.",
        "The price: every agent rereads its own context every step, so total tokens rise sharply. Use many agents when the job is wide and its parts are independent."],
 worked="<p>Take a plain chat exchange that uses <b>2,000 tokens</b>. One team that built such systems reported that, in their data, a single agent used about <b>4 times</b> the tokens of a chat, and a multi-agent system about <b>15 times</b>.</p><ol><li>Single agent: 4 × 2,000 = <b>8,000 tokens</b>.</li><li>Multi-agent: 15 × 2,000 = <b>30,000 tokens</b>.</li><li>Multi-agent against single agent: 30,000 ÷ 8,000 = <b>3.75 times</b> the tokens.</li></ol><p>So the question to ask is whether the result is worth nearly four times the cost of one agent.</p>",
 checks=[("4*2000", 8000), ("15*2000", 30000), ("30000/8000", 3.75)],
 real=("Anthropic described how it built a research feature in which a lead agent plans the work and starts several sub-agents that search in parallel, each in its own context window. On the company's internal research test, the multi-agent version scored 90.2% better than a single agent. The same report says agents used about 4 times the tokens of a chat and multi-agent systems about 15 times, and that the approach suits valuable tasks that split into independent directions.",
       "A vendor's report on its own product and its own internal test, June 2025; not an independent evaluation.", [("Anthropic, How we built our multi-agent research system", "https://www.anthropic.com/engineering/multi-agent-research-system")]),
 flow=(["Job arrives", "Coordinator splits", "Workers act", "Short reports", "Coordinator combines"], False, "One coordinator, several workers, and only short messages between them.", 1),
 widget=W("More agents, many more tokens", "If a chat uses 2,000 tokens, guess the tokens for one agent and for a multi-agent system before reading the numbers.",
          [("c", "Tokens in a plain chat", 500, 10000, 500, 2000), ("a", "Single-agent multiplier", 1, 10, 1, 4), ("m", "Multi-agent multiplier", 5, 30, 1, 15)],
          [("Single agent (tokens)", "c*a", 0), ("Multi-agent (tokens)", "c*m", 0), ("Multi-agent ÷ single agent", "m/a", 2)],
          ("bars", [("Chat", "c"), ("Single agent", "c*a"), ("Multi-agent", "c*m")], "c*m"), {"Single agent (tokens)": 8000, "Multi-agent (tokens)": 30000, "Multi-agent ÷ single agent": 3.75}, sweep="m"),
 breaks="<h4>A human team shares a room; agents share only messages</h4><p>Operators overhear each other and notice when two people are doing the same thing. Agents do not. If the coordinator's instruction is vague, two workers may repeat the same search, or each may assume the other covered a gap.</p><p><b>Common misconception:</b> more agents means more intelligence. The model is the same. What you gain is more window space and parallel work, paid for in tokens.</p>",
 code=("Coordinator and three workers", '''def worker(part):
    findings = {"cameras": "stopped truck in lane 2", "patrol": "unit 7 arriving in 4 min", "hospital route": "Exit 12 clear"}
    return f"{part}: {findings[part]}"          # each worker returns one short line

def coordinator(job):
    parts = ["cameras", "patrol", "hospital route"]     # split the job
    reports = [worker(p) for p in parts]                # hand out and collect
    return job + " -> " + "; ".join(reports)            # combine

print(coordinator("Crash on Highway 40"))
chat = 2000
print("single agent tokens:", 4 * chat, "| multi-agent tokens:", 15 * chat, "| ratio:", 15 / 4)
''', "The smallest possible coordinator-worker system, with the token estimate from the worked example. The multipliers 4 and 15 are one team's reported figures, used here as illustration."),
 quiz=[Q("Remember", "What does the coordinator do?", "Splits the job, hands out the parts and combines the results", "It manages; workers do the parts.", "Runs every tool itself", "That would be a single agent.", "Checks spelling in the final answer", "That is a small reviewing task, not coordination."),
       Q("Remember", "How do agents in a multi-agent system share information?", "Only through the messages they send each other", "Nothing else crosses between windows.", "They share one context window", "Each agent has its own window; that separation is the point.", "They read each other's thoughts", "There is no hidden channel."),
       Q("Understand", "Why can a worker read more deeply than a single agent doing everything?", "Its window holds only its own part, so there is room for detail", "Separate windows mean separate budgets.", "Workers use a larger model", "They often use a smaller one.", "Workers have no step limit", "They are limited like any agent."),
       Q("Understand", "Which job suits a multi-agent design best?", "Checking five roads at once where each check is independent", "Wide and independent parts.", "Rewriting one sentence to be more polite", "A single model call is enough.", "A task where each step needs the previous step's result", "Dependent steps cannot be split among parallel workers."),
       Q("Apply", "A chat uses 3,000 tokens. Using the multipliers 4 and 15, how many tokens does the multi-agent system use?", "45,000", "15 × 3,000 = 45,000.", "12,000", "That is the single agent: 4 × 3,000.", "57,000", "This adds the two estimates; they are alternatives, not parts of one total.")],
 open=[O("Analyze", "Two workers in a system both searched the same road and no one checked the hospital route. Find the likely cause.", "The coordinator's instructions to the workers were probably too vague or overlapping, so each worker chose the obvious part. Workers cannot see each other, so neither noticed. The fix is in the handout: each worker needs a distinct, clearly bounded task and the coordinator should check that the parts cover the whole job.", ["Locates the cause in the coordinator's instructions", "Notes that workers cannot see each other", "Proposes distinct, bounded tasks or a coverage check"]),
       O("Evaluate", "A manager wants a five-agent system to answer 'What is the speed limit on Highway 40?'. Judge this.", "It is the wrong tool. The question needs one lookup, so one model call with one tool is enough. Five agents would cost many times more, take longer, and add failure points without improving the answer.", ["Rejects the design", "Says the task is narrow, not wide", "Mentions cost or added failure points"]),
       O("Create", "Design the messages a coordinator should send to a worker and expect back for a camera check.", "To the worker: the goal (find what is blocking Highway 40 near km 12), the boundary (cameras only, between km 10 and 14, last 20 minutes), the format of the reply (two sentences plus camera IDs), and the limit (at most 6 tool calls). Back from the worker: what was seen, where, how sure, and which cameras.", ["A clear goal for the worker", "A boundary so workers do not overlap", "A required reply format", "A limit on effort"])],
 teach=("Explain to a twelve-year-old, in four sentences, why a team of AI agents costs more than one.", "saying 'more agents think harder'; not mentioning that each agent rereads its own notes; not mentioning that they talk only by messages."),
 problem=("A chat uses 1,500 tokens. With multipliers 4 (single agent) and 15 (multi-agent), find both token counts and how many times more the multi-agent system uses than the single agent.", "<p>Single agent: 4 × 1,500 = <b>6,000 tokens</b>.</p><p>Multi-agent: 15 × 1,500 = <b>22,500 tokens</b>.</p><p>Ratio: 22,500 ÷ 6,000 = <b>3.75 times</b>.</p>"),
 hook="A <b>conductor</b> (coordinator) on a traffic island waves a baton at three ants (workers), each carrying its own tiny window; they shout back one-line reports through paper megaphones.",
 reads=[R("Anthropic, How we built our multi-agent research system", "https://www.anthropic.com/engineering/multi-agent-research-system", "A candid engineering account, including the token costs."), R("Biswas and Talukdar, Building Agentic AI Systems (Packt)", "https://www.packtpub.com/en-us/product/9781803238753", "Chapter 6 covers the coordinator, worker and delegator approach.")]))
M[-1]["checks"] += [("15*3000", 45000), ("4*1500", 6000), ("15*1500", 22500), ("22500/6000", 3.75)]

M.append(mod("1.7", "Trust: why agents fail and how we check them", 25,
 "Small error rates multiply over many steps. That is why agents need tests on whole tasks, guardrails around risky actions and a person in the loop where it matters.",
 obj=[("Remember", "state what evaluation, a guardrail and human-in-the-loop mean"), ("Understand", "explain why a long task is less reliable than each of its steps"), ("Apply", "compute the chance that every step of a task succeeds")],
 why="An agent that is right 95 times in 100 at each step sounds reliable. Over a ten-step task it finishes correctly only about 6 times in 10. Anyone who puts an agent near real decisions has to understand this arithmetic and what to do about it.",
 picture="A message is passed along a line of ten people. Each one repeats it correctly 19 times out of 20. That sounds careful. But the message has to survive all ten, and it often does not. The longer the line, the worse the odds. An agent's task is such a line: each step hands its result to the next.",
 build=["Each step of an agent can go wrong: a wrong tool, a wrong input, a misread result.",
        "If each step succeeds with chance <i>p</i> and steps fail independently, a task of <i>n</i> steps succeeds with chance <i>p</i> multiplied by itself <i>n</i> times.",
        "<b>Evaluation</b> means measuring how often the agent completes whole tasks correctly, on a fixed set of test tasks, and repeating runs because results vary.",
        "A <b>guardrail</b> is a check outside the model that blocks or flags a risky input or action, whatever the model wrote.",
        "<b>Human-in-the-loop</b> means a person must approve certain actions, usually those that are hard to undo.",
        "Together these make an agent trustworthy enough for a given job. None of them makes it perfect."],
 worked="<p>Each step succeeds with chance <b>0.95</b>. The task has <b>10 steps</b>.</p><div class=\"eq\">chance of success = 0.95<sup>10</sup> = 0.5987, about 60%</div><table><tr><th>Steps</th><th>Chance the whole task succeeds</th></tr><tr><td>1</td><td>95%</td></tr><tr><td>5</td><td>0.95<sup>5</sup> = 77.4%</td></tr><tr><td>10</td><td>59.9%</td></tr><tr><td>20</td><td>0.95<sup>20</sup> = 35.8%</td></tr></table><p>Raising each step to 0.99 gives 0.99<sup>10</sup> = 90.4% for ten steps. Small gains per step matter a great deal.</p>",
 checks=[("round(0.95**10, 4)", 0.5987), ("round(100*0.95**5, 1)", 77.4), ("round(100*0.95**20, 1)", 35.8), ("round(100*0.99**10, 1)", 90.4)],
 real=("GAIA is a set of 466 questions that are simple in idea for people but need several steps: finding information, reading files and using tools. In the original 2023 study, human respondents answered 92% correctly, while a leading model equipped with plugins managed 15%. The gap showed that being good at single answers did not yet carry over to multi-step tasks. Systems have improved since, and the benchmark is still used to track them.",
       "Benchmark result from the original 2023 paper; current systems score higher.", [("Mialon et al., GAIA (arXiv:2311.12983)", ARX + "2311.12983")]),
 flow=(["Test tasks", "Run the agent", "Check results", "Guardrails", "Person approves"], False, "Three layers of trust: test whole tasks, block risky actions, and ask a person where it matters."),
 widget=W("Reliability falls with every added step", "At 95% per step, after how many steps does the whole task succeed less than half the time?",
          [("n", "Steps in the task", 1, 50, 1, 10), ("p", "Chance each step succeeds", 0.80, 1.00, 0.01, 0.95)],
          [("Whole task succeeds (%)", "100*Math.pow(p, n)", 1), ("Failures per 100 tasks", "100 - 100*Math.pow(p, n)", 1)],
          ("curve", "n", "100*Math.pow(p, n)", 100, "% of tasks that succeed"), {"Whole task succeeds (%)": 59.87369392383787, "Failures per 100 tasks": 40.12630607616213}),
 breaks="<h4>Real steps are not independent, and some errors get fixed</h4><p>The line-of-people picture assumes every slip is fatal and unrelated to the others. In real agents, one early mistake can cause many later ones, which is worse. On the other hand, an agent can sometimes notice a failed step and retry, which is better. The formula is a first estimate, not a law.</p><p><b>Common misconception:</b> if a demo worked once, the agent works. One run tells you very little; reliability is a rate measured over many runs.</p>",
 code=("How step errors multiply", '''def task_success(p, n):
    return p ** n            # every one of n independent steps must succeed

for n in (1, 5, 10, 20):
    print(f"{n:2d} steps at 0.95 per step: {100 * task_success(0.95, n):5.1f}%")
print(f"10 steps at 0.99 per step: {100 * task_success(0.99, 10):5.1f}%")

n = 1                        # first task length where success drops below half
while task_success(0.95, n) >= 0.5:
    n += 1
print("below 50% from", n, "steps")
''', "The compounding rule in three lines, then the same table as the worked example and the answer to the prediction question."),
 quiz=[Q("Remember", "What is a guardrail?", "A check outside the model that blocks or flags risky inputs or actions", "It works whatever the model wrote.", "A polite sentence in the prompt asking the model to be careful", "That is an instruction, which the model may not follow; a guardrail is enforced by code.", "A faster model", "Speed has nothing to do with it."),
       Q("Remember", "What does human-in-the-loop mean?", "A person must approve certain actions before they happen", "Usually the actions that are hard to undo.", "A person types every prompt", "People set the goal; approval is for specific actions.", "A person trains the model by hand", "Training is separate from approval during use."),
       Q("Understand", "Why is a 20-step task less reliable than a 5-step task with the same per-step accuracy?", "Every step must succeed, so the chances multiply and shrink", "More steps, more chances to fail.", "The model gets worse at step 20", "Per-step accuracy was said to be the same.", "Long tasks use weaker tools", "Nothing in the question says so."),
       Q("Understand", "Why run an evaluation task several times?", "Agents vary between runs, so one success or failure can mislead", "Reliability is a rate.", "To use up the token budget", "Cost is a drawback of repeating, not the purpose.", "Because the first run is always wrong", "It is not; it is just one sample."),
       Q("Apply", "Each step succeeds with chance 0.9. What is the chance a 3-step task succeeds?", "About 73%", "0.9 × 0.9 × 0.9 = 0.729.", "90%", "That is one step, not three.", "70%", "This subtracts 10 points per step; chances multiply, they do not subtract.")],
 open=[O("Analyze", "An agent passes 95% of single-step tests but only 40% of full tasks. Break down how both can be true.", "Full tasks need many steps to all succeed, so per-step errors multiply. Tasks may average around 18 steps, since 0.95 to the power 18 is about 40%. Early errors may also cause later ones. Single-step tests do not measure this, so both numbers are consistent.", ["Uses the compounding idea", "Gives or estimates a task length that fits", "Notes that single-step tests miss whole-task behaviour"]),
       O("Evaluate", "Which actions of a traffic agent should need human approval? Justify your line.", "Actions that change the road for the public and are hard to undo: closing lanes, changing signal plans, posting public warnings. Reading sensors, drafting plans and writing logs can run without approval. The line is drawn by harm and reversibility, not by how confident the agent sounds.", ["Names specific actions on each side of the line", "Uses harm or reversibility as the reason", "Does not rely on the agent's own confidence"]),
       O("Create", "Design a ten-task test set for an incident agent. Say what makes a task pass.", "Ten past incidents of mixed kinds: crashes, breakdowns, weather, a false alarm and one with missing data. For each, the known cause and the response actually taken. A task passes if the agent names the right cause with evidence, proposes no forbidden action, and asks for approval where required. Run each task five times and report the pass rate.", ["Varied tasks including an awkward case", "A checkable pass rule", "Includes a safety condition", "Repeats runs and reports a rate"])],
 teach=("Explain to a twelve-year-old, in four sentences, why a robot helper that is right 95% of the time can still fail often on a long job.", "saying '95% is nearly perfect'; not saying that every step has to work; not giving an example with more than one step."),
 problem=("Each step succeeds with chance 0.9. Find the chance of success for tasks of 5 and of 10 steps.", "<p>5 steps: 0.9<sup>5</sup> = 0.59049, about <b>59.0%</b>.</p><p>10 steps: 0.9<sup>10</sup> = 0.34868, about <b>34.9%</b>.</p><p>Doubling the length did not halve the chance; it squared it (0.59 × 0.59 = 0.35).</p>"),
 hook="Ten <b>penguins</b> pass a melting <b>ice cube</b> down a line; each one licks off a twentieth, and a lifeguard (guardrail) with a whistle stops the last penguin from throwing what is left at the audience.",
 reads=[R("Mialon et al., GAIA (arXiv:2311.12983)", ARX + "2311.12983", "Tasks easy for people and hard for agents."), R("Yao et al., tau-bench (arXiv:2406.12045)", ARX + "2406.12045", "Measures whether an agent succeeds every time, not only once. Used in module 2.7.")]))
M[-1]["checks"] += [("round(0.9**3, 3)", 0.729), ("round(0.9**5, 5)", 0.59049), ("round(0.9**10, 5)", 0.34868), ("round(0.95**18, 2)", 0.4)]

M.append(mod("1.8", "From demo to production: the harness and the value", 25,
 "A demo shows an agent can work once. Production means it works every day within limits on cost, time and risk. The harness is the code around the model that makes this possible.",
 obj=[("Remember", "state what an agent harness is"), ("Understand", "explain the difference between a demo and a production system"), ("Apply", "compare the cost of a task done by hand and with an agent")],
 why="Many agent projects impress in a meeting and are quietly dropped a few months later. The usual cause is not the model. It is everything around it: limits, logs, tests, approvals, and an honest sum of whether the agent saves anything once checking is counted.",
 picture="A test pilot flying a new aircraft once on a clear day is a demo. An airline flying it every day needs checklists, instruments, a flight recorder, fuel limits, maintenance and a rule for when to turn back. None of that makes the engine stronger. All of it is what makes flying routine and safe. For an agent, that surrounding kit is the <b>harness</b>.",
 build=["The <b>harness</b> is all the code around the model: it builds the prompt, runs tools, enforces limits, records what happened and handles errors.",
        "<b>Limits</b>: a maximum number of steps, a budget in tokens or money, and a time limit, so a confused agent stops.",
        "<b>Records</b>: a trace of every step, so a person can see what the agent did and why a run went wrong.",
        "<b>Tests</b>: a fixed set of tasks run after every change, so an improvement in one place does not break another.",
        "<b>Approvals and guardrails</b>: checks before risky actions, as in module 1.7.",
        "<b>Value</b>: count the agent's cost, the time people spend checking it and the cost of its failures. Compare the sum with doing the task by hand."],
 worked="<p>Writing an incident summary by hand takes <b>20 minutes</b>. Staff time costs <b>60 riyals an hour</b>. An agent run costs <b>0.5 riyal</b>. A person spends <b>5 minutes</b> checking each agent summary. The agent's summary is usable <b>80%</b> of the time; otherwise it is written by hand anyway.</p><ol><li>By hand: 20 ÷ 60 × 60 = <b>20 riyals</b>.</li><li>Checking: 5 ÷ 60 × 60 = 5 riyals.</li><li>Redoing failures: 20% × 20 = 4 riyals on average.</li><li>With the agent: 0.5 + 5 + 4 = <b>9.5 riyals</b>.</li><li>Saved per summary: 20 − 9.5 = <b>10.5 riyals</b>.</li></ol><p>If checking took 15 minutes, the agent would cost 0.5 + 15 + 4 = 19.5 riyals and save almost nothing. The checking time decides the case, not the price of the model.</p>",
 checks=[("20/60*60", 20), ("5/60*60", 5), ("0.2*20", 4), ("0.5+5+4", 9.5), ("20-9.5", 10.5), ("0.5+15+4", 19.5)],
 real=("In its guidance for developers, Anthropic reports that across many teams the most successful agent projects used simple, composable patterns, not heavy frameworks. It advises finding the simplest solution that works and adding complexity only when it clearly improves results, noting that this can mean not building an agentic system at all. It also points out the trade: agentic systems usually give up speed and money in exchange for better performance on the task.",
       "A vendor's published guidance based on its work with customers, December 2024; advice, not a measured study.", [("Anthropic, Building effective agents", BEA)]),
 flow=(["Model", "Harness: limits", "Harness: records", "Tests", "Value check"], False, "The model is one part. The harness and the value check are what turn a demo into a service.", 1),
 widget=W("Checking time decides whether an agent pays", "Raise the minutes spent checking. At what point does the agent stop saving money?",
          [("rm", "Minutes to check each result", 0, 30, 1, 5), ("hm", "Minutes to do the task by hand", 5, 120, 5, 20), ("w", "Staff cost per hour", 20, 300, 10, 60), ("c", "Agent cost per run", 0, 5, 0.1, 0.5), ("s", "Agent results that are usable (%)", 0, 100, 5, 80)],
          [("By hand", "hm*w/60", 2), ("With the agent", "c + rm*w/60 + (1 - s/100)*hm*w/60", 2), ("Saved per task", "hm*w/60 - (c + rm*w/60 + (1 - s/100)*hm*w/60)", 2)],
          ("bars", [("By hand", "hm*w/60"), ("With the agent", "c + rm*w/60 + (1 - s/100)*hm*w/60")], "Math.max(hm*w/60, c + rm*w/60 + (1 - s/100)*hm*w/60)"), {"By hand": 20, "With the agent": 9.5, "Saved per task": 10.5}),
 breaks="<h4>Aviation rules took a century; agent practice is a few years old</h4><p>Airlines follow settled standards. For agents, good practice is still forming, tools change every few months, and two careful teams may build quite different harnesses. Treat any checklist, including this one, as current advice that will age.</p><p><b>Common misconception:</b> a better model will fix a weak harness. A better model in a loop with no limits, no records and no tests is still a system nobody can trust or repair.</p>",
 code=("Is the agent worth it?", '''def by_hand(minutes, wage):
    return minutes / 60 * wage

def with_agent(run_cost, check_minutes, usable, minutes, wage):
    checking = check_minutes / 60 * wage
    redo = (1 - usable) * by_hand(minutes, wage)     # failures are redone by hand
    return run_cost + checking + redo

hand = by_hand(20, 60)
for check in (5, 10, 15):
    agent = with_agent(0.5, check, 0.80, 20, 60)
    print(f"checking {check:2d} min: by hand {hand:.1f} | with agent {agent:.1f} | saved {hand - agent:.1f} riyals")

MAX_STEPS = 8                                        # one harness limit, in code
steps = 0
while steps < MAX_STEPS:
    steps += 1                                       # a confused agent would loop forever without this
print("stopped after", steps, "steps")
''', "The value sum from the worked example for three checking times, and the simplest harness limit there is: a maximum number of steps."),
 quiz=[Q("Remember", "What is an agent harness?", "The code around the model that builds prompts, runs tools, enforces limits and records steps", "Everything except the model itself.", "A larger and stronger model", "The harness is not a model at all.", "The cable connecting the server to the network", "A literal reading of the word."),
       Q("Remember", "Which of these is a harness limit?", "A maximum number of steps per run", "It stops a confused agent.", "The size of the training data", "That belongs to how the model was made.", "The number of people in the control room", "A staffing matter, not part of the harness."),
       Q("Understand", "Why is a successful demo weak evidence?", "It shows one run under chosen conditions, not the rate of success over many real cases", "Production is about every day, not one day.", "Demos always use fake data", "Not always; the weakness is the single favourable run.", "Demos are run by managers", "Who runs it is beside the point."),
       Q("Understand", "Why keep a trace of every step?", "So people can see what the agent did and find where a run went wrong", "Without records there is nothing to inspect.", "To make the agent run faster", "Recording adds a little work; it does not speed anything up.", "Because the model reads the trace to learn", "The model is not retrained from traces automatically."),
       Q("Apply", "By hand costs 30 riyals. The agent costs 1 riyal, checking costs 6 riyals, and 10% of results are redone by hand. What does the agent route cost on average?", "10 riyals", "1 + 6 + 0.1 × 30 = 10.", "7 riyals", "This leaves out the cost of redoing failures.", "37 riyals", "This adds the full cost of doing it by hand every time; only 10% are redone.")],
 open=[O("Analyze", "An agent project saved time in a trial and lost money in service. Break down what the trial may have missed.", "Trials often leave out the time people spend checking output, the cost of failures on unusual cases, the effort of keeping tools and prompts up to date, and running costs at full volume. The trial cases may also have been easier than everyday ones.", ["Names checking time", "Names failure or unusual cases", "Names upkeep or scale", "Notes the trial sample may be unrepresentative"]),
       O("Evaluate", "A vendor says: 'our agent needs no human checking'. Judge this claim for incident summaries.", "Be sceptical and ask for evidence: the measured error rate on your own incidents, over repeated runs. Summaries feed decisions, so an unchecked wrong summary has a cost. Checking can be reduced as evidence builds, for example by sampling, but dropping it on a promise is not justified.", ["Asks for measured evidence on local data", "Ties checking to the cost of an error", "Offers a middle path such as sampling"]),
       O("Create", "Draft a one-page production checklist for an incident summary agent.", "Limits: at most 10 steps, 30 seconds and a token budget per run. Records: every step saved with time and tool results. Tests: 20 past incidents rerun after any change, pass rate reported. Safety: read-only tools; no public messages without approval. Value: monthly sum of run cost, checking time and redo rate against doing it by hand. Owner: a named person.", ["Limits on steps, time or cost", "Records or traces", "A regression test set", "A safety rule", "A value measure and an owner"])],
 teach=("Explain to a twelve-year-old, in four sentences, why something that worked in a demo may not be ready to use every day.", "saying 'it just needs a better AI'; not mentioning limits, records or tests; not mentioning the people who check the output."),
 problem=("A task takes 30 minutes by hand at 80 riyals an hour. The agent costs 1 riyal per run, checking takes 6 minutes, and 75% of results are usable. Find the cost by hand, the cost with the agent and the saving.", "<p>By hand: 30 ÷ 60 × 80 = <b>40 riyals</b>.</p><p>Checking: 6 ÷ 60 × 80 = 8 riyals. Redo: 25% × 40 = 10 riyals.</p><p>With the agent: 1 + 8 + 10 = <b>19 riyals</b>.</p><p>Saved: 40 − 19 = <b>21 riyals</b> per task.</p>"),
 hook="A racehorse (the model) stands in a <b>harness</b> hung with a stopwatch, a notebook and a piggy bank; a jockey holds up a calculator showing whether the race paid for the hay.",
 reads=[R("Anthropic, Building effective agents", BEA, "Advice to start simple and add complexity only when it pays."), R("Noring, Building Production-Ready AI Agents (Packt), code repository", "https://github.com/PacktPublishing/Building-Production-Ready-AI-Agents", "Chapter folders show the path from a first model call to testing, deployment and the harness.")]))
M[-1]["checks"] += [("1 + 6 + 0.1*30", 10), ("30/60*80", 40), ("6/60*80", 8), ("0.25*40", 10), ("1+8+10", 19), ("40-19", 21)]
