"""Go 2: Build and implement. The same eight themes with the reasoning, the sums and working code. Main Bloom levels: Apply, Analyze.
Prices in this file (US$3 per million input tokens, US$15 per million output tokens) are round illustrative figures, not any provider's price list."""
from h import *
M = []
BEA = "https://www.anthropic.com/engineering/building-effective-agents"

M.append(mod("2.1", "Write the agent loop yourself", 40,
 "The loop is about forty lines of code: build the prompt, call the model, run the tool it asked for, append the result, stop on a rule. Writing it once removes the mystery.",
 obj=[("Understand", "explain what each line of a minimal agent loop is for"), ("Apply", "write a loop with tools, a trace and a step limit"), ("Analyze", "trace how context and cost grow, and how trimming changes them")],
 why="Frameworks hide the loop behind friendly names. When an agent misbehaves, you need to know what is actually sent to the model at step seven. Building the loop by hand, once, gives you that. It also shows where the money goes.",
 picture="A cook follows no fixed recipe. She tastes, decides what the pot needs, adds it, and tastes again. Her notebook holds everything she has done so far, and she reads the whole notebook before each decision. The notebook gets longer with every taste, so each decision takes a little longer to prepare than the last. Your loop is that cook, and the notebook is the context.",
 build=["Keep a list called <code>context</code>. Start it with the instructions and the user's goal.",
        "Each time round: send the whole context to the model and read its reply. The reply is either a tool call or a final answer.",
        "If it is a tool call, look the tool up by name, run it with the given inputs, and append both the call and the result to the context.",
        "If it is a final answer, stop and return it. Also stop when a <b>step limit</b> is reached, and say so plainly.",
        "Record each step in a <b>trace</b>: step number, what the model asked for, what came back, how many tokens were read.",
        "Cost follows from Go 1: with instructions <i>S</i> and <i>a</i> tokens added per step, <i>n</i> steps read <i>nS + a·n(n−1)/2</i> tokens.",
        "To slow the growth, the harness can keep the last few steps in full and replace older ones with a short summary."],
 worked="<p><i>S</i> = 500, <i>a</i> = 300, <i>n</i> = 10 steps, input price US$3 per million tokens (illustrative).</p><ol><li>Total read: 10 × 500 + 300 × (10 × 9 ÷ 2) = 5,000 + 13,500 = <b>18,500 tokens</b>.</li><li>Last step alone reads 500 + 300 × 9 = <b>3,200 tokens</b>.</li><li>Input cost: 18,500 × 3 ÷ 1,000,000 = US$0.0555 = <b>5.55 cents</b>.</li><li><b>With trimming:</b> keep the last 3 steps in full plus a 200-token summary of older ones. Steps 1 to 4 read 500, 800, 1,100, 1,400 as before (3,800). Steps 5 to 10 each read 500 + 200 + 900 = 1,600 (6 × 1,600 = 9,600). Total = <b>13,400 tokens</b>.</li><li>Saved: 18,500 − 13,400 = 5,100 tokens, which is 27.6%.</li></ol>",
 checks=[("10*500 + 300*45", 18500), ("500+300*9", 3200), ("18500*3/1e6*100", 5.55), ("3800 + 6*1600", 13400), ("18500-13400", 5100), ("round(100*5100/18500, 1)", 27.6)],
 real=("The ReAct paper gave the loop its common form. Its authors had the model write a short piece of reasoning, then an action such as a search, then read the observation, and repeat. Interleaving reasoning with acting did better on question answering and decision tasks than reasoning alone or acting alone, and it left a readable trace of why each action was taken. Most agent loops today are descendants of this pattern.",
       "Research paper, 2022, on benchmark tasks; today's models and tool-calling formats differ from those used.", [("Yao et al., ReAct (arXiv:2210.03629)", ARX + "2210.03629")]),
 flow=(["Build prompt", "Call model", "Run tool", "Append result", "Stop rule"], True, "The loop as code: each box is a few lines."),
 widget=W("Ten steps cost more than twice five", "At 10 steps the run reads 18,500 tokens. Predict the total at 20 steps before you move the dial.",
          [("n", "Steps", 1, 40, 1, 10), ("S", "Tokens of instructions", 100, 2000, 100, 500), ("a", "Tokens added per step", 50, 1000, 50, 300), ("price", "Input price, US$ per million tokens", 0.5, 20, 0.5, 3)],
          [("Input tokens in total", "n*S + a*n*(n-1)/2", 0), ("Tokens read at the last step", "S + a*(n-1)", 0), ("Input cost (US cents)", "(n*S + a*n*(n-1)/2)*price/1e4", 2)],
          ("curve", "n", "n*S + a*n*(n-1)/2", 260000, "input tokens in total"), {"Input tokens in total": 18500, "Tokens read at the last step": 3200, "Input cost (US cents)": 5.55}),
 breaks="<h4>The cook can skim; the model is charged for every word</h4><p>A cook glances at her notebook. A model is billed for every token on every call, and trimming to save money can delete the one observation the next step needed. Summaries lose detail. There is no free setting; you choose which risk to carry.</p><p><b>Common misconception:</b> the agent framework is the agent. A framework is a convenience around this same loop. If you cannot say what your framework sends to the model, you cannot debug it.</p>",
 code=("A complete agent loop with a mock model", '''def mock_model(context):
    """Stands in for a language model: picks the next action from what has been observed so far."""
    seen = " ".join(context)
    if "camera:" not in seen:    return ("call", "camera", "Highway 40")
    if "incidents:" not in seen: return ("call", "incidents", "Highway 40")
    if "speed:" not in seen:     return ("call", "speed", "Highway 40")
    return ("final", "Crash in lane 2 since 14:05; traffic at 18 km/h.", None)

TOOLS = {"camera": lambda r: "stopped truck in lane 2", "incidents": lambda r: "crash reported 14:05", "speed": lambda r: "18 km/h"}

def run_agent(goal, max_steps=8):
    context, trace = ["You are a traffic assistant.", goal], []
    for step in range(1, max_steps + 1):
        kind, a, b = mock_model(context)
        if kind == "final":
            trace.append((step, "final", a)); return a, trace
        if a not in TOOLS:
            result = "error: unknown tool"
        else:
            result = TOOLS[a](b)
        context.append(f"{a}: {result}")           # the observation the model reads next time
        trace.append((step, a, result))
    return "Stopped: step limit reached without an answer.", trace

answer, trace = run_agent("Why is Highway 40 slow?")
for row in trace: print(row)
print("answer:", answer)
print("with max_steps=2:", run_agent("Why is Highway 40 slow?", 2)[0])
S, a, n = 500, 300, 10
print("tokens read over 10 steps:", n * S + a * n * (n - 1) // 2)
''', "A whole agent in one screen. The mock model is a plain function so the run is repeatable; swapping in a real model changes only <code>mock_model</code>."),
 quiz=[Q("Understand", "Why must the tool's result be appended to the context?", "The model has no other way to learn what the tool returned", "It only knows what it reads.", "So the tool can read it later", "Tools do not read the context; the model does.", "To make the context longer on purpose", "Length is a cost, not a goal."),
       Q("Apply", "S = 400, a = 200, n = 6. How many tokens are read in total?", "5,400", "6 × 400 + 200 × 15 = 2,400 + 3,000.", "3,600", "That is 6 × 400 + 6 × 200; it treats the growth as constant per step.", "1,400", "That is the last step only: 400 + 200 × 5."),
       Q("Apply", "Your loop has no step limit and the model keeps calling the same tool. What happens?", "It runs until something outside stops it, spending tokens the whole time", "A stop rule is not optional.", "The model notices and stops by itself", "It may, but nothing guarantees it; that is why the harness enforces a limit.", "The tool refuses after three calls", "Tools have no such rule unless you write one."),
       Q("Analyze", "After trimming old steps to a summary, the agent repeats a check it already did. What is the likeliest cause?", "The summary left out that the check was done, so the model no longer knows", "Trimming removed the evidence.", "Trimming makes the model less intelligent", "The model is unchanged; its input lost a fact.", "The step limit was too high", "A high limit allows repetition but does not cause it."),
       Q("Analyze", "A trace shows the same tool error at steps 3, 4 and 5. What does this tell you?", "The error message did not help the model correct its call, or the loop has no rule against repeats", "Look at what the model was told.", "The model is broken and must be replaced", "A jump to the last suspect; first read the error it was given.", "The tool is too slow", "Speed does not produce a repeated error.")],
 open=[O("Analyze", "Compare keeping the full history with keeping a summary plus the last three steps. Break down what each gains and risks.", "Full history keeps every fact and is simple, but cost and reading time grow with the square of the steps and long prompts are used less reliably. Summary plus recent steps caps the cost per step, but the summary may drop a detail that matters later, and writing it costs a call. A sound design keeps key facts in a small structured note that is never trimmed.", ["States a gain and a risk for each option", "Mentions cost growth", "Mentions information loss", "Offers a way to protect key facts"]),
       O("Evaluate", "A team wants to adopt a large agent framework before writing any loop of their own. Judge the decision.", "It is reasonable to use a framework for production conveniences, but not as a first step. Without having written a loop, the team cannot tell what the framework sends to the model or where a failure arises. Write a minimal loop first, then adopt a framework for what it adds, and keep the ability to print the raw prompt.", ["Takes a clear position", "Explains what is lost by skipping the hand-written loop", "Names a legitimate benefit of frameworks", "Gives a practical condition such as seeing the raw prompt"]),
       O("Create", "Design the trace record your loop should save at each step so that a failed run can be diagnosed next week.", "For each step: run id, step number, time, the tokens read and written, the model's requested tool and inputs, the tool's result or error, how long the tool took, and the stop reason on the last step. Store the exact prompt for at least the failing step. Keep personal data out or masked.", ["Identifies the run and the step", "Records the request and the result", "Records tokens or time", "Records why the run stopped", "Considers privacy or storage"])],
 teach=("Explain to a twelve-year-old, in four sentences, how a short program can make an AI keep working until a job is finished.", "saying 'the AI keeps thinking'; not mentioning that results are fed back in; not mentioning the rule that makes it stop."),
 problem=("S = 800, a = 400, n = 8, input price US$3 per million tokens. Find the total tokens read, the tokens read at the last step and the input cost in cents.", "<p>Total: 8 × 800 + 400 × (8 × 7 ÷ 2) = 6,400 + 11,200 = <b>17,600 tokens</b>.</p><p>Last step: 800 + 400 × 7 = <b>3,600 tokens</b>.</p><p>Cost: 17,600 × 3 ÷ 1,000,000 = US$0.0528 = <b>5.28 cents</b>.</p>"),
 hook="A cook stirs a pot while reading a <b>notebook that unrolls like a carpet</b> across the kitchen floor; a kitchen timer shaped like a STOP sign rings at step eight.",
 reads=[R("Yao et al., ReAct (arXiv:2210.03629)", ARX + "2210.03629", "The source of the reason, act, observe loop."), R("Anthropic, Building effective agents", BEA, "Argues for understanding the loop before reaching for a framework.")]))
