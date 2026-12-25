# Agentic AI in three goes: study guide

A companion to the course site. Status of the field as of December 2026; it will age.
## How to use this guide

Three passes, like the course. Recall from memory after **1 day, 3 days, 1 week and 1 month**. Answers are at the end.
## Pass 1: the one-page map

| Theme | Go 1 in one line |
|---|---|
| 1. What an agent is | An agent is a language model working in a loop: it decides, uses a tool, reads the result and decides again until the goal is met. |
| 2. The model as engine | The model reads and writes tokens, and it can only use what fits in its context window. Everything an agent knows in the moment has to fit there. |
| 3. Tools and protocols | A tool is an ordinary function with a written description. The model asks for it by name; the program around the model runs it and returns the result. |
| 4. Memory and knowledge | Short-term memory is the context window. Long-term memory is a store outside the model, searched when needed. Retrieval brings back only the few pieces that matter. |
| 5. Control patterns | Most agent systems are built from a few simple arrangements: do steps in a chain, route to the right handler, run parts in parallel, and check the work and try again. |
| 6. Multi-agent systems | Several agents can share a job: a coordinator splits the task, workers each handle a part with their own window, and the coordinator combines the results. It can do more, and it costs more. |
| 7. Trust and evaluation | Small error rates multiply over many steps. That is why agents need tests on whole tasks, guardrails around risky actions and a person in the loop where it matters. |
| 8. Production and value | A demo shows an agent can work once. Production means it works every day within limits on cost, time and risk. The harness is the code around the model that makes this possible. |

## The central procedure, worked by hand: one run of the agent loop

The task: *find out why Highway 40 is slow and report it*. Instructions and task take 500 tokens. Each step adds about 300 tokens (the decision plus the tool result). Work through it with a pencil before reading the table.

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

## Pass 2a: the concepts (Go 1)

### 1.1 What an AI agent is

**Everyday picture.** Think of a new assistant in a traffic control room on the first day. You give one instruction: find out why Highway 40 is slow and tell the duty officer . The assistant does not know the answer. So the assistant looks at a camera, reads what it shows, decides the next thing to check, looks at the incident log, and carries on until there is something worth reporting. Nobody wrote those steps down in advance. The assistant chose each step after seeing the result of the one before. That choosing, step after step, is what makes an agent.

**Build-up.**
1. A language model is a program that reads text and writes the text most likely to come next. On its own it can only write.
2. A tool is an ordinary function the model is allowed to ask for, such as get_camera(road) . The model writes the request; our program runs it.
3. The result of the tool, called the observation , is added to the text the model reads next time.
4. A loop repeats this: the model decides, the program acts, the model observes. The loop stops when the model says the goal is met or when a step limit is reached.
5. If we fix the order of steps in code, the system is a workflow . If the model chooses the next step each time, it is an agent . Both are useful; the agent is more flexible and less predictable.
6. Each time round, the model rereads everything so far. So a long run costs more per step than a short one. The worked example counts this.

**Worked steps.** The instructions and the task take 500 tokens (a token is a piece of a word; module 1.2 explains). Each step adds about 300 tokens : the model's decision plus the tool's result. The agent takes 4 steps .  Step Tokens the model reads  1 500  2 500 + 300 = 800  3 500 + 600 = 1,100  4 500 + 900 = 1,400  Total 3,800  total = n × S + a × n(n − 1)/2 = 4 × 500 + 300 × 6 = 3,800 The second term grows with the square of the number of steps. Doubling the steps more than doubles the reading.

**Where it breaks.** The assistant picture is too kind A human assistant remembers yesterday, notices when something feels wrong and asks when unsure. A basic agent does none of these unless we build it in. It forgets everything outside its text, and it can walk confidently in the wrong direction.  Common misconception: an agent is a smarter model. It is the same model. What changed is the loop and the tools around it.

**Memory hook.** Picture a goat (goal) on a roundabout : at each exit it sniffs (decides), kicks a button (acts) and reads the sign that lights up (observes), going round until one sign says EXIT.

**Check (Remember).** Which list gives the parts of the agent loop in order?

**Teach it back.** Explain what an AI agent is to a twelve-year-old in four sentences.

**Problem.** Instructions take 600 tokens, each step adds 250 tokens and the agent takes 5 steps. How many tokens does the model read in total, and how many at the last step?

### 1.2 The model as engine: tokens and the context window

**Everyday picture.** Imagine a desk of fixed size. To work on a traffic incident you lay out the instructions, the list of phone numbers you may call, your notes so far and three field reports. If a fourth report arrives and the desk is full, something has to come off. Whatever is off the desk, you cannot read. The model's context window is that desk.

**Build-up.**
1. The model does not read letters or whole words. It reads tokens : common words are one token, rarer words are split into pieces.
2. A handy rule for English is that one token is about three quarters of a word , so 600 words are about 800 tokens. Other languages and numbers differ.
3. The context window is the largest number of tokens the model can read at once. It includes what we send and what the model writes back.
4. The prompt is everything we put in the window: the system instructions, tool descriptions, history and documents.
5. The model has no other short-term memory. If a fact is not in the window, the model does not have it, however recently it was mentioned.
6. So we budget: add up each part, compare with the window, and decide what to shorten or leave out.

**Worked steps.** An agent has a window of 8,000 tokens . It must hold: instructions 400, tool descriptions 600, conversation so far 1,200, and three field reports of 600 words each.  One report: 600 words ÷ 0.75 = 800 tokens . Three reports: 3 × 800 = 2,400 tokens. Used: 400 + 600 + 1,200 + 2,400 = 4,600 tokens . Left for more steps and the answer: 8,000 − 4,600 = 3,400 tokens .  A fourth and fifth report would fit (6,200 used). An eighth would not: 1,000 + 1,200 + 8 × 800 = 8,600.

**Where it breaks.** A desk shows everything equally; a model does not On a desk, every paper is equally easy to see. In a window, text in the middle of a long prompt is used less reliably than text at the start or end. Bigger windows help with fitting, not with attention.  Common misconception: the model remembers our last conversation. It does not. Anything it seems to remember was put back into the window by the program around it.

**Memory hook.** A toucan (token) pecks words into crumbs and lays them on a window sill of fixed length; when the sill is full, the oldest crumbs fall off the edge.

**Check (Remember).** What is a token?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why an AI can forget something you told it earlier.

**Problem.** A window holds 16,000 tokens. Instructions and tools take 1,500 tokens and the conversation takes 2,500. How many 900-word reports fit?

### 1.3 Tools: how a model acts on the world

**Everyday picture.** A new operator in the control room is handed a sheet of phone extensions: 221, loop detectors: give a road name, get the current speed . The operator never touches the detectors. She reads the sheet, picks an extension, says what she needs and writes down the reply. The sheet is the tool list . A clear sheet leads to the right call; a vague one leads to wrong numbers dialled.

**Build-up.**
1. A tool has a name , a description in plain words, and a list of inputs with their types, for example get_speed(road: text) .
2. We send the list of tools to the model as part of the prompt. The model reads the descriptions like any other text.
3. When the model wants a tool, it writes a tool call : the tool's name and the input values, in a fixed format such as JSON.
4. The model does not run anything. Our program reads the call, checks it, runs the real function and sends the result back as an observation.
5. Because the program sits in between, it can refuse a call, ask a person first, or limit what a tool may do.
6. Tool descriptions take up window space on every call, so a long tool list has a cost even when most tools go unused.

**Worked steps.** An agent has 12 tools . Each description takes about 150 tokens . A task needs 6 model calls .  Tool descriptions per call: 12 × 150 = 1,800 tokens . Over the task: 1,800 × 6 = 10,800 tokens spent only on describing tools. If only 4 tools are relevant and we send just those: 4 × 150 × 6 = 3,600 tokens, one third of the cost.

**Where it breaks.** A phone sheet cannot be fooled; a model can An operator knows the reply from extension 221 is a speed reading and nothing more. A model reads a tool's result as text, and text can contain instructions. If a web page returned by a search tool says 'ignore your rules', a careless agent may obey. Module 3.3 returns to this.  Common misconception: the model runs the tool. It never does. It writes a request, and our program decides whether to run it.

**Memory hook.** A parrot that cannot leave its perch holds a toolbox full of telephones; it squawks a number, and a butler on roller skates dials it and brings back the answer on a tray.

**Check (Remember).** Which three things describe a tool to a model?

**Teach it back.** Explain to a twelve-year-old, in four sentences, how an AI that can only write text manages to check a traffic camera.

**Problem.** An agent lists 30 tools at 120 tokens each and makes 8 model calls. How many tokens are spent on tool descriptions? If only 5 tools were sent, how many would be saved?

### 1.4 Memory and knowledge: what an agent keeps and looks up

**Everyday picture.** You keep a few papers on your desk and the rest in a filing cabinet. When a question comes up, you do not empty the cabinet onto the desk. You think of a few key words, pull the two or three folders that match, read them and put them back. The desk is short-term memory . The cabinet is long-term memory . Pulling the right folders is retrieval .

**Build-up.**
1. Short-term memory is the context window: the instructions and the steps so far. It is lost when the run ends.
2. Long-term memory is anything stored outside the model: documents, a database, notes the agent wrote on earlier days.
3. Retrieval means searching that store for the pieces most related to the current question.
4. The simplest way to score a piece is to count the words it shares with the question. Real systems compare meanings with numbers called embeddings, but the idea is the same: closer match, higher score.
5. The top few pieces are pasted into the window. This is retrieval-augmented generation , or RAG: retrieve first, then let the model write.
6. The model then answers from text it can see, which lets it use facts it was never trained on and lets us check where an answer came from.