M[-1]["checks"] += [("6*400 + 200*15", 5400), ("8*800 + 400*28", 17600), ("800+400*7", 3600), ("17600*3/1e6*100", 5.28)]

M.append(mod("2.2", "The engine in detail: reasoning, structured output and cost", 40,
 "Models can be asked to think before answering and to reply in a fixed structure. Both make agents more dependable, and both show up on the bill.",
 obj=[("Understand", "explain what a reasoning model does differently"), ("Apply", "compute the cost of a model call from its tokens and prices"), ("Analyze", "find why a structured reply failed validation and decide what to do")],
 why="An agent's program has to read the model's reply and act on it. Free text is hard for a program to read; a fixed structure is easy. And when a step is hard, letting the model reason first often helps, at a price you should be able to calculate before you switch it on.",
 picture="Ask a junior engineer for a signal timing and you can get two kinds of reply. One blurts a number. The other works it through on scratch paper first, then fills in the official form: cycle length, green split, reason. The scratch paper takes time and paper, and you usually do not file it. The form is what the next office can process. A <b>reasoning model</b> uses scratch paper; <b>structured output</b> is the form.",
 build=["A model call has <b>input tokens</b> (what we send) and <b>output tokens</b> (what it writes). Output tokens usually cost several times more than input tokens.",
        "A <b>reasoning model</b> first writes working-out, often called thinking tokens, then the answer. The thinking is billed as output even when you never see it.",
        "<b>Structured output</b> means asking for a reply in a fixed shape, usually JSON that follows a <b>schema</b>: named fields with types.",
        "The harness <b>validates</b> the reply against the schema before using it. If it fails, the harness sends the error back and asks again, up to a small limit.",
        "Cost of one call = input tokens × input price + output tokens × output price, where output includes thinking.",
        "So thinking is a dial: more of it helps hard steps and is wasted on easy ones. Good harnesses switch it per step."],
 worked="<p>One call: <b>4,000</b> input tokens, <b>300</b> visible output tokens. Prices (illustrative): US$3 per million input, US$15 per million output.</p><ol><li>Input: 4,000 × 3 ÷ 1,000,000 = US$0.012 = 1.2 cents.</li><li>Output: 300 × 15 ÷ 1,000,000 = US$0.0045 = 0.45 cents.</li><li>Without thinking: 1.2 + 0.45 = <b>1.65 cents</b>.</li><li>Now add <b>2,000</b> thinking tokens: 2,000 × 15 ÷ 1,000,000 = US$0.03 = 3 cents.</li><li>With thinking: 1.65 + 3 = <b>4.65 cents</b>, which is 4.65 ÷ 1.65 = <b>2.82 times</b> the cost.</li></ol><p>The thinking was two thirds of the bill although nobody read it.</p>",
 checks=[("4000*3/1e6*100", 1.2), ("300*15/1e6*100", 0.45), ("1.2+0.45", 1.65), ("2000*15/1e6*100", 3), ("1.65+3", 4.65), ("round(4.65/1.65, 2)", 2.82)],
 real=("DeepSeek-R1, released in January 2025, is a widely used example of a reasoning model. Before its answer it produces a visible chain of reasoning, and its developers describe training that behaviour largely with reinforcement learning, rewarding correct final answers. Its release with open weights let many people inspect reasoning traces directly. The Illustrated Guide to AI Agents names it alongside other reasoning models as the kind of engine now placed inside agents.",
       "Model release and technical report, January 2025; described here qualitatively.", [("DeepSeek-AI, DeepSeek-R1 (arXiv:2501.12948)", ARX + "2501.12948")]),
 flow=(["Prompt + schema", "Model thinks", "Structured reply", "Validate", "Use or ask again"], False, "Reason first, reply in a fixed shape, and check the shape before using it.", 3),
 widget=W("Thinking tokens can be most of the bill", "With 2,000 thinking tokens the call costs 2.82 times as much. Guess the multiple at 6,000.",
          [("th", "Thinking tokens", 0, 10000, 500, 2000), ("inp", "Input tokens", 500, 20000, 500, 4000), ("out", "Visible output tokens", 50, 2000, 50, 300), ("pin", "Input price, US$ per million", 0.5, 20, 0.5, 3), ("pout", "Output price, US$ per million", 1, 80, 1, 15)],
          [("Without thinking (cents)", "(inp*pin + out*pout)/1e4", 2), ("With thinking (cents)", "(inp*pin + (out+th)*pout)/1e4", 2), ("Times dearer", "(inp*pin + (out+th)*pout)/(inp*pin + out*pout)", 2)],
          ("bars", [("Input", "inp*pin/1e4"), ("Visible output", "out*pout/1e4"), ("Thinking", "th*pout/1e4")], "Math.max(inp*pin, out*pout, th*pout)/1e4"), {"Without thinking (cents)": 1.65, "With thinking (cents)": 4.65, "Times dearer": 4.65 / 1.65}),
 breaks="<h4>Scratch paper shows the engineer's real steps; a model's may not</h4><p>When an engineer shows working, it is how she got the answer. A model's written reasoning is text it produced; it often helps the answer, but it is not a guaranteed record of the computation inside. Do not treat it as proof.</p><p><b>Common misconception:</b> valid JSON means a correct answer. Validation checks the shape. A reply can be perfectly formed and say the wrong cycle length.</p>",
 code=("Validate a structured reply and ask again", '''import json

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
           \'{"cycle_s": "90", "green_split": 0.55, "reason": "peak flow"}\',     # wrong type
           \'{"cycle_s": 90, "green_split": 0.55, "reason": "peak flow"}\']       # good
for attempt, text in enumerate(replies, 1):
    data, msg = validate(text)
    print(f"attempt {attempt}: {msg}")
    if data: break                        # otherwise the error message goes back to the model
print("used:", data)

def cents(inp, out, think=0, pin=3, pout=15):
    return (inp * pin + (out + think) * pout) / 1e4
print("cost without thinking:", cents(4000, 300), "cents | with:", cents(4000, 300, 2000), "cents")
''', "A schema, a validator and a retry. The three mock replies show the three usual outcomes. The cost line reproduces the worked example."),
 quiz=[Q("Understand", "What does a reasoning model do before its answer?", "It writes working-out tokens, which are billed as output", "Thinking is output you pay for.", "It searches the internet", "Searching needs a tool; reasoning is the model writing to itself.", "It retrains itself on the question", "Nothing is trained during a call."),
       Q("Apply", "10,000 input tokens at US$3 per million and 1,000 output tokens at US$15 per million. What does the call cost?", "4.5 cents", "3 cents of input plus 1.5 cents of output.", "3.3 cents", "This prices output at the input rate.", "18 cents", "This prices everything at the output rate plus the input again."),
       Q("Apply", "A reply fails validation with 'cycle_s should be int'. What should the harness do first?", "Send that error back to the model and ask for a corrected reply, within a retry limit", "The error message is the model's chance to fix it.", "Convert any text to a number silently and continue", "Tempting and sometimes done, but silent repair hides problems and can turn nonsense into a number.", "Stop the whole agent permanently", "Too harsh for a fixable format slip."),
       Q("Analyze", "Costs tripled after a harness update, yet prompts and answers look the same length. What should you check?", "Whether thinking was switched on or raised for every step", "Hidden output tokens are the usual cause.", "Whether the tools became slower", "Slow tools cost time, not model tokens.", "Whether users are typing more", "The prompts were said to be the same length."),
       Q("Analyze", "A reply is valid JSON, passes the schema, and recommends a 900-second cycle. What failed?", "Nothing in the format; the content is implausible, which a schema of types cannot catch", "Shape and truth are separate checks.", "The JSON parser", "It parsed correctly.", "The schema, because it accepted an integer", "An integer is the right type; a range rule would be an additional check.")],
 open=[O("Analyze", "Break down where the tokens of a ten-step agent run go, and which parts you can reduce without changing the model.", "Input: instructions and tool descriptions repeated every step, the growing history, and retrieved documents. Output: visible replies and tool calls, plus thinking. You can shorten or cache instructions, send only relevant tools, trim history, retrieve fewer and shorter passages, and switch thinking on only for hard steps.", ["Separates input from output", "Names at least three components", "Names thinking tokens", "Gives at least two reductions tied to components"]),
       O("Evaluate", "Should thinking be on for every step of an incident agent? Justify.", "No. Steps such as fetching a sensor value or formatting a log need no deliberation, and thinking there adds cost and delay. Planning the response or reconciling conflicting reports benefits from it. Set it per step type, and confirm with a test that it improves results where it is on.", ["Says no, with a reason about easy steps", "Names a step that benefits", "Mentions cost or delay", "Asks for evidence from a test"]),
       O("Create", "Write a schema for an incident summary an agent must return, including at least one rule beyond types.", "Fields: road (text), location_km (number, 0 to 500), cause (one of crash, breakdown, weather, roadworks, unknown), lanes_blocked (integer, 0 to 6), evidence (list of at least two source names), recommended_action (text, at most 300 characters), needs_approval (true or false). Rules beyond types: the allowed values for cause, the ranges, and the minimum of two evidence items.", ["Named fields with types", "At least one range or allowed-values rule", "An evidence or source field", "Something that supports human approval"])],
 teach=("Explain to a twelve-year-old, in four sentences, why we ask an AI to fill in a form instead of just writing a reply.", "not saying that a program has to read the reply; saying the form makes the answer true; not mentioning checking the form."),
 problem=("A call has 6,000 input tokens, 400 visible output tokens and 3,000 thinking tokens. Prices: US$3 and US$15 per million. Find the cost with and without thinking and the ratio.", "<p>Input: 6,000 × 3 ÷ 10,000 = 1.8 cents. Visible output: 400 × 15 ÷ 10,000 = 0.6 cents.</p><p>Without thinking: <b>2.4 cents</b>.</p><p>Thinking: 3,000 × 15 ÷ 10,000 = 4.5 cents. With thinking: <b>6.9 cents</b>.</p><p>Ratio: 6.9 ÷ 2.4 = <b>2.875</b>.</p>"),
 hook="An engineer scribbles on a roll of <b>scratch paper that pours out of a taxi meter</b>, then stamps a tidy form; the meter charges for the scribbles as well.",
 reads=[R("DeepSeek-AI, DeepSeek-R1 (arXiv:2501.12948)", ARX + "2501.12948", "A reasoning model whose working-out can be inspected."), R("Wei et al., Chain-of-Thought Prompting (arXiv:2201.11903)", ARX + "2201.11903", "The earlier idea that writing steps improves answers.")]))
M[-1]["checks"] += [("(10000*3 + 1000*15)/1e4", 4.5), ("(6000*3+400*15)/1e4", 2.4), ("(6000*3+3400*15)/1e4", 6.9), ("6.9/2.4", 2.875)]

M.append(mod("2.3", "Tools in practice: schemas, MCP and errors", 40,
 "A dependable tool has a strict input schema, returns errors the model can act on, and is retried sensibly. The Model Context Protocol lets one tool description serve many agents.",
 obj=[("Understand", "explain what the Model Context Protocol standardises"), ("Apply", "compute the success rate of a tool call with retries"), ("Analyze", "tell a failure that retrying fixes from one that it cannot")],
 why="In a real system tools time out, sensors go offline and the model sends a road name where a sensor number was wanted. How the harness reacts decides whether the agent recovers or wanders. And if every team describes tools differently, each agent needs its own adapters. A shared protocol removes that work.",
 picture="Think of wall sockets. Any appliance fits any socket in the country because both follow one standard. Before standards, each maker had its own plug. And think of what happens when a call does not connect: for a busy line you redial; for a wrong number, redialling a hundred times will not help. You need to be told <i>why</i> it failed. A tool protocol is the socket standard; good error messages tell the agent which kind of failure it has.",
 build=["Give each tool a <b>schema</b>: every input has a name, a type and, where possible, limits. The harness rejects calls that do not fit before running anything.",
        "Return <b>useful errors</b>. 'Error 400' teaches the model nothing. 'sensor_id must look like S-1234; you sent Highway 40' lets it fix the call.",
        "Separate <b>transient</b> failures (timeout, busy) from <b>permanent</b> ones (bad input, no permission). Retry only the first kind.",
        "If each try fails independently with chance <i>f</i>, then <i>k</i> tries all fail with chance <i>f<sup>k</sup></i>. Success within <i>k</i> tries is 1 − <i>f<sup>k</sup></i>.",
        "The <b>Model Context Protocol (MCP)</b> is an open standard for how a program offers tools, data and prompt templates to a model application. A tool server written once can be used by any MCP-aware agent.",
        "A protocol standardises the plug, not the safety. The harness still decides which servers to trust and which calls need approval."],
 worked="<p>A sensor service fails <b>10%</b> of the time for passing reasons. The harness allows <b>3 attempts</b>.</p><ol><li>All three fail: 0.1 × 0.1 × 0.1 = 0.001.</li><li>Success within three attempts: 1 − 0.001 = 0.999 = <b>99.9%</b>.</li><li>Average attempts used: (1 − 0.1<sup>3</sup>) ÷ (1 − 0.1) = 0.999 ÷ 0.9 = <b>1.11</b>.</li><li>Over a 12-call task without retries: 0.9<sup>12</sup> = 28.2% chance that no call fails. With retries: 0.999<sup>12</sup> = 98.8%.</li></ol><p>Now suppose the failure is a wrong sensor ID. Every retry fails the same way: success stays at 0% however many attempts are allowed.</p>",
 checks=[("round(1-0.1**3, 3)", 0.999), ("round((1-0.1**3)/(1-0.1), 2)", 1.11), ("round(100*0.9**12, 1)", 28.2), ("round(100*0.999**12, 1)", 98.8)],
 real=("The Model Context Protocol was published by Anthropic in November 2024 as an open standard and has since been adopted by other AI developers and many tool makers. An MCP server exposes three kinds of thing: tools the model can call, resources it can read, and prompt templates. Messages follow the JSON-RPC 2.0 format. A traffic agency could publish one MCP server for its sensor database, and any compliant agent could use it without custom glue.",
       "Open protocol specification, first published November 2024; adoption is as of " + "December 2026 and still changing.", [("Model Context Protocol, introduction", "https://modelcontextprotocol.io/introduction")]),
 flow=(["Model's call", "Check schema", "Run tool", "Transient error?", "Retry or report"], False, "Reject bad calls early, retry passing failures, and report permanent ones in words the model can use.", 3),
 widget=W("Retries rescue passing failures only", "With a 10% failure rate, how much does a third attempt add over two?",
          [("k", "Attempts allowed", 1, 6, 1, 3), ("f", "Chance one attempt fails (%)", 0, 50, 1, 10), ("c", "Tool calls in the task", 1, 40, 1, 12)],
          [("One call succeeds (%)", "100*(1 - Math.pow(f/100, k))", 2), ("Average attempts per call", "f == 0 ? 1 : (1 - Math.pow(f/100, k))/(1 - f/100)", 2), ("Whole task has no failed call (%)", "100*Math.pow(1 - Math.pow(f/100, k), c)", 1)],
          ("curve", "f", "100*Math.pow(1 - Math.pow(f/100, k), c)", 100, "% of tasks with no failed call"), {"One call succeeds (%)": 99.9, "Average attempts per call": 0.999 / 0.9, "Whole task has no failed call (%)": 100 * 0.999 ** 12}, sweep="k"),
 breaks="<h4>Sockets are passive; tool servers are programs someone wrote</h4><p>A wall socket cannot lie to you. A tool server can return text that misleads the model, or do more than its description says. A shared protocol makes connecting easy, which also makes connecting to something untrustworthy easy.</p><p><b>Common misconception:</b> retries always help. They help with passing failures. For a wrong input they waste time, and for an action that half-succeeded, such as posting a message, a retry can do it twice.</p>",
 code=("Schema check, useful errors and retries", '''import re

class Transient(Exception): pass

OUTCOMES = iter(["timeout", "ok", "ok"])          # scripted: the first attempt times out
def read_sensor(sensor_id):
    if next(OUTCOMES) == "timeout": raise Transient("sensor service timed out")
    return {"sensor": sensor_id, "kmh": 18}

def call_tool(sensor_id, attempts=3):
    if not re.fullmatch(r"S-\\d{4}", str(sensor_id)):         # schema: reject before running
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
''', "A wrong input is refused with an error the model can act on. A timeout is retried. The last line reproduces the worked example."),
 quiz=[Q("Understand", "What does the Model Context Protocol standardise?", "How programs offer tools, data and prompt templates to model applications", "One plug for many agents.", "Which model an agent must use", "It is independent of the model.", "How much a tool call costs", "Pricing is outside the protocol."),
       Q("Apply", "A call fails 20% of the time for passing reasons. With 2 attempts, what is the chance it succeeds?", "96%", "1 − 0.2 × 0.2 = 0.96.", "80%", "That is a single attempt.", "60%", "This subtracts 20 points twice; failures multiply."),
       Q("Apply", "Which error message helps a model most?", "'road must be one of H40, H65, H85; you sent Highway Forty'", "It says what is allowed and what was sent.", "'Error'", "No information to act on.", "'Internal exception at line 221'", "Useful to a programmer, useless to the model."),
       Q("Analyze", "A tool that posts a sign message times out. The harness retries and the message appears twice. What went wrong in the design?", "The action was not safe to repeat; the first call had succeeded before the timeout", "Actions that change things need a repeat-safe design, such as a request ID.", "The retry limit was too low", "A lower or higher limit does not prevent duplication.", "The model wrote the message badly", "The text is not the issue; the duplicate is."),
       Q("Analyze", "Retries are on, yet one call fails every time for a whole afternoon. Which kind of failure is this, most likely?", "A permanent one, such as a wrong input or missing permission, which retrying cannot fix", "Same cause, same result.", "A transient one that needs more retries", "After an afternoon of identical failures, 'passing' no longer fits.", "A sign that the independence formula is exact", "It is a sign that attempts are not independent at all.")],
 open=[O("Analyze", "Classify these failures as transient or permanent and say what the harness should do: timeout, 'unknown sensor', 'rate limit exceeded', 'permission denied'.", "Timeout: transient; retry with a short wait. Unknown sensor: permanent for that input; return a clear error so the model can choose a valid ID. Rate limit: transient but retry after a longer wait, and slow down. Permission denied: permanent; stop and report to a person, do not retry.", ["Classifies all four", "Gives a different action for transient and permanent", "Treats rate limit as wait-then-retry", "Escalates permission problems to a person"]),
       O("Evaluate", "Your agency is offered a third-party MCP server with 40 traffic tools. Judge whether to connect your agent to all of them.", "Not all, and not without review. Each tool adds prompt cost and choice confusion, and third-party servers can return misleading text or act beyond their description. Connect only the tools the tasks need, read-only first, review what each does, and require approval for any that change something.", ["Declines to connect everything", "Names cost or confusion from many tools", "Names the trust risk", "Proposes limits: needed tools, read-only first, approval"]),
       O("Create", "Design the schema and error messages for a tool that returns travel time between two junctions.", "Inputs: from_junction and to_junction (text matching J-000), at (time, optional, default now). Output: minutes (number), source, measured_at. Errors: unknown junction, listing the three closest valid IDs; same junction given twice; no data in the last 15 minutes, with the time of the latest reading; service busy, marked retry later.", ["Typed inputs with a format", "A defined output", "At least three distinct error messages", "Errors that tell the model what to do next"])],
 teach=("Explain to a twelve-year-old, in four sentences, why trying again fixes some failures and not others.", "saying 'just keep trying'; not giving an example of each kind; not saying that the reason for failing matters."),
 problem=("A tool fails 30% of the time for passing reasons. With 4 attempts allowed, find the chance a call succeeds and the average number of attempts.", "<p>All four fail: 0.3<sup>4</sup> = 0.0081.</p><p>Success: 1 − 0.0081 = 0.9919 = <b>99.19%</b>.</p><p>Average attempts: 0.9919 ÷ 0.7 = <b>1.417</b>.</p>"),
 hook="A <b>plug shaped like a handshake</b> fits every wall socket in the city; beside it a telephone redials a busy line happily but melts when it dials a wrong number twice.",
 reads=[R("Model Context Protocol, specification", "https://modelcontextprotocol.io/specification", "The protocol itself: tools, resources, prompts."), R("Gullí, Agentic Design Patterns, chapters 5, 10 and 12", "https://link.springer.com/book/10.1007/978-3-032-01402-3", "Tool use, MCP, and exception handling and recovery as patterns.")]))
M[-1]["checks"] += [("1-0.2*0.2", 0.96), ("round(1-0.3**4, 4)", 0.9919), ("round((1-0.3**4)/0.7, 3)", 1.417)]