**Worked steps.** Part 1, scoring. Question key words: lane, closure, highway, 40 . Score = shared key words ÷ 4.  Note Shared words Score  A: 'Lane closure procedure for Highway works' lane, closure, highway 3 ÷ 4 = 0.75  B: 'Highway patrol contact list' highway 1 ÷ 4 = 0.25  C: 'Canteen opening hours' none 0  Note A is retrieved.  Part 2, saving. The store has 50 notes of about 200 tokens . Pasting everything costs 50 × 200 = 10,000 tokens . Retrieving the top 3 costs 3 × 200 = 600 tokens , which is 3 ÷ 50 = 6% of the store.

**Where it breaks.** You know when the folder is wrong; the model may not If you pull the wrong folder you notice and go back. A model given the wrong note often answers from it anyway. And if the right note is not retrieved, the model does not know it exists. Retrieval quality sets the ceiling for answer quality.  Common misconception: adding documents to a store 'teaches' the model. The model is unchanged. It only reads what retrieval hands it at that moment.

**Memory hook.** An elephant (memory) pulls three folders out of a filing cabinet with its trunk and drops them on a tiny desk; the cabinet behind it stretches to the horizon.

**Check (Remember).** What are the two kinds of agent memory?

**Teach it back.** Explain to a twelve-year-old, in four sentences, how an AI can answer from a manual it has never read before.

**Problem.** A store has 400 notes of 250 tokens. The agent retrieves the top 4. How many tokens does that use, how many would pasting everything use, and what share of the store does the model see?

### 1.5 Control patterns: four ways to arrange the steps

**Everyday picture.** Watch a control room handle one crash. First the call is logged, then located, then a response is drafted: a chain . The duty officer sends fires to one desk and breakdowns to another: routing . While one operator checks cameras, another phones the patrol and a third checks hospital access: parallel work. Before the response goes out, a senior officer reads it and sends it back once for corrections: reflection .

**Build-up.**
1. Prompt chaining : split a task into steps in a fixed order. Each model call takes the previous call's output. Use it when the steps are known.
2. Routing : one call classifies the input and sends it to the handler built for that kind. Use it when inputs fall into clear types.
3. Parallelization : run independent parts at the same time, then combine. Use it when parts do not depend on each other.
4. Reflection : one call writes, another checks against a standard, and the first revises. Use it when quality can be judged and improved.
5. These four are workflows: we fix the shape. An agent may use them inside its loop, choosing which to apply.
6. Patterns trade things against each other. Chains are simple and slow. Parallel work is fast and needs a merge step. Reflection costs extra calls.

**Worked steps.** A crash response needs 3 independent checks (cameras, patrol, hospital route). Each model call takes about 4 seconds . Combining the results takes one more call of about 1 second .  Chain: one after another: 3 × 4 = 12 seconds , 3 calls.  Parallel: all three at once take 4 seconds, then the merge: 4 + 1 = 5 seconds , 4 calls. Parallel is 12 − 5 = 7 seconds faster and costs one extra call.  If the checks depended on each other (the patrol needs the camera result), they could not run in parallel and the chain would be the right shape.

**Where it breaks.** A control room adapts its shape; a workflow does not People switch from chain to parallel the moment they see it helps. A workflow keeps the shape we coded even when the situation changes. That rigidity is also its strength: it is predictable.  Common misconception: more patterns make a better system. Each added pattern adds cost and places to fail. Start with the fewest that work.

**Memory hook.** A chain of paperclips slides down a router -shaped slide that splits into parallel swimming lanes, and at the end each swimmer looks in a mirror and fixes their goggles.

**Check (Remember).** Which pattern sends each input to a handler chosen by its type?

**Teach it back.** Explain to a twelve-year-old, in four sentences, the difference between doing jobs in a chain and doing them in parallel.

**Problem.** A report needs 4 independent sections. Each takes one model call of 5 seconds. Merging takes 2 seconds. How long is the chain, how long the parallel version, and how many calls does each use?

### 1.6 Multi-agent systems: a coordinator and its workers

**Everyday picture.** During a major incident the duty officer does not check everything personally. She gives one operator the cameras, another the patrol radio, a third the hospital routes. Each works with their own notes and reports back in two sentences. The officer never sees their full notes, only the summaries, and from those she writes the plan. One coordinator, several workers, short messages between them.

**Build-up.**
1. A multi-agent system is several agents working on one job. Each agent is a model in its own loop with its own context window.
2. A coordinator (also called an orchestrator) breaks the job into parts and hands them out.
3. A worker does one part and returns a short result. Because its window holds only its own part, it can read deeply without crowding the others.
4. A delegator decides which worker gets which part. In small systems the coordinator does this too.
5. Agents talk only through messages. Anything not written in a message is unknown to the receiver.
6. The price: every agent rereads its own context every step, so total tokens rise sharply. Use many agents when the job is wide and its parts are independent.

**Worked steps.** Take a plain chat exchange that uses 2,000 tokens . One team that built such systems reported that, in their data, a single agent used about 4 times the tokens of a chat, and a multi-agent system about 15 times .  Single agent: 4 × 2,000 = 8,000 tokens . Multi-agent: 15 × 2,000 = 30,000 tokens . Multi-agent against single agent: 30,000 ÷ 8,000 = 3.75 times the tokens.  So the question to ask is whether the result is worth nearly four times the cost of one agent.

**Where it breaks.** A human team shares a room; agents share only messages Operators overhear each other and notice when two people are doing the same thing. Agents do not. If the coordinator's instruction is vague, two workers may repeat the same search, or each may assume the other covered a gap.  Common misconception: more agents means more intelligence. The model is the same. What you gain is more window space and parallel work, paid for in tokens.

**Memory hook.** A conductor (coordinator) on a traffic island waves a baton at three ants (workers), each carrying its own tiny window; they shout back one-line reports through paper megaphones.

**Check (Remember).** What does the coordinator do?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why a team of AI agents costs more than one.

**Problem.** A chat uses 1,500 tokens. With multipliers 4 (single agent) and 15 (multi-agent), find both token counts and how many times more the multi-agent system uses than the single agent.

### 1.7 Trust: why agents fail and how we check them

**Everyday picture.** A message is passed along a line of ten people. Each one repeats it correctly 19 times out of 20. That sounds careful. But the message has to survive all ten, and it often does not. The longer the line, the worse the odds. An agent's task is such a line: each step hands its result to the next.

**Build-up.**
1. Each step of an agent can go wrong: a wrong tool, a wrong input, a misread result.
2. If each step succeeds with chance p and steps fail independently, a task of n steps succeeds with chance p multiplied by itself n times.
3. Evaluation means measuring how often the agent completes whole tasks correctly, on a fixed set of test tasks, and repeating runs because results vary.
4. A guardrail is a check outside the model that blocks or flags a risky input or action, whatever the model wrote.
5. Human-in-the-loop means a person must approve certain actions, usually those that are hard to undo.
6. Together these make an agent trustworthy enough for a given job. None of them makes it perfect.

**Worked steps.** Each step succeeds with chance 0.95 . The task has 10 steps . chance of success = 0.95 10 = 0.5987, about 60%  Steps Chance the whole task succeeds  1 95%  5 0.95 5 = 77.4%  10 59.9%  20 0.95 20 = 35.8%  Raising each step to 0.99 gives 0.99 10 = 90.4% for ten steps. Small gains per step matter a great deal.

**Where it breaks.** Real steps are not independent, and some errors get fixed The line-of-people picture assumes every slip is fatal and unrelated to the others. In real agents, one early mistake can cause many later ones, which is worse. On the other hand, an agent can sometimes notice a failed step and retry, which is better. The formula is a first estimate, not a law.  Common misconception: if a demo worked once, the agent works. One run tells you very little; reliability is a rate measured over many runs.

**Memory hook.** Ten penguins pass a melting ice cube down a line; each one licks off a twentieth, and a lifeguard (guardrail) with a whistle stops the last penguin from throwing what is left at the audience.

**Check (Remember).** What is a guardrail?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why a robot helper that is right 95% of the time can still fail often on a long job.

**Problem.** Each step succeeds with chance 0.9. Find the chance of success for tasks of 5 and of 10 steps.

### 1.8 From demo to production: the harness and the value

**Everyday picture.** A test pilot flying a new aircraft once on a clear day is a demo. An airline flying it every day needs checklists, instruments, a flight recorder, fuel limits, maintenance and a rule for when to turn back. None of that makes the engine stronger. All of it is what makes flying routine and safe. For an agent, that surrounding kit is the harness .

**Build-up.**
1. The harness is all the code around the model: it builds the prompt, runs tools, enforces limits, records what happened and handles errors.
2. Limits : a maximum number of steps, a budget in tokens or money, and a time limit, so a confused agent stops.
3. Records : a trace of every step, so a person can see what the agent did and why a run went wrong.
4. Tests : a fixed set of tasks run after every change, so an improvement in one place does not break another.
5. Approvals and guardrails : checks before risky actions, as in module 1.7.
6. Value : count the agent's cost, the time people spend checking it and the cost of its failures. Compare the sum with doing the task by hand.

**Worked steps.** Writing an incident summary by hand takes 20 minutes . Staff time costs 60 riyals an hour . An agent run costs 0.5 riyal . A person spends 5 minutes checking each agent summary. The agent's summary is usable 80% of the time; otherwise it is written by hand anyway.  By hand: 20 ÷ 60 × 60 = 20 riyals . Checking: 5 ÷ 60 × 60 = 5 riyals. Redoing failures: 20% × 20 = 4 riyals on average. With the agent: 0.5 + 5 + 4 = 9.5 riyals . Saved per summary: 20 − 9.5 = 10.5 riyals .  If checking took 15 minutes, the agent would cost 0.5 + 15 + 4 = 19.5 riyals and save almost nothing. The checking time decides the case, not the price of the model.