M.append(mod("2.4", "Build retrieval: chunks, search and a context budget", 40,
 "Retrieval has three steps you can build and measure: cut documents into chunks, score chunks against the question, and send only the best few. Precision and recall tell you how well it works.",
 obj=[("Understand", "explain why documents are cut into overlapping chunks"), ("Apply", "compute the number of chunks, the tokens sent, and precision and recall"), ("Analyze", "diagnose whether a wrong answer came from retrieval or from the model")],
 why="Module 1.4 showed the idea of looking things up. To build it you must decide how big the pieces are, how many to fetch and how to tell whether the right ones came back. These few numbers decide most of a retrieval system's quality.",
 picture="A procedures manual is too long to hand to someone in a hurry. So you cut it into index cards, one topic per card, and let each card repeat the last line of the one before so no sentence is cut in half without context. When a question comes, you pick the five cards that match best. Afterwards you ask two things: of the cards I picked, how many were useful? Of the useful cards in the box, how many did I pick?",
 build=["<b>Chunking</b>: split each document into pieces of a fixed size, say 500 tokens.",
        "<b>Overlap</b>: let each chunk repeat the last 100 tokens of the one before, so an idea that straddles a boundary appears whole in at least one chunk.",
        "With document length <i>D</i>, chunk size <i>c</i> and overlap <i>o</i>, each new chunk advances <i>c − o</i> tokens, so chunks = ⌈(<i>D − o</i>) ÷ (<i>c − o</i>)⌉.",
        "<b>Scoring</b>: turn the question and each chunk into vectors and compare them. Here we count words and use the cosine of the angle between the count vectors; production systems use learned embeddings.",
        "<b>Top-k</b>: send the <i>k</i> best chunks. Tokens sent = <i>k × c</i>.",
        "<b>Precision</b> = useful chunks retrieved ÷ chunks retrieved. <b>Recall</b> = useful chunks retrieved ÷ useful chunks that exist.",
        "Raising <i>k</i> lifts recall and usually lowers precision. You tune it on real questions."],
 worked="<p>A manual of <b>12,000 tokens</b>, chunks of <b>500</b> with overlap <b>100</b>, top <b>5</b> retrieved.</p><ol><li>Advance per chunk: 500 − 100 = 400 tokens.</li><li>Chunks: (12,000 − 100) ÷ 400 = 29.75, rounded up to <b>30 chunks</b>.</li><li>Tokens sent: 5 × 500 = <b>2,500 tokens</b>, against 12,000 for the whole manual.</li><li>Of the 5 retrieved, 3 are useful: precision = 3 ÷ 5 = <b>0.6</b>.</li><li>The manual holds 4 useful chunks: recall = 3 ÷ 4 = <b>0.75</b>.</li></ol><p>One useful chunk was missed. If the answer was in that chunk, the model never saw it.</p>",
 checks=[("(12000-100)/400", 29.75), ("5*500", 2500), ("3/5", 0.6), ("3/4", 0.75)],
 real=("The paper that named retrieval-augmented generation paired a text-generating model with a searchable index of Wikipedia passages. For each question the system retrieved passages and the model wrote its answer while reading them. The authors reported stronger results on open-domain question answering than the same kind of model without retrieval, and noted two practical gains: answers could be traced to passages, and knowledge could be updated by changing the index without retraining.",
       "Research paper, 2020; the models are far smaller than today's, and the idea has carried over.", [("Lewis et al., Retrieval-Augmented Generation (arXiv:2005.11401)", ARX + "2005.11401")]),
 flow=(["Documents", "Chunk + overlap", "Score vs question", "Top k", "Model answers"], False, "A retrieval pipeline. Each box has one or two numbers you can tune.", 1),
 widget=W("Chunk size and k set what the model sees", "Halve the chunk size from 1,000 to 500. What happens to the number of chunks and to the tokens sent?",
          [("c", "Chunk size (tokens)", 500, 2000, 100, 500), ("o", "Overlap (tokens)", 0, 400, 50, 100), ("D", "Document length (tokens)", 2000, 100000, 1000, 12000), ("k", "Chunks retrieved", 1, 20, 1, 5)],
          [("Chunks", "Math.ceil((D - o)/(c - o))", 0), ("Tokens sent to the model", "k*c", 0), ("Share of the document sent (%)", "100*Math.min(1, k*c/D)", 1)],
          ("bars", [("Whole document", "D"), ("Sent with retrieval", "k*c")], "Math.max(D, k*c)"), {"Chunks": 30, "Tokens sent to the model": 2500}),
 breaks="<h4>Index cards are cut by a person who understands them; chunks are cut by a ruler</h4><p>You would never cut a card in the middle of a table or separate a rule from its exception. A fixed-size chunker does both. Overlap softens this but does not cure it; cutting at headings and paragraphs works better where documents have them.</p><p><b>Common misconception:</b> a high similarity score means the chunk answers the question. It means the chunk is about similar things. A chunk about closing lanes on Highway 40 scores well for a question about <i>opening</i> them.</p>",
 code=("Chunk, score with cosine similarity, and measure", '''import math, re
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
''', "A working retriever in thirty lines: chunking with overlap, cosine similarity on word counts, and precision and recall. The last line confirms the 30 chunks of the worked example."),
 quiz=[Q("Understand", "Why do chunks overlap?", "So an idea that crosses a boundary appears whole in at least one chunk", "Overlap protects boundary sentences.", "To make the index larger on purpose", "A larger index is a cost, not the aim.", "Because models cannot read chunks that do not overlap", "They can; overlap is about not splitting ideas."),
       Q("Apply", "A 5,000-token document, chunk size 1,000, overlap 200. How many chunks?", "6", "(5,000 − 200) ÷ 800 = 6.", "5", "This ignores overlap: 5,000 ÷ 1,000.", "7", "This divides 5,000 by 800 and rounds up, forgetting to subtract the overlap once."),
       Q("Apply", "You retrieve 8 chunks; 2 are useful. The store holds 4 useful chunks. Precision and recall?", "Precision 0.25, recall 0.5", "2 ÷ 8 and 2 ÷ 4.", "Precision 0.5, recall 0.25", "The two are swapped.", "Precision 0.25, recall 0.25", "Recall divides by the useful chunks that exist, which is 4, not 8."),
       Q("Analyze", "The right chunk was retrieved, ranked first, and the answer is still wrong. Where is the fault?", "After retrieval: in how the model used the chunk or how the prompt framed it", "Retrieval did its job.", "In the chunk size", "The correct chunk arrived, so chunking is not the cause here.", "In the similarity score", "It ranked the right chunk first."),
       Q("Analyze", "Raising k from 3 to 15 improved recall and made answers worse. Why might that be?", "The extra chunks were mostly irrelevant and buried the useful ones", "More text is not more signal.", "Recall and answer quality always move in opposite directions", "Not always; here low precision did the damage.", "The model cannot read more than 3 chunks", "It can; it used them badly.")],
 open=[O("Analyze", "An agent answers a procedures question wrongly. Describe how you would find out whether retrieval or the model is at fault.", "Log the retrieved chunks for the question. If no chunk contains the answer, the fault is retrieval: check chunking, wording and k. If a chunk contains it, the fault is downstream: check its position in the prompt, competing chunks, and the instructions. Repeat on several questions to see the pattern.", ["Inspects the retrieved chunks", "States the test: is the answer present in them", "Gives next steps for each branch", "Checks more than one question"]),
       O("Evaluate", "Is word-count cosine similarity adequate for a multilingual control room with Arabic and English reports? Judge and recommend.", "No. Word counts cannot match a question in one language to a report in another, and they miss synonyms within a language. Use multilingual embeddings for meaning, keep exact matching for road codes and junction IDs, and evaluate on real questions in both languages.", ["Rejects word counts for this case with a reason", "Recommends meaning-based multilingual search", "Keeps exact match for codes", "Calls for evaluation on real questions"]),
       O("Create", "Design a small test set to tune k for a procedures store.", "Collect 30 real questions from operators. For each, a domain expert marks which chunks contain the answer. Run retrieval at k = 3, 5, 8, 12 and record precision, recall and whether the final answer is right. Choose the smallest k where answers stop improving. Rerun when the store or the chunking changes.", ["Real questions", "Expert-marked relevant chunks", "Several values of k with precision and recall", "Ties the choice to answer quality", "A rule for rerunning"])],
 teach=("Explain to a twelve-year-old, in four sentences, what precision and recall mean when picking cards from a box.", "mixing the two up; giving no example with numbers; saying a system should just maximise both without noting the trade."),
 problem=("A 20,000-token report, chunk size 800, overlap 200, top 6 retrieved. Of the 6, 4 are useful, and the report holds 5 useful chunks. Find the number of chunks, tokens sent, precision and recall.", "<p>Advance: 800 − 200 = 600. Chunks: (20,000 − 200) ÷ 600 = 33 exactly, so <b>33 chunks</b>.</p><p>Tokens sent: 6 × 800 = <b>4,800</b>.</p><p>Precision: 4 ÷ 6 = <b>0.667</b>. Recall: 4 ÷ 5 = <b>0.8</b>.</p>"),
 hook="A paper guillotine chops a manual into <b>index cards whose edges overlap like roof tiles</b>; a magpie picks the five shiniest and a judge holds up two scorecards.",
 reads=[R("Lewis et al., Retrieval-Augmented Generation (arXiv:2005.11401)", ARX + "2005.11401", "Where the name and the basic design come from."), R("Noring, Building Production-Ready AI Agents, chapters 6 and 7 code", "https://github.com/PacktPublishing/Building-Production-Ready-AI-Agents", "RAG and advanced RAG built step by step.")]))
M[-1]["checks"] += [("(5000-200)/800", 6), ("(20000-200)/600", 33), ("6*800", 4800), ("round(4/6, 3)", 0.667)]