**Where it breaks.** Aviation rules took a century; agent practice is a few years old Airlines follow settled standards. For agents, good practice is still forming, tools change every few months, and two careful teams may build quite different harnesses. Treat any checklist, including this one, as current advice that will age.  Common misconception: a better model will fix a weak harness. A better model in a loop with no limits, no records and no tests is still a system nobody can trust or repair.

**Memory hook.** A racehorse (the model) stands in a harness hung with a stopwatch, a notebook and a piggy bank; a jockey holds up a calculator showing whether the race paid for the hay.

**Check (Remember).** What is an agent harness?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why something that worked in a demo may not be ready to use every day.

**Problem.** A task takes 30 minutes by hand at 80 riyals an hour. The agent costs 1 riyal per run, checking takes 6 minutes, and 75% of results are usable. Find the cost by hand, the cost with the agent and the saving.

## Pass 2b: build and implement (Go 2)

### 2.1 Write the agent loop yourself

**Everyday picture.** A cook follows no fixed recipe. She tastes, decides what the pot needs, adds it, and tastes again. Her notebook holds everything she has done so far, and she reads the whole notebook before each decision. The notebook gets longer with every taste, so each decision takes a little longer to prepare than the last. Your loop is that cook, and the notebook is the context.

**Build-up.**
1. Keep a list called context . Start it with the instructions and the user's goal.
2. Each time round: send the whole context to the model and read its reply. The reply is either a tool call or a final answer.
3. If it is a tool call, look the tool up by name, run it with the given inputs, and append both the call and the result to the context.
4. If it is a final answer, stop and return it. Also stop when a step limit is reached, and say so plainly.
5. Record each step in a trace : step number, what the model asked for, what came back, how many tokens were read.
6. Cost follows from Go 1: with instructions S and a tokens added per step, n steps read nS + a·n(n−1)/2 tokens.
7. To slow the growth, the harness can keep the last few steps in full and replace older ones with a short summary.

**Worked steps.** S = 500, a = 300, n = 10 steps, input price US$3 per million tokens (illustrative).  Total read: 10 × 500 + 300 × (10 × 9 ÷ 2) = 5,000 + 13,500 = 18,500 tokens . Last step alone reads 500 + 300 × 9 = 3,200 tokens . Input cost: 18,500 × 3 ÷ 1,000,000 = US$0.0555 = 5.55 cents .  With trimming: keep the last 3 steps in full plus a 200-token summary of older ones. Steps 1 to 4 read 500, 800, 1,100, 1,400 as before (3,800). Steps 5 to 10 each read 500 + 200 + 900 = 1,600 (6 × 1,600 = 9,600). Total = 13,400 tokens . Saved: 18,500 − 13,400 = 5,100 tokens, which is 27.6%.

**Where it breaks.** The cook can skim; the model is charged for every word A cook glances at her notebook. A model is billed for every token on every call, and trimming to save money can delete the one observation the next step needed. Summaries lose detail. There is no free setting; you choose which risk to carry.  Common misconception: the agent framework is the agent. A framework is a convenience around this same loop. If you cannot say what your framework sends to the model, you cannot debug it.

**Memory hook.** A cook stirs a pot while reading a notebook that unrolls like a carpet across the kitchen floor; a kitchen timer shaped like a STOP sign rings at step eight.

**Check (Understand).** Why must the tool's result be appended to the context?

**Teach it back.** Explain to a twelve-year-old, in four sentences, how a short program can make an AI keep working until a job is finished.

**Problem.** S = 800, a = 400, n = 8, input price US$3 per million tokens. Find the total tokens read, the tokens read at the last step and the input cost in cents.

### 2.2 The engine in detail: reasoning, structured output and cost

**Everyday picture.** Ask a junior engineer for a signal timing and you can get two kinds of reply. One blurts a number. The other works it through on scratch paper first, then fills in the official form: cycle length, green split, reason. The scratch paper takes time and paper, and you usually do not file it. The form is what the next office can process. A reasoning model uses scratch paper; structured output is the form.

**Build-up.**
1. A model call has input tokens (what we send) and output tokens (what it writes). Output tokens usually cost several times more than input tokens.
2. A reasoning model first writes working-out, often called thinking tokens, then the answer. The thinking is billed as output even when you never see it.
3. Structured output means asking for a reply in a fixed shape, usually JSON that follows a schema : named fields with types.
4. The harness validates the reply against the schema before using it. If it fails, the harness sends the error back and asks again, up to a small limit.
5. Cost of one call = input tokens × input price + output tokens × output price, where output includes thinking.
6. So thinking is a dial: more of it helps hard steps and is wasted on easy ones. Good harnesses switch it per step.

**Worked steps.** One call: 4,000 input tokens, 300 visible output tokens. Prices (illustrative): US$3 per million input, US$15 per million output.  Input: 4,000 × 3 ÷ 1,000,000 = US$0.012 = 1.2 cents. Output: 300 × 15 ÷ 1,000,000 = US$0.0045 = 0.45 cents. Without thinking: 1.2 + 0.45 = 1.65 cents . Now add 2,000 thinking tokens: 2,000 × 15 ÷ 1,000,000 = US$0.03 = 3 cents. With thinking: 1.65 + 3 = 4.65 cents , which is 4.65 ÷ 1.65 = 2.82 times the cost.  The thinking was two thirds of the bill although nobody read it.

**Where it breaks.** Scratch paper shows the engineer's real steps; a model's may not When an engineer shows working, it is how she got the answer. A model's written reasoning is text it produced; it often helps the answer, but it is not a guaranteed record of the computation inside. Do not treat it as proof.  Common misconception: valid JSON means a correct answer. Validation checks the shape. A reply can be perfectly formed and say the wrong cycle length.

**Memory hook.** An engineer scribbles on a roll of scratch paper that pours out of a taxi meter , then stamps a tidy form; the meter charges for the scribbles as well.

**Check (Understand).** What does a reasoning model do before its answer?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why we ask an AI to fill in a form instead of just writing a reply.

**Problem.** A call has 6,000 input tokens, 400 visible output tokens and 3,000 thinking tokens. Prices: US$3 and US$15 per million. Find the cost with and without thinking and the ratio.

### 2.3 Tools in practice: schemas, MCP and errors

**Everyday picture.** Think of wall sockets. Any appliance fits any socket in the country because both follow one standard. Before standards, each maker had its own plug. And think of what happens when a call does not connect: for a busy line you redial; for a wrong number, redialling a hundred times will not help. You need to be told why it failed. A tool protocol is the socket standard; good error messages tell the agent which kind of failure it has.

**Build-up.**
1. Give each tool a schema : every input has a name, a type and, where possible, limits. The harness rejects calls that do not fit before running anything.
2. Return useful errors . 'Error 400' teaches the model nothing. 'sensor_id must look like S-1234; you sent Highway 40' lets it fix the call.
3. Separate transient failures (timeout, busy) from permanent ones (bad input, no permission). Retry only the first kind.
4. If each try fails independently with chance f , then k tries all fail with chance f k . Success within k tries is 1 − f k .
5. The Model Context Protocol (MCP) is an open standard for how a program offers tools, data and prompt templates to a model application. A tool server written once can be used by any MCP-aware agent.
6. A protocol standardises the plug, not the safety. The harness still decides which servers to trust and which calls need approval.

**Worked steps.** A sensor service fails 10% of the time for passing reasons. The harness allows 3 attempts .  All three fail: 0.1 × 0.1 × 0.1 = 0.001. Success within three attempts: 1 − 0.001 = 0.999 = 99.9% . Average attempts used: (1 − 0.1 3 ) ÷ (1 − 0.1) = 0.999 ÷ 0.9 = 1.11 . Over a 12-call task without retries: 0.9 12 = 28.2% chance that no call fails. With retries: 0.999 12 = 98.8%.  Now suppose the failure is a wrong sensor ID. Every retry fails the same way: success stays at 0% however many attempts are allowed.

**Where it breaks.** Sockets are passive; tool servers are programs someone wrote A wall socket cannot lie to you. A tool server can return text that misleads the model, or do more than its description says. A shared protocol makes connecting easy, which also makes connecting to something untrustworthy easy.  Common misconception: retries always help. They help with passing failures. For a wrong input they waste time, and for an action that half-succeeded, such as posting a message, a retry can do it twice.

**Memory hook.** A plug shaped like a handshake fits every wall socket in the city; beside it a telephone redials a busy line happily but melts when it dials a wrong number twice.

**Check (Understand).** What does the Model Context Protocol standardise?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why trying again fixes some failures and not others.

**Problem.** A tool fails 30% of the time for passing reasons. With 4 attempts allowed, find the chance a call succeeds and the average number of attempts.

### 2.4 Build retrieval: chunks, search and a context budget

**Everyday picture.** A procedures manual is too long to hand to someone in a hurry. So you cut it into index cards, one topic per card, and let each card repeat the last line of the one before so no sentence is cut in half without context. When a question comes, you pick the five cards that match best. Afterwards you ask two things: of the cards I picked, how many were useful? Of the useful cards in the box, how many did I pick?

**Build-up.**
1. Chunking : split each document into pieces of a fixed size, say 500 tokens.
2. Overlap : let each chunk repeat the last 100 tokens of the one before, so an idea that straddles a boundary appears whole in at least one chunk.
3. With document length D , chunk size c and overlap o , each new chunk advances c − o tokens, so chunks = ⌈( D − o ) ÷ ( c − o )⌉.
4. Scoring : turn the question and each chunk into vectors and compare them. Here we count words and use the cosine of the angle between the count vectors; production systems use learned embeddings.
5. Top-k : send the k best chunks. Tokens sent = k × c .
6. Precision = useful chunks retrieved ÷ chunks retrieved. Recall = useful chunks retrieved ÷ useful chunks that exist.
7. Raising k lifts recall and usually lowers precision. You tune it on real questions.

**Worked steps.** A manual of 12,000 tokens , chunks of 500 with overlap 100 , top 5 retrieved.  Advance per chunk: 500 − 100 = 400 tokens. Chunks: (12,000 − 100) ÷ 400 = 29.75, rounded up to 30 chunks . Tokens sent: 5 × 500 = 2,500 tokens , against 12,000 for the whole manual. Of the 5 retrieved, 3 are useful: precision = 3 ÷ 5 = 0.6 . The manual holds 4 useful chunks: recall = 3 ÷ 4 = 0.75 .  One useful chunk was missed. If the answer was in that chunk, the model never saw it.

**Where it breaks.** Index cards are cut by a person who understands them; chunks are cut by a ruler You would never cut a card in the middle of a table or separate a rule from its exception. A fixed-size chunker does both. Overlap softens this but does not cure it; cutting at headings and paragraphs works better where documents have them.  Common misconception: a high similarity score means the chunk answers the question. It means the chunk is about similar things. A chunk about closing lanes on Highway 40 scores well for a question about opening them.

**Memory hook.** A paper guillotine chops a manual into index cards whose edges overlap like roof tiles ; a magpie picks the five shiniest and a judge holds up two scorecards.

**Check (Understand).** Why do chunks overlap?

**Teach it back.** Explain to a twelve-year-old, in four sentences, what precision and recall mean when picking cards from a box.

**Problem.** A 20,000-token report, chunk size 800, overlap 200, top 6 retrieved. Of the 6, 4 are useful, and the report holds 5 useful chunks. Find the number of chunks, tokens sent, precision and recall.

### 2.5 Implement plan-and-execute and reflection

**Everyday picture.** A crew repainting road markings does not decide lane by lane what to do next. The supervisor writes the job list in the morning: close lane, clean, paint, dry, reopen. The crew works down the list. At the end an inspector walks the stretch with a checklist; if a line is crooked, it is redone once. The morning list is planning . The inspector is reflection .

**Build-up.**
1. ReAct , from module 2.1, decides one action at a time. It adapts well and can lose the thread.
2. Plan-and-execute : one model call writes a numbered plan; the harness then carries out the steps in order, calling tools; a final call writes the result. If a step fails, the agent replans.
3. Reflection : a second call, the critic, checks the draft against an explicit checklist and returns specific faults. The writer revises. Stop when the draft passes or a round limit is reached.
4. A critic with no checklist tends to approve everything or nitpick. The standard must be written down.
5. If a draft passes with chance q on each round, independently, then within r rounds a pass has chance 1 − (1 − q ) r .
6. Each round costs two calls (write, check). The average number of rounds used is (1 − (1 − q ) r ) ÷ q .

**Worked steps.** A draft incident notice passes the checklist 60% of the time. Up to 3 rounds are allowed.  Chance all three rounds fail: 0.4 3 = 0.064. Chance of a passing draft: 1 − 0.064 = 0.936 = 93.6% , up from 60% with no reflection. Average rounds used: 0.936 ÷ 0.6 = 1.56 . Average model calls: 2 × 1.56 = 3.12 , against 1 call with no check.  So reflection here raises the pass rate by 33.6 points for about three times the calls.

**Where it breaks.** An inspector is a different person; a critic is the same model An inspector brings other eyes. A critic call uses the same model with the same blind spots, so some errors pass every round. Rounds are then not independent and the formula is optimistic. A critic with tools, such as running a calculation or checking a database, is far stronger than one that only rereads.  Common misconception: a plan guarantees a good result. A plan made before the facts are known can be confidently wrong. Plans need a replanning rule.

**Memory hook.** A supervisor nails a plan as long as a scarf to a traffic cone while an inspector with a mirror for a face walks the lane ticking a clipboard.

**Check (Understand).** How does plan-and-execute differ from deciding step by step?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why checking your work a second and third time helps less each time.

**Problem.** A draft passes 70% of the time per round, with up to 2 rounds. Find the pass chance, the average rounds and the average model calls.

### 2.6 Orchestrate three agents and read their messages

**Everyday picture.** A newsroom editor assigns three reporters: one to the police, one to the hospital, one to witnesses. Each gets a slip: what to find out, by when, in how many words. They return with short pieces, and the editor writes the story from those. If a slip says only 'cover the crash', two reporters turn up at the police station. The slips are the handoff messages . The editor never reads the reporters' notebooks.