M.append(mod("2.5", "Implement plan-and-execute and reflection", 40,
 "Two patterns you will use constantly: make a plan before acting, and check a draft against a standard before sending it. Both are a few lines on top of the loop.",
 obj=[("Understand", "explain how plan-and-execute differs from deciding one step at a time"), ("Apply", "compute the gain and the cost of reflection rounds"), ("Analyze", "find why a reflection loop fails to improve a draft")],
 why="Deciding one step at a time is flexible but short-sighted: the agent can drift. Planning first gives direction. Checking afterwards catches errors before anyone sees them. Each has a measurable cost in extra model calls, so you should know what you are buying.",
 picture="A crew repainting road markings does not decide lane by lane what to do next. The supervisor writes the job list in the morning: close lane, clean, paint, dry, reopen. The crew works down the list. At the end an inspector walks the stretch with a checklist; if a line is crooked, it is redone once. The morning list is <b>planning</b>. The inspector is <b>reflection</b>.",
 build=["<b>ReAct</b>, from module 2.1, decides one action at a time. It adapts well and can lose the thread.",
        "<b>Plan-and-execute</b>: one model call writes a numbered plan; the harness then carries out the steps in order, calling tools; a final call writes the result. If a step fails, the agent replans.",
        "<b>Reflection</b>: a second call, the critic, checks the draft against an explicit checklist and returns specific faults. The writer revises. Stop when the draft passes or a round limit is reached.",
        "A critic with no checklist tends to approve everything or nitpick. The standard must be written down.",
        "If a draft passes with chance <i>q</i> on each round, independently, then within <i>r</i> rounds a pass has chance 1 − (1 − <i>q</i>)<sup><i>r</i></sup>.",
        "Each round costs two calls (write, check). The average number of rounds used is (1 − (1 − <i>q</i>)<sup><i>r</i></sup>) ÷ <i>q</i>."],
 worked="<p>A draft incident notice passes the checklist <b>60%</b> of the time. Up to <b>3 rounds</b> are allowed.</p><ol><li>Chance all three rounds fail: 0.4<sup>3</sup> = 0.064.</li><li>Chance of a passing draft: 1 − 0.064 = 0.936 = <b>93.6%</b>, up from 60% with no reflection.</li><li>Average rounds used: 0.936 ÷ 0.6 = <b>1.56</b>.</li><li>Average model calls: 2 × 1.56 = <b>3.12</b>, against 1 call with no check.</li></ol><p>So reflection here raises the pass rate by 33.6 points for about three times the calls.</p>",
 checks=[("round(0.4**3, 3)", 0.064), ("round(1-0.4**3, 3)", 0.936), ("round(0.936/0.6, 2)", 1.56), ("round(2*0.936/0.6, 2)", 3.12), ("round(93.6-60, 1)", 33.6)],
 real=("Reflexion is a research method in which an agent that fails a task writes a short reflection in plain language on what went wrong and keeps that note in memory for its next attempt. No model weights are changed; the lesson is carried as text. The authors reported improvements across decision-making, reasoning and programming tasks compared with agents that simply tried again. It is the reflection pattern stretched across attempts.",
       "Research paper, 2023, on benchmark tasks; described here qualitatively.", [("Shinn et al., Reflexion (arXiv:2303.11366)", ARX + "2303.11366")]),
 flow=(["Plan", "Execute steps", "Draft", "Critic checks", "Revise or send"], False, "Plan first, act down the list, then check the draft against a written standard.", 3),
 widget=W("Each reflection round adds less than the one before", "The first round lifts the pass rate from 60% to 84%. Guess what the second and third add.",
          [("r", "Rounds allowed", 1, 8, 1, 3), ("q", "Chance a draft passes each round (%)", 10, 100, 5, 60)],
          [("Passing draft (%)", "100*(1 - Math.pow(1 - q/100, r))", 1), ("Average rounds used", "(1 - Math.pow(1 - q/100, r))/(q/100)", 2), ("Average model calls", "2*(1 - Math.pow(1 - q/100, r))/(q/100)", 2)],
          ("curve", "r", "100*(1 - Math.pow(1 - q/100, r))", 100, "% of drafts that pass"), {"Passing draft (%)": 93.6, "Average rounds used": 1.56, "Average model calls": 3.12}),
 breaks="<h4>An inspector is a different person; a critic is the same model</h4><p>An inspector brings other eyes. A critic call uses the same model with the same blind spots, so some errors pass every round. Rounds are then not independent and the formula is optimistic. A critic with tools, such as running a calculation or checking a database, is far stronger than one that only rereads.</p><p><b>Common misconception:</b> a plan guarantees a good result. A plan made before the facts are known can be confidently wrong. Plans need a replanning rule.</p>",
 code=("Plan, execute, check and revise", '''TOOLS = {"get_incident": lambda: {"road": "Highway 40", "km": 12, "cause": "crash", "lanes": 1},
         "get_detour":   lambda: "Exit 11 to Ring Road"}

def planner(goal):                                   # one call writes the whole plan
    return ["get_incident", "get_detour", "write_notice"]

def writer(facts, feedback):
    text = f"{facts['cause'].title()} on {facts['road']}."
    if "location" in feedback: text += f" Near km {facts['km']}."
    if "detour" in feedback:   text += f" Use {facts['detour']}."
    return text

def critic(text):                                    # checks against a written checklist
    checklist = {"location": "km", "detour": "Use "}
    return [item for item, marker in checklist.items() if marker not in text]

facts = {}
for step in planner("Write a public notice for the Highway 40 incident"):
    if step == "get_incident": facts.update(TOOLS[step]())
    elif step == "get_detour": facts["detour"] = TOOLS[step]()
feedback = []
for round_no in range(1, 4):
    draft = writer(facts, feedback)
    faults = critic(draft)
    print(f"round {round_no}: {draft!r} | faults: {faults}")
    if not faults: break
    feedback += faults
q, r = 0.6, 3
print("pass within 3 rounds:", round(1 - (1 - q) ** r, 3), "| average calls:", round(2 * (1 - (1 - q) ** r) / q, 2))
''', "A planner, a writer and a critic with a two-item checklist. The first draft fails on both items and the second passes. The last line reproduces the worked example."),
 quiz=[Q("Understand", "How does plan-and-execute differ from deciding step by step?", "It writes the whole list of steps first, then carries them out", "Plan, then act.", "It never uses tools", "It uses tools during execution.", "It needs two different models", "One model can plan and write."),
       Q("Apply", "A draft passes 50% of the time per round. With 2 rounds, what is the chance of a pass?", "75%", "1 − 0.5 × 0.5.", "100%", "Adding 50 and 50; chances of failure multiply, they do not cancel.", "50%", "That is one round."),
       Q("Apply", "With q = 0.8 and unlimited rounds, about how many model calls does reflection use on average?", "2.5", "Average rounds 1 ÷ 0.8 = 1.25, two calls each.", "1.25", "That is rounds, not calls; each round is a write and a check.", "2", "That assumes exactly one round every time."),
       Q("Analyze", "A critic approves every draft, including bad ones. What is the most likely design fault?", "It has no explicit checklist, so it has nothing concrete to test against", "A vague standard yields vague approval.", "The round limit is too high", "The limit is never reached if everything passes at once.", "The writer is too good", "Bad drafts were getting through."),
       Q("Analyze", "A plan's third step fails because the road named in step one was wrong. What should the harness do?", "Replan from the new information instead of pushing on down the old list", "Plans need a replanning rule.", "Retry step three until it works", "It will keep failing; the cause is upstream.", "Skip step three and finish the plan", "Later steps probably depend on it.")],
 open=[O("Analyze", "Three reflection rounds give no better drafts than one. Break down the possible reasons.", "The critic may lack a checklist and return vague comments. Its feedback may not reach the writer in usable form. Writer and critic may share a blind spot, so the same error passes each time. Or the draft may already be at the limit of the available facts, so no rewrite can help.", ["At least three distinct causes", "Mentions the checklist", "Mentions shared blind spots or non-independence", "Mentions missing information as a ceiling"]),
       O("Evaluate", "For answering 'what is the current speed on Highway 40?', judge whether planning and reflection are worth adding.", "Neither is. The task is one tool call and a sentence. A plan adds a call with nothing to plan, and a critic has nothing to check beyond what a schema rule can do. Use them for multi-step tasks and for outputs with a quality standard.", ["Says neither is worth it here", "Ties the judgment to task simplicity", "Names where the patterns do pay"]),
       O("Create", "Write the checklist a critic should apply to a public traffic notice.", "States the road and location. States what has happened in plain words. Gives the action drivers should take. Gives an expected duration or says it is unknown. Contains no names of people involved. Fits the sign or message length. Every fact appears in the incident record.", ["At least five checkable items", "Includes content, safety or privacy, and format", "Includes a check against the source facts"])],
 teach=("Explain to a twelve-year-old, in four sentences, why checking your work a second and third time helps less each time.", "saying each check doubles quality; not noticing that the easy mistakes are caught first; not mentioning that checks cost effort."),
 problem=("A draft passes 70% of the time per round, with up to 2 rounds. Find the pass chance, the average rounds and the average model calls.", "<p>Both fail: 0.3 × 0.3 = 0.09. Pass: <b>91%</b>.</p><p>Average rounds: 0.91 ÷ 0.7 = <b>1.3</b>.</p><p>Average calls: 2 × 1.3 = <b>2.6</b>.</p>"),
 hook="A supervisor nails a <b>plan as long as a scarf</b> to a traffic cone while an inspector with a <b>mirror for a face</b> walks the lane ticking a clipboard.",
 reads=[R("Shinn et al., Reflexion (arXiv:2303.11366)", ARX + "2303.11366", "Reflection carried across attempts as text."), R("Wang et al., Plan-and-Solve Prompting (arXiv:2305.04091)", ARX + "2305.04091", "An early statement of planning before solving."), R("Grootendorst and Alammar, An Illustrated Guide to AI Agents, chapter 6", "https://www.oreilly.com/library/view/an-illustrated-guide/9798341662681/", "Planning and reflection, with diagrams.")]))
M[-1]["checks"] += [("1-0.5*0.5", 0.75), ("2/0.8", 2.5), ("1-0.09", 0.91), ("0.91/0.7", 1.3), ("2*0.91/0.7", 2.6)]

M.append(mod("2.6", "Orchestrate three agents and read their messages", 40,
 "Build a coordinator with three workers, count what each one reads, and learn to find faults by reading the messages that pass between them.",
 obj=[("Understand", "explain what a handoff message must contain"), ("Apply", "compute the context sizes in a coordinator-worker system"), ("Analyze", "trace a multi-agent failure to a specific message")],
 why="In a multi-agent system the model calls are rarely the problem. The messages are. A worker that receives a vague brief does the wrong job well. Learning to read the message trace is the central debugging skill, and the token sums tell you what the split costs.",
 picture="A newsroom editor assigns three reporters: one to the police, one to the hospital, one to witnesses. Each gets a slip: what to find out, by when, in how many words. They return with short pieces, and the editor writes the story from those. If a slip says only 'cover the crash', two reporters turn up at the police station. The slips are the <b>handoff messages</b>. The editor never reads the reporters' notebooks.",
 build=["The <b>coordinator</b> holds the goal, decides the parts and writes a <b>brief</b> for each worker.",
        "A good brief states the objective, the boundary (what is not this worker's job), the tools allowed, the output format and an effort limit.",
        "Each <b>worker</b> runs its own loop in its own window and returns a short <b>summary</b>, not its whole history.",
        "The coordinator's window then holds only the goal, the briefs and the summaries. That is the saving: no single window carries everything.",
        "Totals still rise, because each worker has its own instructions and history. You trade more total tokens for smaller, cleaner windows and parallel work.",
        "Every message is logged with sender, receiver and content. When the result is wrong, you read the log before you read any model's reasoning."],
 worked="<p>A coordinator and <b>3 workers</b>. The coordinator's own instructions and goal take <b>1,000 tokens</b>. Each brief is <b>200 tokens</b>, each summary <b>300 tokens</b>, and each worker's task fills <b>4,000 tokens</b> of working context.</p><ol><li><b>One agent doing everything:</b> 1,000 + 3 × 4,000 = <b>13,000 tokens</b> in a single window.</li><li><b>Coordinator's window:</b> 1,000 + 3 × (200 + 300) = <b>2,500 tokens</b>.</li><li><b>Largest window anywhere:</b> a worker's, about 4,000 + 200 = 4,200 tokens.</li><li><b>Total across agents:</b> 2,500 + 3 × 4,000 = <b>14,500 tokens</b>, which is 1,500 more than the single agent.</li></ol><p>The total went up by 11.5% and the largest window shrank from 13,000 to 4,200. With more steps per worker the totals diverge further, as module 1.6 warned.</p>",
 checks=[("1000+3*4000", 13000), ("1000+3*(200+300)", 2500), ("2500+3*4000", 14500), ("14500-13000", 1500), ("round(100*1500/13000, 1)", 11.5)],
 real=("A Berkeley-led team studied why multi-agent systems fail. They collected more than 1,600 annotated traces from seven popular multi-agent frameworks and built a taxonomy called MAST with 14 failure modes in three groups: problems in how the system and its roles are specified, misalignment between agents, and weak verification of the task's result. Many failures were not about model ability but about unclear roles and lost or ignored messages, which is to say the briefs and the handoffs.",
       "Research study (NeurIPS 2025 datasets track); the frameworks and models studied are those of 2024 and 2025.", [("Cemri et al., Why Do Multi-Agent LLM Systems Fail? (arXiv:2503.13657)", ARX + "2503.13657")]),
 flow=(["Goal", "Briefs out", "Workers loop", "Summaries back", "Combine + verify"], False, "Messages go out as briefs and come back as summaries. Faults usually sit in one of those two arrows.", 1),
 widget=W("Splitting shrinks the biggest window and raises the total", "Add workers. Which number grows faster: the coordinator's window or the total?",
          [("w", "Workers", 1, 10, 1, 3), ("ctx", "Each worker's working context (tokens)", 1000, 20000, 1000, 4000), ("b", "Tokens per brief", 50, 1000, 50, 200), ("s", "Tokens per summary", 100, 2000, 100, 300)],
          [("One agent, one window", "1000 + w*ctx", 0), ("Coordinator's window", "1000 + w*(b + s)", 0), ("Total across agents", "1000 + w*(b + s) + w*ctx", 0)],
          ("bars", [("One agent's window", "1000 + w*ctx"), ("Coordinator's window", "1000 + w*(b + s)"), ("A worker's window", "ctx + b"), ("Total, multi-agent", "1000 + w*(b + s) + w*ctx")], "1000 + w*(b + s) + w*ctx"), {"One agent, one window": 13000, "Coordinator's window": 2500, "Total across agents": 14500}),
 breaks="<h4>Reporters push back on a bad slip; workers rarely do</h4><p>A reporter handed a vague slip asks the editor what is meant. A worker agent usually just proceeds on its best guess, and returns a confident summary of the wrong job. The summary also hides how the work was done, so the coordinator cannot see the error.</p><p><b>Common misconception:</b> if each agent is good, the system is good. Systems fail at the joins. A strong worker with a weak brief produces strong work on the wrong question.</p>",
 code=("A coordinator, three workers and a message log", '''LOG = []
def send(sender, receiver, text):
    LOG.append((sender, receiver, text)); return text

def worker(name, brief):
    send("coordinator", name, brief)
    found = {"cameras": "truck stopped in lane 2 at km 12", "patrol": "unit 7 on scene, lane 2 closed",
             "detours": "Exit 11 to Ring Road adds 6 min"}[name]
    return send(name, "coordinator", found)

def coordinator(goal):
    briefs = {"cameras": "Find what is blocking Highway 40, km 10 to 14. Cameras only. Reply in one sentence.",
              "patrol":  "Get patrol status for Highway 40 km 12. Radio log only. Reply in one sentence.",
              "detours": "Find the best detour around Highway 40 km 12. Routing tool only. Reply in one sentence."}
    summaries = [worker(name, brief) for name, brief in briefs.items()]
    missing = [w for w, s in zip(briefs, summaries) if not s]      # verify before combining
    return "INCOMPLETE: " + str(missing) if missing else goal + ": " + "; ".join(summaries)

print(coordinator("Highway 40 status"))
for sender, receiver, text in LOG: print(f"{sender:>11} -> {receiver:<11} {text}")
w, ctx, b, s = 3, 4000, 200, 300
print("one agent:", 1000 + w * ctx, "| coordinator window:", 1000 + w * (b + s), "| total:", 1000 + w * (b + s) + w * ctx)
''', "Every message goes through <code>send</code>, so the log is complete. Each brief names an objective, a boundary, a tool and a reply format. The last line reproduces the worked example."),
 quiz=[Q("Understand", "Which is the most complete brief for a worker?", "Objective, boundary, allowed tools, reply format and effort limit", "These five stop overlap and wandering.", "The overall goal, word for word", "The worker needs its part, not everything.", "The coordinator's full history", "That defeats the purpose of separate windows."),
       Q("Apply", "Coordinator base 1,000 tokens; 4 workers; briefs 250 and summaries 250 tokens. How big is the coordinator's window?", "3,000 tokens", "1,000 + 4 × 500.", "2,000 tokens", "This counts briefs and leaves out summaries.", "17,000 tokens", "This adds the workers' own contexts, which the coordinator never sees."),
       Q("Apply", "Same system, each worker's context is 5,000 tokens. What is the total across agents?", "23,000 tokens", "3,000 + 4 × 5,000.", "20,000 tokens", "This leaves out the coordinator's window.", "8,000 tokens", "This adds one worker only."),
       Q("Analyze", "The log shows two workers received nearly identical briefs. What failure do you expect, and where is the fix?", "Duplicated work and a gap elsewhere; fix the coordinator's splitting and brief writing", "The fault is upstream of the workers.", "Both workers will crash; replace them", "They will work fine, on the same thing.", "The summaries will be too long; shorten them", "Length is not the issue; coverage is."),
       Q("Analyze", "A worker's summary says 'no incidents found', but its own trace shows the search tool returned an error. What kind of failure is this?", "A verification failure: an error was reported upward as a clean negative result", "The summary hid the error.", "A model capability failure", "The model could read the error; the system let it be dropped.", "A brief that was too long", "Nothing suggests the brief was at fault.")],
 open=[O("Analyze", "Given a message log where the final report omits the detour, describe how you would locate the fault.", "Read the log in order. Was a detour brief sent? If not, the coordinator's split is at fault. If sent, did the worker return a summary with a detour? If not, look at that worker's trace. If it did, the coordinator dropped it when combining. Each question points to one arrow in the diagram.", ["Reads the log before model reasoning", "Checks brief sent, summary returned, summary used", "Maps each finding to a component", "Ends with a specific fix location"]),
       O("Evaluate", "Workers return 300-token summaries. A colleague wants them to return full traces 'so nothing is lost'. Judge this.", "It removes the main benefit. The coordinator's window would hold everything again, cost would rise and important points would be buried. Keep summaries short but structured: finding, evidence, confidence, and any errors met. Store full traces outside the window for people to inspect.", ["Rejects full traces in the coordinator's window", "Explains the loss of the window benefit", "Proposes a structured summary including errors", "Keeps traces available for inspection"]),
       O("Create", "Design a verification step for the coordinator before it combines summaries.", "Check that every brief has a summary. Check that each summary answers its brief's objective and carries evidence. Flag any summary that reports an error or low confidence. Check for contradictions between workers, such as different lane numbers. If anything fails, re-brief that worker once or mark the report as incomplete and say what is missing.", ["Completeness check", "Evidence or error check", "Cross-worker contradiction check", "A defined action on failure"])],
 teach=("Explain to a twelve-year-old, in four sentences, why a team of helpers can do the wrong job even if every helper is good.", "blaming a single helper; not mentioning the instructions they were given; not mentioning that they cannot see each other's work."),
 problem=("Coordinator base 1,500 tokens; 5 workers; briefs 300, summaries 400, worker context 6,000 tokens. Find the single-agent window, the coordinator's window and the multi-agent total.", "<p>Single agent: 1,500 + 5 × 6,000 = <b>31,500 tokens</b>.</p><p>Coordinator: 1,500 + 5 × 700 = <b>5,000 tokens</b>.</p><p>Total: 5,000 + 5 × 6,000 = <b>35,000 tokens</b>.</p>"),
 hook="An editor fires <b>paper slips from a toaster</b> at three reporters; two slips say the same thing, so two reporters collide at the police station while the hospital door swings empty.",
 reads=[R("Cemri et al., Why Do Multi-Agent LLM Systems Fail? (arXiv:2503.13657)", ARX + "2503.13657", "Fourteen failure modes, most of them at the joins."), R("Wu et al., AutoGen (arXiv:2308.08155)", ARX + "2308.08155", "An early framework for agents that converse with each other."), R("Gullí, Agentic Design Patterns, chapters 7 and 15", "https://link.springer.com/book/10.1007/978-3-032-01402-3", "Multi-agent collaboration and inter-agent communication.")]))
M[-1]["checks"] += [("1000+4*500", 3000), ("3000+4*5000", 23000), ("1500+5*6000", 31500), ("1500+5*700", 5000), ("5000+5*6000", 35000)]