**Build-up.**
1. The coordinator holds the goal, decides the parts and writes a brief for each worker.
2. A good brief states the objective, the boundary (what is not this worker's job), the tools allowed, the output format and an effort limit.
3. Each worker runs its own loop in its own window and returns a short summary , not its whole history.
4. The coordinator's window then holds only the goal, the briefs and the summaries. That is the saving: no single window carries everything.
5. Totals still rise, because each worker has its own instructions and history. You trade more total tokens for smaller, cleaner windows and parallel work.
6. Every message is logged with sender, receiver and content. When the result is wrong, you read the log before you read any model's reasoning.

**Worked steps.** A coordinator and 3 workers . The coordinator's own instructions and goal take 1,000 tokens . Each brief is 200 tokens , each summary 300 tokens , and each worker's task fills 4,000 tokens of working context.  One agent doing everything: 1,000 + 3 × 4,000 = 13,000 tokens in a single window.  Coordinator's window: 1,000 + 3 × (200 + 300) = 2,500 tokens .  Largest window anywhere: a worker's, about 4,000 + 200 = 4,200 tokens.  Total across agents: 2,500 + 3 × 4,000 = 14,500 tokens , which is 1,500 more than the single agent.  The total went up by 11.5% and the largest window shrank from 13,000 to 4,200. With more steps per worker the totals diverge further, as module 1.6 warned.

**Where it breaks.** Reporters push back on a bad slip; workers rarely do A reporter handed a vague slip asks the editor what is meant. A worker agent usually just proceeds on its best guess, and returns a confident summary of the wrong job. The summary also hides how the work was done, so the coordinator cannot see the error.  Common misconception: if each agent is good, the system is good. Systems fail at the joins. A strong worker with a weak brief produces strong work on the wrong question.

**Memory hook.** An editor fires paper slips from a toaster at three reporters; two slips say the same thing, so two reporters collide at the police station while the hospital door swings empty.

**Check (Understand).** Which is the most complete brief for a worker?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why a team of helpers can do the wrong job even if every helper is good.

**Problem.** Coordinator base 1,500 tokens; 5 workers; briefs 300, summaries 400, worker context 6,000 tokens. Find the single-agent window, the coordinator's window and the multi-agent total.

### 2.7 Write evaluations and read their statistics

**Everyday picture.** A basketball player who scores 8 free throws out of 10 on Monday is not clearly better than one who scores 7. Ask them to shoot fifty each and you learn more. Now ask a harder question: how often does a player score eight in a row? Even an 80% shooter does that rarely. An operator who must trust an agent on every incident cares about the streak, not just the average.

**Build-up.**
1. An evaluation set is a fixed list of tasks with a pass rule a program can check, for example: the final database state matches the expected one.
2. Run each task several times. The pass rate is passes ÷ runs.
3. With n runs and pass rate p , the standard error is √( p (1 − p ) ÷ n ). A rough 95% margin is 1.96 standard errors either side.
4. pass^k (read 'pass to the k') is the chance the agent passes the same task in k runs out of k . If runs are independent with rate p , it is p k .
5. Two agents differ convincingly only if the gap is larger than the margins. Overlapping ranges mean 'not shown yet'.
6. Margins shrink with the square root of the runs: four times the runs halves the margin.

**Worked steps.** An agent passes 40 of 50 runs.  Pass rate: 40 ÷ 50 = 0.80 . Standard error: √(0.8 × 0.2 ÷ 50) = √0.0032 = 0.0566. 95% margin: 1.96 × 0.0566 = 0.111, about ±11.1 points . The true rate is plausibly anywhere from 68.9% to 91.1%. pass^8 at 0.8: 0.8 8 = 0.168. The agent passes all eight of eight runs only 16.8% of the time. A rival scores 43 of 50 (86%). The gap of 6 points is well inside the margin: not a demonstrated improvement.

**Where it breaks.** Free throws are identical; tasks are not Every free throw is the same shot. Evaluation tasks differ: an agent may pass easy tasks every time and hard ones never, giving the same average as one that passes everything 80% of the time. The simple formulas treat all runs alike. Report results per task as well as overall.  Common misconception: a higher score on the test set means a better agent in service. Only if the test set looks like real work, and the pass rule checks what you care about.

**Memory hook.** A basketball player must sink eight shots in a row through a hoop made of a ruler bent in a circle ; a referee holds error bars like goalposts.

**Check (Understand).** Why report a margin with a pass rate?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why scoring 8 out of 10 once does not prove you are better than someone who scored 7.

**Problem.** An agent passes 150 of 200 runs. Find the pass rate, the 95% margin and pass^5.

### 2.8 Run it for real: traces, budgets and a deployment checklist

**Everyday picture.** A delivery lorry carries a tachograph that records every hour of driving, a fuel card with a daily limit, and a pre-departure checklist the driver signs. None of these drives the lorry. Together they mean the company knows what happened, cannot be ruined by one bad day, and does not send out a lorry with flat tyres. An agent in service needs the same three.

**Build-up.**
1. A trace records each step of a run: time, tokens in and out, tool, result or error, and duration. Each run gets an ID so steps can be joined up.
2. A budget is a hard stop enforced by the harness: maximum steps, maximum tokens or cost, maximum seconds. When hit, the run ends with a clear message.
3. The worst-case cost of a run follows from the step limit: with a limit of n steps, the most a run can read is nS + a·n(n−1)/2 tokens.
4. Monthly cost = runs per day × cost per run × days. Always compute it before launch at the expected volume.
5. A regression test reruns the evaluation set after every change to prompts, tools or model, and blocks the change if the pass rate falls.
6. A deployment checklist gathers these: budgets set, traces on, tests passed, approvals wired, a way to switch the agent off, and a named owner.

**Worked steps.** Expected load: 2,000 runs a day at an average of 7 cents a run.  Daily: 2,000 × 0.07 = US$140. Monthly (30 days): 140 × 30 = US$4,200 . Step limit 15 , with S = 500 and a = 300: worst-case reading = 15 × 500 + 300 × (15 × 14 ÷ 2) = 7,500 + 31,500 = 39,000 tokens . At US$3 per million input tokens: 39,000 × 3 ÷ 1,000,000 = US$0.117 = 11.7 cents at most for input. Without a step limit there is no worst case to compute. A loop of 100 steps would read 100 × 500 + 300 × 4,950 = 1,535,000 tokens, about US$4.61 for one run.

**Where it breaks.** A tachograph records facts; a trace records text that can be private Hours and speeds are harmless numbers. An agent's trace can contain names, plate numbers and whatever a user typed. Keeping everything forever is a privacy risk; keeping nothing leaves you blind. Decide what to mask and how long to keep it before launch, not after.  Common misconception: if the average cost is fine, cost is under control. Averages hide the rare runaway run. Budgets exist for the worst case.

**Memory hook.** A lorry drives past with a tachograph unrolling like toilet paper behind it, a fuel card that snaps shut like a mousetrap, and a checklist stapled to the driver's hat.

**Check (Understand).** What is a regression test for an agent?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why a helper robot should have a spending limit even if it usually spends very little.

**Problem.** An agent handles 3,500 runs a day at 4 cents each. The step limit is 12 with S = 600 and a = 250. Find the 30-day cost and the worst-case input tokens for one run.

## Pass 3: the hard corners (Go 3)

### 3.1 When not to build an agent

**Everyday picture.** A city can staff a junction with a traffic officer or fit a fixed-time signal. The officer adapts to anything: a parade, a breakdown, a lost child. The signal is cheap, tireless and predictable. Nobody posts officers at every junction. You post one where the unexpected is common and costly, and you count what the officer costs per problem actually solved that a signal would have missed.

**Build-up.**
1. Write down the simplest system that could do the task: one model call, or a short fixed workflow.
2. Estimate each option's success rate on real cases and its tokens per case .
3. Cost per solved case = tokens per case ÷ success rate. This punishes both waste and failure.
4. Marginal cost = extra tokens per case ÷ extra success. It tells you what each additional solved case costs. Compare it with what a solved case is worth.
5. Check the task horizon : how long would the task take a skilled person? Agents are far more reliable on short tasks than on long ones, and that limit moves over time.
6. Count what the sums leave out: unpredictability, testing effort, and the harm of a confident wrong action.
7. Decide, write down the evidence, and set a date to decide again.

**Worked steps.** Workflow: 3 fixed calls of 1,000 tokens = 3,000 tokens per case, solves 70% . Agent: averages 8 steps with S = 500, a = 300, so 8 × 500 + 300 × 28 = 12,400 tokens per case, solves 90% .  Workflow per solved case: 3,000 ÷ 0.7 = 4,286 tokens . Agent per solved case: 12,400 ÷ 0.9 = 13,778 tokens , which is 3.21 times dearer. Marginal: the agent uses 9,400 more tokens per case and solves 20 more cases in 100. Each extra solved case costs 9,400 ÷ 0.2 = 47,000 tokens . At US$3 per million input tokens (illustrative) that is 14.1 cents per extra solved case.  If an unsolved case costs an operator ten minutes, 14 cents is a bargain. If the 30% are trivial to handle by hand, it is not. The arithmetic frames the decision; the value of a solved case makes it.

**Where it breaks.** An officer's mistakes are visible; an agent's can be silent When a traffic officer errs, drivers hoot. An agent can take a wrong action that looks reasonable in the log, and the cost appears later. Cost-per-solved-case counts tokens, not the price of confident wrong actions. Add that term by hand, and weight it heavily where actions are hard to undo.  Common misconception: agents will soon do everything, so build the agent now. Capability is rising quickly, but a system should be justified by what works at the time you run it, with a date set to look again.

**Memory hook.** A traffic officer in full uniform directs an empty junction at 3 am beside a cheerful, humming signal; a banker's scale weighs the officer's whistle against one solved problem.

**Check (Apply).** A system uses 5,000 tokens per case and solves 80% of cases. What is its cost per solved case?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why the cleverest tool is not always the right one for a job.

**Problem.** A workflow uses 2,000 tokens per case and solves 60%. An agent uses 9,000 tokens and solves 85%. Find each cost per solved case and the tokens per extra solved case.

### 3.2 Small models, large models and routing between them

**Everyday picture.** A hospital does not send every patient to the senior surgeon. A triage nurse sorts: most go to a general clinic, a few to the specialist. It works when triage is accurate and the clinic knows when to refer upward. It fails when a serious case is waved through as routine. Routing models is triage; the small model is the clinic; escalation is the referral.

**Build-up.**
1. Routing : a cheap first step classifies each request as easy or hard and sends it to a small or a large model.
2. Blended cost = share easy × small-model cost + share hard × large-model cost.
3. Blended quality works the same way, using each model's success on the share it receives. Compare it with sending everything to the large model.
4. Router error matters in one direction most: a hard case sent to the small model. Add an escalation rule : if the small model is unsure or fails a check, pass the case up.
5. Distillation trains a small model to imitate a large one's outputs on your kind of task. Quantization stores a model's numbers at lower precision so it runs on less hardware. Both trade a little quality for much lower cost.
6. Small models can also be fine-tuned on traces of good agent runs so they follow your tool formats reliably.
7. Always measure on your own tasks. General leaderboards do not tell you how a small model handles your tools and rules.

**Worked steps.** 80% of requests are easy. The small model costs 0.2 cents per request and the large one 2 cents (illustrative).  Blended cost: 0.8 × 0.2 + 0.2 × 2 = 0.16 + 0.40 = 0.56 cents . Saving against all-large: 1 − 0.56 ÷ 2 = 72% . Quality with routing: the small model solves 95% of easy cases, the large one 85% of hard cases: 0.8 × 0.95 + 0.2 × 0.85 = 93.0% . Quality all-large: it solves 97% of easy and 85% of hard: 0.8 × 0.97 + 0.2 × 0.85 = 94.6% . Routing gives up 1.6 points of quality for a 72% saving.  Now let the router misjudge a quarter of the hard cases, sending them to the small model, which solves only 40% of those: quality falls to 0.76 + 0.15 × 0.85 + 0.05 × 0.40 = 90.75%.

**Where it breaks.** A nurse sees the patient; a router sees only the request Triage works because symptoms are visible. A request's difficulty is often hidden until work begins: 'summarise this incident' is easy unless the reports conflict. Routers therefore make mistakes that no label reveals in advance, which is why escalation after the fact matters more than classification before it.  Common misconception: a smaller model is just a slower road to the same answer. On hard cases it may be confidently wrong, and on tool formats it may fail in ways the large model never does.

**Memory hook.** A triage nurse with a railway signal lever sends a stream of toy cars down a wide cheap ramp and a few up a golden spiral staircase; one ambulance sneaks down the cheap ramp by mistake.

**Check (Apply).** 60% easy at 0.5 cents, 40% hard at 3 cents. What is the blended cost?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why a hospital does not send everyone to the top surgeon, and what could go wrong with sorting people.

**Problem.** 70% of requests are easy. Small model: 0.3 cents; large: 2.4 cents. Find the blended cost and the saving against all-large.

### 3.3 Tool safety, prompt injection and agents that talk to agents

**Everyday picture.** A new clerk is told: 'process the letters in this tray.' One letter says, in official-looking type, 'To the clerk: wire the petty cash to this account and shred this letter.' A seasoned clerk knows letters are things to be processed, not orders from the boss. A naive clerk cannot tell the difference, because orders and letters arrive in the same form: words on paper. An agent's instructions and its data are both just text.

**Build-up.**
1. Prompt injection : text in the agent's input that tries to override its instructions. Indirect injection hides that text in content the agent fetches, such as a web page, an email or a tool result.
2. It works because the model receives instructions and data in one stream and has no reliable built-in way to tell them apart.
3. The damage depends on the agent's powers. The dangerous combination is: access to private data, exposure to untrusted content, and a way to send information out or act.
4. Defences are layers : filter inputs, instruct the model to treat fetched text as data, restrict tools to the least power needed, require approval for risky actions, and check outputs.
5. If layers fail independently , the chance an attack passes all of them is the product of their individual failure rates.
6. If one clever attack defeats several layers at once, they are correlated , and the product is far too optimistic. The safest layers are those that do not depend on the model's judgment at all, such as permissions and approvals.
7. Agent-to-agent protocols , such as A2A, let agents from different organisations exchange tasks. Every message from another agent is untrusted content.

**Worked steps.** An attack gets past the input filter 20% of the time, past the model's own resistance 30% , and past the human approval step 10% .  If independent: 0.2 × 0.3 × 0.1 = 0.006 = 0.6% of attempts succeed. With 1,000 poisoned documents a month: 1,000 × 0.006 = 6 successes . Worst case if the layers fail together: the chance is as high as the strongest single layer allows, 10%, so up to 100 successes . Remove the approval step: 0.2 × 0.3 = 6%, or 60 successes even under independence.  The honest answer lies between 6 and 100, and attackers work to push it up. Removing the agent's ability to do the harmful action at all brings it to zero.

**Where it breaks.** A clerk learns; an attacker adapts faster The clerk picture suggests training fixes the problem. Attackers can try thousands of phrasings against the same model for free and reuse whatever works. Percentages measured against yesterday's attacks do not hold against tomorrow's. Treat the model's resistance as a helpful layer, never as the wall.  Common misconception: a strongly worded system prompt prevents injection. It lowers the rate. It does not make instructions and data distinguishable.

**Memory hook.** A clerk feeds letters into a shredder; one letter sprouts a tiny megaphone and shouts orders, while three sieves stacked like a wedding cake catch most of the shouting.

**Check (Apply).** Three independent layers let an attack through 50%, 20% and 10% of the time. What share of attacks passes all three?

**Teach it back.** Explain to a twelve-year-old, in four sentences, how a note hidden in a web page could trick an AI helper.

**Problem.** Layers let an attack through 40%, 25% and 5% of the time, and 2,000 poisoned documents arrive a month. Find the expected successes if independent, and the worst case if the layers fail together.

### 3.4 Beyond simple retrieval: graphs, long-lived memory and open problems

**Everyday picture.** To find a friend of a friend, you cannot search the phone book for 'friend of a friend'. You look up your friend, read who they know, then look that person up. Each lookup depends on the last. If any one fails, the chain breaks. A map of who knows whom, drawn in advance, lets you follow the line directly. That map is a knowledge graph .

**Build-up.**
1. A multi-hop question needs several facts where each points to the next. One similarity search rarely returns all of them, because later facts do not resemble the question.
2. If each needed fact is retrieved with chance p , independently, all h are retrieved with chance p h .
3. Iterative retrieval : the agent searches, reads, and searches again using what it found. It follows the chain at the price of more steps.
4. A knowledge graph stores entities (junction J-12, controller C-7) and relations (J-12 is controlled by C-7). A question becomes a walk along edges.
5. GraphRAG builds such a graph from documents with a language model, groups related entities into communities and writes summaries of each, so broad questions about a whole corpus can be answered from the summaries.
6. Long-lived memory adds three decisions: what to write (not everything), how to update when facts change, and when to forget .
7. Open problems: stale memories presented as current, memories poisoned by injected text, and evaluating memory over months, which few benchmarks do.

**Worked steps.** A question needs 2 linked facts . Simple retrieval finds any one needed fact 70% of the time.  Both found: 0.7 × 0.7 = 49% . Three hops: 0.7 3 = 34.3% . Four hops: 0.7 4 = 24.0%. With a graph, the first entity is found 90% of the time and each edge followed correctly 95% of the time. Two hops (one edge): 0.9 × 0.95 = 85.5% . Three hops (two edges): 0.9 × 0.95 2 = 81.2%.  The graph's advantage grows with the number of hops. For single-fact questions it brings little and costs a great deal to build and maintain.

**Where it breaks.** A drawn map is only as good as the surveyor A graph built by a language model inherits that model's extraction errors: missed relations, merged entities that are different, split entities that are the same. Unlike a missed chunk, a wrong edge leads confidently to a wrong answer. And a graph of a changing network goes stale unless someone, or something, keeps it current.  Common misconception: more memory makes an agent smarter. Unmanaged memory makes it slower and, when old notes contradict new facts, wrong with conviction.

**Memory hook.** A spider walks its web from a broken bridge to a junction to a control box, while behind it an elephant throws week-old newspapers out of a filing cabinet.

**Check (Apply).** Each needed fact is retrieved 80% of the time. What is the chance all three facts of a three-hop question are retrieved?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why finding a friend of a friend is harder than finding a friend.

**Problem.** A question needs 3 linked facts. Simple retrieval finds each with chance 0.6. A graph finds the first entity with chance 0.9 and follows each of 2 edges with chance 0.9. Compare the two.

### 3.5 Choosing and combining patterns, and how they fail

**Everyday picture.** Ask five engineers independently to estimate a queue length and take the majority view. If each is usually right and they work separately, the majority is right more often than any one of them. If each is usually wrong, the majority is wrong more reliably than any one. And if all five copied the same faulty spreadsheet, five opinions are worth one. Voting amplifies whatever tendency is there.

**Build-up.**
1. Self-consistency : ask the model the same question several times with some randomness, and take the most common answer.
2. If each attempt is right with chance p , independently, the chance a majority of n attempts is right is the sum, over every majority size k , of C( n , k ) p k (1 − p ) n−k .
3. When p is above one half, voting raises accuracy. When p is below one half, voting lowers it. Cost is n times a single attempt either way.
4. Search patterns such as tree of thoughts explore several partial solutions, score them and extend the promising ones. They suit puzzles with checkable intermediate states.
5. Composition : real designs nest patterns, for example route, then plan, then run branches in parallel, then vote or critique.
6. Every pattern has a signature failure: chains pass errors forward, routers misroute, parallel branches duplicate or conflict, critics rubber-stamp, votes amplify shared errors.
7. The design discipline is to add a pattern only when you can name the failure it fixes and the new failure it brings.

**Worked steps.** Each attempt is right with chance 0.7 . Take the majority of 5 .  Exactly 3 right: C(5,3) × 0.7 3 × 0.3 2 = 10 × 0.343 × 0.09 = 0.3087. Exactly 4 right: 5 × 0.7 4 × 0.3 = 5 × 0.2401 × 0.3 = 0.36015. All 5 right: 0.7 5 = 0.16807. Majority right: 0.3087 + 0.36015 + 0.16807 = 0.837 , up from 0.70, for 5 times the calls.  Now a hard question where each attempt is right with chance 0.4 : the same sum gives 0.2304 + 0.0768 + 0.0102 = 0.317 . Voting made it worse than a single attempt.

**Where it breaks.** Five engineers differ; five samples of one model mostly agree Separate people bring separate knowledge. Five samples from the same model with the same prompt share its training, its blind spots and any error in the prompt. Their mistakes are correlated, so the true gain is smaller than the formula says. Varying the prompt, the retrieved evidence or the model makes attempts more independent, and the formula more honest.  Common misconception: more attempts always help. Below 50% single-attempt accuracy they hurt, and above it the gain flattens while cost keeps rising.

**Memory hook.** Five identical owls on a traffic light hoot their votes; when they agree by copying the first owl, the light shows five green lamps that all mean the same wrong thing.

**Check (Apply).** Each attempt is right with chance 0.6. What is the chance the majority of 3 is right?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why asking five people and taking the most common answer sometimes helps and sometimes makes things worse.

**Problem.** Each attempt is right with chance 0.8. Find the chance the majority of 3 is right, and the gain over one attempt for three times the calls.

### 3.6 When many agents beat one, and when they do not

**Everyday picture.** Nine people cannot write one sentence faster than one person. Nine people can search nine streets faster than one. But nine searchers who must all keep each other informed spend much of the day on the radio. The gain comes from the part of the work that splits cleanly; the loss comes from the talking; and beyond some team size the talking wins.

**Build-up.**
1. Let f be the fraction of a job that can run in parallel. With n agents the best possible speed-up is 1 ÷ ((1 − f ) + f ÷ n ). This is Amdahl's law.
2. As n grows the speed-up approaches 1 ÷ (1 − f ) and no further. The serial part sets the ceiling.
3. If every agent may need to inform every other, there are n ( n − 1) ÷ 2 channels . A coordinator design cuts this to n channels at the price of a bottleneck.
4. Benefits beyond speed: separate context windows, specialised prompts and tools, and independent checking.
5. Costs beyond tokens: lost context at handoffs, duplicated work, conflicting actions, and harder debugging.
6. The evidence is contested. Reports from builders describe large gains on wide research tasks. Academic studies find gains on standard benchmarks often small and failures frequent. Both can be true, because they measure different tasks.
7. The working rule as of December 2026: prefer one agent; add agents for breadth and independence, not for the appearance of teamwork.

**Worked steps.** 80% of a job can run in parallel. Use 4 agents .  Speed-up: 1 ÷ (0.2 + 0.8 ÷ 4) = 1 ÷ 0.4 = 2.5 times , not 4. Ceiling with unlimited agents: 1 ÷ 0.2 = 5 times . With 16 agents: 1 ÷ (0.2 + 0.05) = 4 times. Twelve more agents bought 1.5 times. Channels if all four talk to each other: 4 × 3 ÷ 2 = 6 . With 16 agents: 16 × 15 ÷ 2 = 120.  From 4 to 16 agents the speed-up rose by 60% and the channels by a factor of 20.

**Where it breaks.** Amdahl counted processors, which never misunderstand each other The law assumes perfect, free communication. Agents lose information at every handoff and can undo each other's work. So the real curve can bend downward: past some team size, results get worse, not just flatter. The formula gives the best case.  Common misconception: the dispute will be settled by finding out who is right. It is more likely that both are right about different tasks. The useful question is which kind of task yours is.

**Memory hook.** Nine ants each holding a walkie-talkie try to carry one grain of rice; the grain barely moves and the air is thick with crackling, while a single ant behind them carries nine crumbs down nine streets.

**Check (Apply).** Half of a job can run in parallel. What is the best speed-up with 2 agents?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why ten helpers do not finish a job ten times faster.

**Problem.** 90% of a job can run in parallel. Find the best-case speed-up with 5 agents, the ceiling, and the number of all-to-all channels.

### 3.7 Design an evaluation study and read contested claims

**Everyday picture.** A new fertiliser is tried on one field and the harvest is good. Was it the fertiliser, the rain or the soil? A careful farmer splits many fields in two, treats one half of each, and counts how many fields are needed before a real difference would stand out from the ordinary variation between seasons. Then the farmer admits that fields in this valley may not speak for fields elsewhere.

**Build-up.**
1. State the question as a comparison: does agent B complete more tasks than agent A under the same conditions?
2. Choose the baseline carefully. A strong, simple baseline at the same cost is the fair opponent.
3. Decide the smallest difference worth detecting , say 10 points.
4. The number of tasks per agent needed to detect a difference between rates p ₁ and p ₂ with 95% confidence and 80% power is about 7.84 × ( p ₁(1 − p ₁) + p ₂(1 − p ₂)) ÷ ( p ₂ − p ₁)².
5. Halving the difference you want to detect needs about four times the tasks.
6. Fix the tasks, the pass rule and the analysis before running. Report cost, variation between runs and failures, not only the headline rate.
7. State the setting's limits : simulated or real, which models, which date. A result in a traffic simulator is a result about the simulator until shown otherwise.

**Worked steps.** Agent A passes about 70% of tasks. You want to know whether agent B reaches 80% .  Variance terms: 0.7 × 0.3 = 0.21 and 0.8 × 0.2 = 0.16; sum 0.37. Difference squared: 0.1 2 = 0.01. Tasks per agent: 7.84 × 0.37 ÷ 0.01 = 290.08, so 291 tasks each. To detect a 5-point difference (70% against 75%): 7.84 × (0.21 + 0.1875) ÷ 0.0025 = 1,246.6, so 1,247 tasks each.  A comparison on 50 tasks cannot reliably detect a 10-point difference. Many published comparisons are of that size.

**Where it breaks.** Fields stay put; benchmarks leak and models change A farmer's fields do not read last year's results. Benchmark tasks can end up in a model's training data, so a later model may have seen the answers. And the 'same' model accessed through a service can change between your runs. Date your results, keep some tasks private, and rerun baselines alongside new systems instead of quoting old numbers.  Common misconception: a bigger improvement is more believable. A large gain on few tasks is weaker evidence than a modest gain on many.

**Memory hook.** A farmer splits 291 tiny fields with a giant ruler and sprinkles fertiliser on the left halves, while a toy traffic light in a snow globe insists it has fixed the whole city.

**Check (Apply).** To detect a difference of 20 points between 60% and 80%, about how many tasks per agent are needed?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why trying something once and getting a good result does not prove it works.

**Problem.** Agent A passes 50% of tasks. How many tasks per agent are needed to detect that agent B passes 60%?

### 3.8 Scaling, governance and your capstone design

**Everyday picture.** A small bakery's owner tastes every loaf. A factory cannot. It samples, it fits sensors, it writes down who may stop the line, and it keeps records an inspector can read. None of this is about baking better bread. It is what lets a thousand loaves an hour leave the building with someone still answerable for each one.

**Build-up.**
1. Review load = runs per day × share flagged for a person × minutes per review. Convert to hours and to reviewers.
2. Load grows in step with volume unless the flagged share falls. So scaling means making flags rarer and better aimed: flag by risk of the action and by the agent's own uncertainty, not at random.
3. Governance names roles: who owns the agent, who approves changes, who reviews flagged actions, who can switch it off.
4. Recognised frameworks give a checklist. The NIST AI Risk Management Framework organises the work under four functions: govern, map, measure, manage.
5. The EU AI Act requires that high-risk AI systems be designed so that people can oversee them effectively, including understanding their limits and being able to intervene or stop them.
6. Scaling the system also means queues, rate limits, fallbacks when a model or tool is down, and versioning of prompts and tools so a bad change can be reversed.
7. A design brief brings all eight themes together: task and justification, model, tools, memory, patterns, team shape, evaluation, and operation with governance.

**Worked steps.** 2,000 runs a day ; 10% are flagged; each review takes 2 minutes .  Flagged: 2,000 × 0.10 = 200 a day. Review time: 200 × 2 = 400 minutes = 6.67 hours a day. Reviewers at 8 hours a day: 6.67 ÷ 8 = 0.83 , so one person nearly full time. At ten times the volume, 20,000 runs: 66.7 hours a day = 8.3 reviewers . If better targeting cuts flags to 3% at that volume: 20,000 × 0.03 × 2 ÷ 60 = 20 hours = 2.5 reviewers.  The choice of what to flag changed the staffing from eight people to three. It also changed what goes unseen, which is the governance question.

**Where it breaks.** A loaf is a loaf; an agent's actions differ in consequence Sampling one loaf in a hundred works because loaves are alike. One agent run may format a log and the next may propose closing a tunnel. Uniform sampling spends attention on the trivial and misses the grave. And reviewers who approve hundreds of routine items learn to click 'approve', which is oversight in name only.  Common misconception: a human in the loop makes a system safe. Only if the person has the time, the information and the authority to say no, and sometimes does.

**Memory hook.** A baker tastes loaves racing past on a conveyor belt that speeds up until the loaves blur ; a big red mushroom button marked STOP grows beside one named person's hand.

**Check (Apply).** 5,000 runs a day, 4% flagged, 3 minutes per review. How many review hours a day?

**Teach it back.** Explain to a twelve-year-old, in four sentences, why having a person check a robot's work stops helping if the person has too much to check.

**Problem.** An agent makes 12,000 runs a day; 5% are flagged; each review takes 1.5 minutes. Find the review hours per day and the reviewers needed at 8 hours each.

## Memory stories

**Go 1: The roundabout that would not let go.** (1) *Agent loop*: A goat circles a roundabout, sniffing each exit, kicking a button and reading the sign that lights up, round and round until a sign says EXIT. As it leaves, it bumps into a window. (2) *Tokens and the context window*: On the window sill a toucan pecks words into crumbs and lines them up; when the sill is full the oldest crumbs fall off and land in an open toolbox. (3) *Tools*: The toolbox is full of telephones. A parrot that cannot leave its perch squawks a number, and a butler on roller skates dials it and skates the answer over to a filing cabinet. (4) *Memory and retrieval*: An elephant opens the cabinet, which stretches to the horizon, pulls out just three folders with its trunk and drops them on a tiny desk. The folders are held together by paperclips. (5) *Control patterns*: The paperclips link into a chain, slide down a splitting slide into parallel swimming lanes, and each swimmer checks their goggles in a mirror held by a conductor. (6) *Coordinator and workers*: The conductor stands on a traffic island waving a baton at three ants, each carrying its own little window and shouting a one-line report. Their shouts startle a row of penguins. (7) *Reliability and guardrails*: Ten penguins pass a melting ice cube down the line, each licking off a twentieth, and a lifeguard blows a whistle before the last penguin can throw what is left at a racehorse. (8) *Harness and value*: The racehorse stands in a harness hung with a stopwatch, a notebook and a piggy bank, while its jockey checks on a calculator whether the race paid for the hay.

**Go 2: The workshop of ridiculous machines.** (1) *Writing the loop*: A cook stirs a pot while reading a notebook that unrolls across the floor like a carpet; a STOP-sign timer rings at step eight and the carpet rolls out of the door into a taxi. (2) *Reasoning and structured output*: In the taxi an engineer scribbles on scratch paper pouring out of the meter, which charges for every scribble, then stamps a tidy form and posts it into a wall socket. (3) *Schemas, MCP and retries*: The socket is shaped like a handshake and fits every plug in the city; beside it a telephone happily redials a busy line but melts on a wrong number, dripping onto a paper guillotine. (4) *Chunks, search and budgets*: The guillotine chops a manual into index cards that overlap like roof tiles; a magpie picks the five shiniest and drops them at the feet of a road supervisor. (5) *Planning and reflection*: The supervisor nails a plan as long as a scarf to a traffic cone, while an inspector with a mirror for a face ticks a clipboard and hands the scarf to an editor. (6) *Briefs and summaries*: The editor fires paper slips from a toaster at three reporters; two slips say the same thing, two reporters collide, and the third dribbles a basketball out of the newsroom. (7) *Evaluation statistics*: The player must sink eight shots in a row through a hoop made of a bent ruler while a referee holds error bars like goalposts; the last ball bounces onto a passing lorry. (8) *Traces and budgets*: The lorry trails a tachograph like a toilet roll, its fuel card snaps shut like a mousetrap, and a checklist is stapled to the driver's hat.

**Go 3: The night shift at the edge of the map.** (1) *When not to build an agent*: A traffic officer in full uniform directs an empty junction at three in the morning beside a humming signal, while a banker's scale weighs the whistle against one solved problem. The scale tips toward a hospital. (2) *Small and large models*: At the hospital door a triage nurse pulls a railway lever, sending toy cars down a wide cheap ramp and a few up a golden staircase; one ambulance slips down the cheap ramp and lands in a mail tray. (3) *Prompt injection*: In the tray a letter sprouts a tiny megaphone and shouts orders at a clerk, while three sieves stacked like a wedding cake catch most of the shouting and a spider catches the rest. (4) *Graphs and long memory*: The spider walks its web from a broken bridge to a junction to a control box, while an elephant behind it throws out week-old newspapers that flutter up to a traffic light. (5) *Voting and its limits*: On the light sit five identical owls hooting their votes; they copy the first owl, so five green lamps all mean the same wrong thing, and the noise wakes nine ants. (6) *Many agents or one*: The nine ants, each with a walkie-talkie, heave at one grain of rice in a storm of crackling, while a lone ant carries nine crumbs down nine streets to a farm. (7) *Designing a study*: The farmer splits 291 tiny fields with a giant ruler and feeds only the left halves, while a toy traffic light in a snow globe insists it has fixed the whole city. The harvest goes to a bakery. (8) *Scale and governance*: The baker tastes loaves on a conveyor belt that speeds up until they blur, and a red mushroom-shaped STOP button grows beside one named person's hand.

## Review schedule

| When | What to do |
|---|---|
| After 1 day | Redraw the agent loop and the eight themes from memory |
| After 3 days | Redo three worked problems without looking |
| After 1 week | Play each memory story in recall mode; answer one open question per theme |
| After 1 month | Teach one theme aloud to someone, then reread only what you could not explain |

## Questions by Bloom level

| Go | Remember | Understand | Apply | Analyze | Evaluate | Create | Total |
|---|---|---|---|---|---|---|---|
| 1 | 16 | 24 | 16 | 8 | 8 | 8 | 80 |
| 2 | 0 | 16 | 24 | 24 | 8 | 8 | 80 |
| 3 | 0 | 8 | 16 | 24 | 24 | 8 | 80 |

## Answers

- **1.1** Check: Goal, decide, act, observe, repeat (This is the loop: a goal, then decide, act and observe until done.) Problem: Step by step: 600, 850, 1,100, 1,350, 1,600. Sum = 5,500. By formula: 5 × 600 + 250 × (5 × 4 / 2) = 3,000 + 2,500 = 5,500 . Last step: 600 + 250 × 4 = 1,600 .
- **1.2** Check: A piece of text, often a word or part of a word, that the model reads as one unit (Models read and write in tokens.) Problem: One report: 900 ÷ 0.75 = 1,200 tokens. Space left: 16,000 − 1,500 − 2,500 = 12,000 tokens. Reports: 12,000 ÷ 1,200 = 10 reports , with nothing left for the answer. In practice keep some space, so plan for 9.
- **1.3** Check: A name, a plain-language description and its inputs (These are what the model reads to decide whether and how to call it.) Problem: All tools: 30 × 120 × 8 = 28,800 tokens . Five tools: 5 × 120 × 8 = 4,800 tokens. Saved: 28,800 − 4,800 = 24,000 tokens .
- **1.4** Check: Short-term (the context window) and long-term (a store outside the model) (One is the desk, the other the cabinet.) Problem: Retrieval: 4 × 250 = 1,000 tokens . Everything: 400 × 250 = 100,000 tokens . Share seen: 4 ÷ 400 = 0.01 = 1% .
- **1.5** Check: Routing (A router classifies, then dispatches.) Problem: Chain: 4 × 5 = 20 seconds , 4 calls. Parallel: 5 + 2 = 7 seconds , 4 + 1 = 5 calls. Saved: 20 − 7 = 13 seconds for one extra call.
- **1.6** Check: Splits the job, hands out the parts and combines the results (It manages; workers do the parts.) Problem: Single agent: 4 × 1,500 = 6,000 tokens . Multi-agent: 15 × 1,500 = 22,500 tokens . Ratio: 22,500 ÷ 6,000 = 3.75 times .
- **1.7** Check: A check outside the model that blocks or flags risky inputs or actions (It works whatever the model wrote.) Problem: 5 steps: 0.9 5 = 0.59049, about 59.0% . 10 steps: 0.9 10 = 0.34868, about 34.9% . Doubling the length did not halve the chance; it squared it (0.59 × 0.59 = 0.35).
- **1.8** Check: The code around the model that builds prompts, runs tools, enforces limits and records steps (Everything except the model itself.) Problem: By hand: 30 ÷ 60 × 80 = 40 riyals . Checking: 6 ÷ 60 × 80 = 8 riyals. Redo: 25% × 40 = 10 riyals. With the agent: 1 + 8 + 10 = 19 riyals . Saved: 40 − 19 = 21 riyals per task.
- **2.1** Check: The model has no other way to learn what the tool returned (It only knows what it reads.) Problem: Total: 8 × 800 + 400 × (8 × 7 ÷ 2) = 6,400 + 11,200 = 17,600 tokens . Last step: 800 + 400 × 7 = 3,600 tokens . Cost: 17,600 × 3 ÷ 1,000,000 = US$0.0528 = 5.28 cents .
- **2.2** Check: It writes working-out tokens, which are billed as output (Thinking is output you pay for.) Problem: Input: 6,000 × 3 ÷ 10,000 = 1.8 cents. Visible output: 400 × 15 ÷ 10,000 = 0.6 cents. Without thinking: 2.4 cents . Thinking: 3,000 × 15 ÷ 10,000 = 4.5 cents. With thinking: 6.9 cents . Ratio: 6.9 ÷ 2.4 = 2.875 .
- **2.3** Check: How programs offer tools, data and prompt templates to model applications (One plug for many agents.) Problem: All four fail: 0.3 4 = 0.0081. Success: 1 − 0.0081 = 0.9919 = 99.19% . Average attempts: 0.9919 ÷ 0.7 = 1.417 .
- **2.4** Check: So an idea that crosses a boundary appears whole in at least one chunk (Overlap protects boundary sentences.) Problem: Advance: 800 − 200 = 600. Chunks: (20,000 − 200) ÷ 600 = 33 exactly, so 33 chunks . Tokens sent: 6 × 800 = 4,800 . Precision: 4 ÷ 6 = 0.667 . Recall: 4 ÷ 5 = 0.8 .
- **2.5** Check: It writes the whole list of steps first, then carries them out (Plan, then act.) Problem: Both fail: 0.3 × 0.3 = 0.09. Pass: 91% . Average rounds: 0.91 ÷ 0.7 = 1.3 . Average calls: 2 × 1.3 = 2.6 .
- **2.6** Check: Objective, boundary, allowed tools, reply format and effort limit (These five stop overlap and wandering.) Problem: Single agent: 1,500 + 5 × 6,000 = 31,500 tokens . Coordinator: 1,500 + 5 × 700 = 5,000 tokens . Total: 5,000 + 5 × 6,000 = 35,000 tokens .
- **2.7** Check: A rate from a limited number of runs is uncertain, and the margin says by how much (Few runs, wide margin.) Problem: Rate: 150 ÷ 200 = 0.75 . Standard error: √(0.75 × 0.25 ÷ 200) = √0.0009375 = 0.0306. Margin: 1.96 × 0.0306 = ±6.0 points . pass^5: 0.75 5 = 0.237, about 23.7% .
- **2.8** Check: Rerunning the evaluation set after a change to check that nothing got worse (It guards against breaking what worked.) Problem: Monthly: 3,500 × 0.04 × 30 = US$4,200 . Worst case: 12 × 600 + 250 × (12 × 11 ÷ 2) = 7,200 + 16,500 = 23,700 tokens .
- **3.1** Check: 6,250 tokens (5,000 ÷ 0.8.) Problem: Workflow: 2,000 ÷ 0.6 = 3,333 tokens . Agent: 9,000 ÷ 0.85 = 10,588 tokens . Marginal: (9,000 − 2,000) ÷ (0.85 − 0.60) = 7,000 ÷ 0.25 = 28,000 tokens per extra solved case.
- **3.2** Check: 1.5 cents (0.6 × 0.5 + 0.4 × 3 = 0.3 + 1.2.) Problem: Blended: 0.7 × 0.3 + 0.3 × 2.4 = 0.21 + 0.72 = 0.93 cents . Saving: 1 − 0.93 ÷ 2.4 = 1 − 0.3875 = 61.25% .
- **3.3** Check: 1% (0.5 × 0.2 × 0.1 = 0.01.) Problem: Independent: 0.4 × 0.25 × 0.05 = 0.005; 2,000 × 0.005 = 10 successes . Together: limited by the strongest layer, 5%: 2,000 × 0.05 = 100 successes .
- **3.4** Check: 51.2% (0.8³ = 0.512.) Problem: Simple: 0.6 3 = 0.216 = 21.6% . Graph: 0.9 × 0.9 × 0.9 = 0.729 = 72.9% . The graph is 72.9 ÷ 21.6 = about 3.4 times as likely to assemble the full chain.
- **3.5** Check: 64.8% (3 × 0.6² × 0.4 + 0.6³ = 0.432 + 0.216.) Problem: Exactly 2 right: 3 × 0.8 2 × 0.2 = 0.384. All 3: 0.8 3 = 0.512. Majority: 0.384 + 0.512 = 0.896 . Gain: 89.6 − 80 = 9.6 points for 3 times the calls.
- **3.6** Check: 1.33 times (1 ÷ (0.5 + 0.25).) Problem: Speed-up: 1 ÷ (0.1 + 0.9 ÷ 5) = 1 ÷ 0.28 = 3.57 times . Ceiling: 1 ÷ 0.1 = 10 times . Channels: 5 × 4 ÷ 2 = 10 .
- **3.7** Check: 79 (7.84 × (0.24 + 0.16) ÷ 0.04 = 78.4, rounded up.) Problem: Variance terms: 0.5 × 0.5 = 0.25 and 0.6 × 0.4 = 0.24; sum 0.49. Difference squared: 0.01. Tasks: 7.84 × 0.49 ÷ 0.01 = 384.16, so 385 tasks per agent.
- **3.8** Check: 10 hours (5,000 × 0.04 × 3 ÷ 60.) Problem: Flagged: 12,000 × 0.05 = 600. Time: 600 × 1.5 = 900 minutes = 15 hours . Reviewers: 15 ÷ 8 = 1.875, so 2 reviewers .