M.append(mod("2.7", "Write evaluations and read their statistics", 40,
 "An evaluation is a fixed set of tasks, a pass rule and repeated runs. Two numbers matter most: how often the agent succeeds, and how often it succeeds every time.",
 obj=[("Understand", "explain why a success rate needs a margin of error"), ("Apply", "compute a pass rate, its 95% margin and the pass-every-time rate"), ("Analyze", "decide whether a measured difference between two agents is real")],
 why="'It works better now' is the most common and least reliable sentence in agent development. Agents vary from run to run, so a change that looks like an improvement is often noise. A small amount of statistics lets you tell the difference, and tells you how many runs you need.",
 picture="A basketball player who scores 8 free throws out of 10 on Monday is not clearly better than one who scores 7. Ask them to shoot fifty each and you learn more. Now ask a harder question: how often does a player score eight in a row? Even an 80% shooter does that rarely. An operator who must trust an agent on every incident cares about the streak, not just the average.",
 build=["An <b>evaluation set</b> is a fixed list of tasks with a <b>pass rule</b> a program can check, for example: the final database state matches the expected one.",
        "Run each task several times. The <b>pass rate</b> is passes ÷ runs.",
        "With <i>n</i> runs and pass rate <i>p</i>, the <b>standard error</b> is √(<i>p</i>(1 − <i>p</i>) ÷ <i>n</i>). A rough <b>95% margin</b> is 1.96 standard errors either side.",
        "<b>pass^k</b> (read 'pass to the k') is the chance the agent passes the same task in <i>k</i> runs out of <i>k</i>. If runs are independent with rate <i>p</i>, it is <i>p<sup>k</sup></i>.",
        "Two agents differ convincingly only if the gap is larger than the margins. Overlapping ranges mean 'not shown yet'.",
        "Margins shrink with the square root of the runs: four times the runs halves the margin."],
 worked="<p>An agent passes <b>40 of 50</b> runs.</p><ol><li>Pass rate: 40 ÷ 50 = <b>0.80</b>.</li><li>Standard error: √(0.8 × 0.2 ÷ 50) = √0.0032 = 0.0566.</li><li>95% margin: 1.96 × 0.0566 = 0.111, about <b>±11.1 points</b>. The true rate is plausibly anywhere from 68.9% to 91.1%.</li><li>pass^8 at 0.8: 0.8<sup>8</sup> = 0.168. The agent passes all eight of eight runs only <b>16.8%</b> of the time.</li><li>A rival scores 43 of 50 (86%). The gap of 6 points is well inside the margin: not a demonstrated improvement.</li></ol>",
 checks=[("40/50", 0.8), ("round((0.8*0.2/50)**0.5, 4)", 0.0566), ("round(1.96*(0.8*0.2/50)**0.5, 3)", 0.111), ("round(0.8**8, 3)", 0.168), ("round(80-11.1, 1)", 68.9), ("round(80+11.1, 1)", 91.1)],
 real=("The benchmark called tau-bench puts an agent in simulated customer-service conversations where it must use tools and follow written company rules, then checks the final state of the database. Its authors introduced pass^k to measure consistency across repeated trials of the same task. In their 2024 experiments, leading function-calling agents succeeded on fewer than half the tasks, and in the retail domain passed all eight of eight trials less than a quarter of the time. The average hid how inconsistent the agents were.",
       "Benchmark study, 2024 (ICLR 2025); newer models score higher, and the consistency gap remains the point.", [("Yao et al., tau-bench (arXiv:2406.12045)", ARX + "2406.12045")]),
 flow=(["Task set", "Run k times", "Apply pass rule", "Rate ± margin", "Compare"], False, "An evaluation: fixed tasks, repeated runs, a checkable rule, and an honest margin.", 3),
 widget=W("Succeeding every time is much rarer than succeeding on average", "An agent passes 80% of single runs. Guess how often it passes 8 runs out of 8.",
          [("k", "Runs that must all pass", 1, 16, 1, 8), ("p", "Single-run pass rate (%)", 50, 100, 1, 80), ("n", "Runs used to measure the rate", 10, 500, 10, 50)],
          [("pass^k (%)", "100*Math.pow(p/100, k)", 1), ("95% margin on the rate (± points)", "196*Math.sqrt(p/100*(1 - p/100)/n)", 1)],
          ("curve", "k", "100*Math.pow(p/100, k)", 100, "% of tasks passed in all k runs"), {"pass^k (%)": 100 * 0.8 ** 8, "95% margin on the rate (± points)": 196 * (0.8 * 0.2 / 50) ** 0.5}),
 breaks="<h4>Free throws are identical; tasks are not</h4><p>Every free throw is the same shot. Evaluation tasks differ: an agent may pass easy tasks every time and hard ones never, giving the same average as one that passes everything 80% of the time. The simple formulas treat all runs alike. Report results per task as well as overall.</p><p><b>Common misconception:</b> a higher score on the test set means a better agent in service. Only if the test set looks like real work, and the pass rule checks what you care about.</p>",
 code=("Run an evaluation and report it honestly", '''import random, math

def mock_agent(task, rng):
    return rng.random() < task["p"]                 # True = passed; each task has its own difficulty

tasks = [{"name": f"task{i}", "p": p} for i, p in enumerate([0.95, 0.95, 0.9, 0.8, 0.4])]
rng, k = random.Random(7), 10
results = {t["name"]: [mock_agent(t, rng) for _ in range(k)] for t in tasks}

runs = [r for rs in results.values() for r in rs]
p = sum(runs) / len(runs)
margin = 1.96 * math.sqrt(p * (1 - p) / len(runs))
print(f"pass rate {p:.2f} +/- {margin:.2f} over {len(runs)} runs")
for name, rs in results.items():
    print(f"{name}: {sum(rs)}/{k} passed | all {k} passed: {all(rs)}")
print("tasks passed every time:", sum(all(rs) for rs in results.values()), "of", len(tasks))
print("theory for the worked example: margin", round(1.96 * math.sqrt(0.8 * 0.2 / 50), 3), "| pass^8", round(0.8 ** 8, 3))
''', "Five tasks of different difficulty, ten runs each, with a fixed random seed so the output repeats. Note how the overall rate hides the one task that usually fails."),
 quiz=[Q("Understand", "Why report a margin with a pass rate?", "A rate from a limited number of runs is uncertain, and the margin says by how much", "Few runs, wide margin.", "To make the result look more scientific", "It is there to stop you believing noise.", "Because the pass rule is unreliable", "The margin is about sample size, not about the rule."),
       Q("Apply", "An agent passes 90 of 100 runs. What is the approximate 95% margin?", "± 5.9 points", "1.96 × √(0.9 × 0.1 ÷ 100) = 0.059.", "± 3 points", "That is one standard error; the 95% margin is about twice that.", "± 10 points", "This just uses the failure rate; the margin depends on the number of runs."),
       Q("Apply", "Single-run pass rate 0.9. What is pass^4?", "About 66%", "0.9⁴ = 0.656.", "90%", "That is one run.", "About 36%", "This is 0.9 × 0.4 or similar; the rate is multiplied by itself four times."),
       Q("Analyze", "Agent A scores 72% and agent B 78%, each on 50 runs. What can you conclude?", "Not much yet: with about ±12 points of margin each, the difference could be noise", "The gap is inside the margins.", "B is better by 6 points", "The measured gap is 6 points; the true gap is uncertain.", "A is better because it is more stable", "Nothing was said about stability."),
       Q("Analyze", "An agent averages 80% but fails one task type every time. Why is the average misleading?", "It hides a systematic failure that will recur whenever that task type appears", "Averages conceal the pattern.", "Because 80% is too low to report", "The level is not the issue; the composition is.", "Because the failing tasks should be removed from the set", "Removing them would hide the most useful finding.")],
 open=[O("Analyze", "A team reports 'accuracy rose from 81% to 84% after our change', measured on 40 runs each. Assess the claim.", "With 40 runs the 95% margin is about ±12 points, so 81 and 84 are indistinguishable. The claim is not supported. They should run many more trials, compare on the same tasks with the same seeds where possible, and look per task to see what, if anything, changed.", ["Computes or estimates the margin", "Concludes the gap is within noise", "Asks for more runs", "Suggests paired or per-task comparison"]),
       O("Evaluate", "For a control-room agent, which matters more: the average pass rate or pass^k? Justify.", "pass^k, or at least both. Operators must rely on the agent on every incident, so an agent that sometimes fails the same task is hard to trust even with a good average. The average is useful for tracking progress, but consistency decides whether people can depend on it.", ["Chooses consistency or both, with reasons", "Connects the choice to how the agent is used", "Does not dismiss the average entirely"]),
       O("Create", "Design the pass rule for the task 'log this crash and notify the patrol'.", "Pass if all are true after the run: one new incident record exists with the right road, location and type; no duplicate record exists; exactly one notification was sent to the patrol channel with the incident ID; no other tool that changes data was called; and the agent's reply to the operator states what it did. Check by reading the database and the message log, not the agent's words.", ["Checks final state, not the agent's description", "Checks for the absence of unwanted actions", "Checks for duplicates", "Checkable by a program"])],
 teach=("Explain to a twelve-year-old, in four sentences, why scoring 8 out of 10 once does not prove you are better than someone who scored 7.", "saying '8 is more than 7, so yes'; not mentioning luck or repeating; not saying that more tries give a surer answer."),
 problem=("An agent passes 150 of 200 runs. Find the pass rate, the 95% margin and pass^5.", "<p>Rate: 150 ÷ 200 = <b>0.75</b>.</p><p>Standard error: √(0.75 × 0.25 ÷ 200) = √0.0009375 = 0.0306. Margin: 1.96 × 0.0306 = <b>±6.0 points</b>.</p><p>pass^5: 0.75<sup>5</sup> = 0.237, about <b>23.7%</b>.</p>"),
 hook="A basketball player must sink <b>eight shots in a row through a hoop made of a ruler bent in a circle</b>; a referee holds error bars like goalposts.",
 reads=[R("Yao et al., tau-bench (arXiv:2406.12045)", ARX + "2406.12045", "Introduces pass^k and state-based checking."), R("Grootendorst and Alammar, An Illustrated Guide to AI Agents, chapter 7", "https://www.oreilly.com/library/view/an-illustrated-guide/9798341662681/", "Evaluating agents, with pictures."), R("Gullí, Agentic Design Patterns, chapter 19", "https://link.springer.com/book/10.1007/978-3-032-01402-3", "Evaluation and monitoring as a pattern.")]))
M[-1]["checks"] += [("round(1.96*(0.9*0.1/100)**0.5, 3)", 0.059), ("round(0.9**4, 3)", 0.656), ("round(1.96*(0.75*0.25/200)**0.5, 2)", 0.06), ("round(0.75**5, 3)", 0.237), ("round(196*(0.8*0.2/40)**0.5, 0)", 12)]

M.append(mod("2.8", "Run it for real: traces, budgets and a deployment checklist", 40,
 "In service an agent needs three things in code: a trace of every step, hard budgets for steps, tokens and time, and a short checklist that must pass before any change goes live.",
 obj=[("Understand", "explain what a trace, a budget and a regression test are for"), ("Apply", "compute a monthly cost and the worst-case cost of a single run"), ("Analyze", "use a trace to find where a run spent its time and money")],
 why="The first month of a deployed agent teaches more than the six months before it. That is only true if you can see what it did. Traces turn 'it was slow yesterday' into 'step four waited nine seconds for the camera service'. Budgets turn a runaway loop into a small, bounded cost.",
 picture="A delivery lorry carries a tachograph that records every hour of driving, a fuel card with a daily limit, and a pre-departure checklist the driver signs. None of these drives the lorry. Together they mean the company knows what happened, cannot be ruined by one bad day, and does not send out a lorry with flat tyres. An agent in service needs the same three.",
 build=["A <b>trace</b> records each step of a run: time, tokens in and out, tool, result or error, and duration. Each run gets an ID so steps can be joined up.",
        "A <b>budget</b> is a hard stop enforced by the harness: maximum steps, maximum tokens or cost, maximum seconds. When hit, the run ends with a clear message.",
        "The <b>worst-case cost</b> of a run follows from the step limit: with a limit of <i>n</i> steps, the most a run can read is <i>nS + a·n(n−1)/2</i> tokens.",
        "<b>Monthly cost</b> = runs per day × cost per run × days. Always compute it before launch at the expected volume.",
        "A <b>regression test</b> reruns the evaluation set after every change to prompts, tools or model, and blocks the change if the pass rate falls.",
        "A <b>deployment checklist</b> gathers these: budgets set, traces on, tests passed, approvals wired, a way to switch the agent off, and a named owner."],
 worked="<p>Expected load: <b>2,000 runs a day</b> at an average of <b>7 cents</b> a run.</p><ol><li>Daily: 2,000 × 0.07 = US$140.</li><li>Monthly (30 days): 140 × 30 = <b>US$4,200</b>.</li><li>Step limit <b>15</b>, with <i>S</i> = 500 and <i>a</i> = 300: worst-case reading = 15 × 500 + 300 × (15 × 14 ÷ 2) = 7,500 + 31,500 = <b>39,000 tokens</b>.</li><li>At US$3 per million input tokens: 39,000 × 3 ÷ 1,000,000 = US$0.117 = <b>11.7 cents</b> at most for input.</li><li>Without a step limit there is no worst case to compute. A loop of 100 steps would read 100 × 500 + 300 × 4,950 = 1,535,000 tokens, about US$4.61 for one run.</li></ol>",
 checks=[("2000*0.07", 140), ("140*30", 4200), ("15*500 + 300*105", 39000), ("39000*3/1e6*100", 11.7), ("100*500 + 300*4950", 1535000), ("round(1535000*3/1e6, 2)", 4.61)],
 real=("In 'AI Agents That Matter', a group of Princeton researchers examined how agent benchmarks are reported. They argued that judging agents on accuracy alone is misleading, because some agents reach a slightly higher score by spending many times more on model calls, and that cost should be reported alongside accuracy and the two weighed together. They also found that simple baselines sometimes matched far more complicated agents. For anyone running an agent in service, the lesson is to track cost per successful task, not just success.",
       "Research paper, 2024; an analysis of benchmark practice, not of any single product.", [("Kapoor et al., AI Agents That Matter (arXiv:2407.01502)", ARX + "2407.01502")]),
 flow=(["Change proposed", "Regression tests", "Budgets set", "Deploy with traces", "Watch and review"], False, "No change goes live without passing the tests, and nothing runs without budgets and traces.", 2),
 widget=W("A step limit puts a ceiling on what one run can cost", "With a limit of 15 steps the worst case is 39,000 tokens. Guess the worst case at 30.",
          [("n", "Step limit", 1, 40, 1, 15), ("r", "Runs per day", 100, 20000, 100, 2000), ("c", "Average cost per run (US cents)", 1, 100, 1, 7)],
          [("Monthly cost (US$)", "r*c/100*30", 0), ("Worst-case input tokens in one run", "n*500 + 300*n*(n-1)/2", 0), ("Worst-case input cost of one run (cents)", "(n*500 + 300*n*(n-1)/2)*3/1e4", 1)],
          ("curve", "n", "n*500 + 300*n*(n-1)/2", 260000, "worst-case input tokens"), {"Monthly cost (US$)": 4200, "Worst-case input tokens in one run": 39000, "Worst-case input cost of one run (cents)": 11.7}),
 breaks="<h4>A tachograph records facts; a trace records text that can be private</h4><p>Hours and speeds are harmless numbers. An agent's trace can contain names, plate numbers and whatever a user typed. Keeping everything forever is a privacy risk; keeping nothing leaves you blind. Decide what to mask and how long to keep it before launch, not after.</p><p><b>Common misconception:</b> if the average cost is fine, cost is under control. Averages hide the rare runaway run. Budgets exist for the worst case.</p>",
 code=("A budget guard and a trace", '''import json

class BudgetExceeded(Exception): pass

class Harness:
    def __init__(self, max_steps, max_tokens):
        self.max_steps, self.max_tokens, self.tokens, self.trace = max_steps, max_tokens, 0, []
    def step(self, tool, tokens_read, ms, result):
        if len(self.trace) >= self.max_steps:        raise BudgetExceeded("step limit reached")
        if self.tokens + tokens_read > self.max_tokens: raise BudgetExceeded("token budget reached")
        self.tokens += tokens_read
        self.trace.append({"step": len(self.trace) + 1, "tool": tool, "tokens": tokens_read, "ms": ms, "result": result})

h = Harness(max_steps=15, max_tokens=5000)
script = [("camera", 500, 900, "truck in lane 2"), ("incidents", 800, 300, "crash 14:05"),
          ("speed", 1100, 9000, "18 km/h"), ("detour", 1400, 400, "Exit 11"), ("notify", 1700, 350, "sent")]
try:
    for tool, tokens, ms, result in script:
        h.step(tool, tokens, ms, result)
except BudgetExceeded as e:
    print("stopped:", e)
for row in h.trace: print(json.dumps(row))
slowest = max(h.trace, key=lambda r: r["ms"])
print("tokens used:", h.tokens, "| slowest step:", slowest["tool"], slowest["ms"], "ms")
print("monthly cost: US$", 2000 * 0.07 * 30, "| worst case at 15 steps:", 15 * 500 + 300 * 105, "tokens")
''', "A harness that refuses a step once a budget would be exceeded, and a trace you can read as plain JSON lines. The run is stopped at the fifth step, and the trace shows which step was slow."),
 quiz=[Q("Understand", "What is a regression test for an agent?", "Rerunning the evaluation set after a change to check that nothing got worse", "It guards against breaking what worked.", "A test that makes the agent go back one step", "A literal reading of the word.", "A statistical model that predicts cost", "Regression here means going backwards in quality, not curve fitting."),
       Q("Apply", "500 runs a day at 12 cents each. What is the cost over 30 days?", "US$1,800", "500 × 0.12 × 30.", "US$180", "This is three days, or a slipped decimal.", "US$60", "That is one day."),
       Q("Apply", "S = 500, a = 300, step limit 20. What is the worst-case input reading?", "67,000 tokens", "20 × 500 + 300 × 190.", "16,000 tokens", "This is 20 × 800; it ignores the growth of the context.", "6,200 tokens", "That is the last step alone."),
       Q("Analyze", "A trace shows step 3 taking 9,000 ms while the others take under 1,000 ms. What does that tell you?", "The delay is in that step's tool or service, not in the model in general", "The trace localises the problem.", "The model is too slow and should be replaced", "The other steps use the same model and are fast.", "The step limit is too low", "The limit affects how many steps run, not how long one takes."),
       Q("Analyze", "Average cost per run is 7 cents, yet one day's bill is ten times normal with the usual number of runs. What should you look for?", "A few runaway runs that hit many steps, and whether a budget failed to stop them", "Rare extreme runs drive such bills.", "A general price increase by the provider", "Possible, but it would raise every run, not one day.", "Users typing longer questions", "That would not produce a tenfold jump.")],
 open=[O("Analyze", "Using a trace, explain how you would find out why Tuesday's runs cost twice Monday's.", "Group runs by day and compare the distributions of steps per run, tokens per step and thinking tokens. See whether a few runs account for the rise or all runs shifted. Then check what changed on Tuesday: a prompt, a tool returning longer results, a model setting. The trace fields show which component grew.", ["Compares distributions, not only totals", "Separates a few extreme runs from a general shift", "Looks at steps, tokens and settings", "Connects to a change made that day"]),
       O("Evaluate", "A team wants to launch without a regression test set 'because the agent is simple'. Judge the decision.", "It is a false saving. Even simple agents change behaviour when a prompt, tool or model version changes, and without tests such changes are found by users. A set of twenty tasks takes a day to build and makes every later change safer. Launching without it means every edit is a gamble.", ["Rejects launching without tests", "Explains what changes behaviour", "Compares the small cost with the risk", "Gives a concrete minimum"]),
       O("Create", "Write a deployment checklist of eight items for an incident agent.", "1 Step, token and time budgets set and tested. 2 Traces on, with personal data masked and a retention period. 3 Regression set passes at or above the last release. 4 Tools that change anything require approval. 5 A switch to turn the agent off, tested. 6 Monthly cost estimated at expected volume. 7 A fallback so operators can work without the agent. 8 A named owner and a review date.", ["Budgets", "Traces with a privacy rule", "Regression tests", "Approvals", "Off switch or fallback", "Cost estimate", "Owner"])],
 teach=("Explain to a twelve-year-old, in four sentences, why a helper robot should have a spending limit even if it usually spends very little.", "saying 'it never spends much'; not mentioning the rare bad day; not saying what happens when the limit is reached."),
 problem=("An agent handles 3,500 runs a day at 4 cents each. The step limit is 12 with S = 600 and a = 250. Find the 30-day cost and the worst-case input tokens for one run.", "<p>Monthly: 3,500 × 0.04 × 30 = <b>US$4,200</b>.</p><p>Worst case: 12 × 600 + 250 × (12 × 11 ÷ 2) = 7,200 + 16,500 = <b>23,700 tokens</b>.</p>"),
 hook="A lorry drives past with a <b>tachograph unrolling like toilet paper</b> behind it, a fuel card that snaps shut like a mousetrap, and a checklist stapled to the driver's hat.",
 reads=[R("Kapoor et al., AI Agents That Matter (arXiv:2407.01502)", ARX + "2407.01502", "Why cost belongs next to accuracy."), R("Noring, Building Production-Ready AI Agents (Packt)", "https://github.com/PacktPublishing/Building-Production-Ready-AI-Agents", "Later chapters cover testing, deployment and the harness."), R("Gullí, Agentic Design Patterns, chapters 11 and 16", "https://link.springer.com/book/10.1007/978-3-032-01402-3", "Goal setting and monitoring; resource-aware optimisation.")]))
M[-1]["checks"] += [("500*0.12*30", 1800), ("20*500+300*190", 67000), ("3500*0.04*30", 4200), ("12*600+250*66", 23700)]
