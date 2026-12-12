# Lab 5: AutoGen Multi-Agent System, D2C Return Reduction Team

**Name:** Hardik
**Registration number:** 24215210
**Course:** BDA403-6N Agentic AI | CHRIST (Deemed to be University), Delhi NCR

## Problem statement
Returns are one of the biggest costs for an online clothing brand. Finding why items come back, deciding what to change and writing to customers normally needs several people. This project uses a team of four AutoGen agents that work together in a group chat. They study the return data of a D2C bottomwear brand, suggest actions, write a final plan with a customer message, and have it reviewed before it is accepted.

## Application and agent roles
Custom application (not from the suggested list): **Return Reduction Team**.

- **Return Analyst:** finds the main return patterns using real numbers.
- **Size and Product Advisor:** suggests 3 practical actions.
- **Customer Message Writer:** writes the final plan and the customer message.
- **Reviewer:** checks the plan against five rules and approves it or asks for changes.

Personas and system instructions are in `agent_personas.md` and in `agents.py`.

## How it works
![Architecture diagram](architecture_diagram.png)

1. The user types a request, for example "Why is size 36 returned so often?".
2. Python checks the request. Empty, too short or impossible requests (for example a size that does not exist) are rejected before any agent is called, so no API calls are wasted.
3. Python calculates the facts from `data/orders.csv` and builds a DATA BRIEF. The agents never calculate numbers, so they cannot make them up.
4. The group chat starts. The speaking order is fixed by a rule: Return Analyst, Size Advisor, Message Writer, Reviewer. If the Reviewer says REVISE, the Message Writer goes again.
5. The chat stops when the Reviewer writes `APPROVE_PLAN`, or when 12 messages are reached.
6. The Message Writer's last message is the consolidated final response. It is saved in `outputs/` and the full conversation is saved in `logs/`.

## Dataset
`data/orders.csv`: 400 synthetic orders of a bottomwear brand (the same dataset as Labs 3 and 4). No real customer data. Key patterns in it: overall return rate 14.8%, size 36 is returned 34.1%, Wide-Leg Trousers 23.3%, and Chandigarh is the highest city at 22.6%.

## Installation and configuration
```
git clone https://github.com/Hardik006-ds/Agentic-AI-Labs.git
cd Agentic-AI-Labs/Lab5_AutoGen_ReturnReductionTeam
pip install -r requirements.txt
```
Get a free API key from https://console.groq.com/keys, then set it as an environment variable. **Never write the key in the code or upload it to GitHub.**

Windows PowerShell:
```
$env:GROQ_API_KEY="your key here"
```
Mac or Linux:
```
export GROQ_API_KEY="your key here"
```
Google Colab: click the key icon, add a secret named `GROQ_API_KEY`, and switch on notebook access.

## Execution
```
python main.py                                  # runs all test scenarios
python main.py "Why is size 36 returned so often?"    # runs your own request
python offline_check.py                         # checks the system with a fake model, no key needed
```
The program picks a free Groq model automatically (it asks Groq which models are available).

## Files
- `main.py`: runs requests, prints and logs the conversation, handles errors, runs the tests
- `agents.py`: the four agents, their personas, the speaking rule and the termination conditions
- `data_brief.py`: input checks and the facts given to the agents
- `config.py`: LLM connection and the key handling
- `offline_check.py`: test with a fake model (no key)
- `agent_personas.md`: personas explained
- `logs/`: group chat conversation logs for every test
- `outputs/`: final plan of each test
- `screenshots/`: execution screenshots
- `reflection.md`: reflective learning answers

## Error handling
- Missing API key: a clear message and the program stops safely.
- Invalid or incomplete input: rejected before any agent runs, with a helpful message.
- API errors (wrong key, rate limit, no internet): caught, shown clearly, and the log is still saved.
- Runaway conversations: the 12-message limit and the Reviewer's approval word stop the chat, which also limits API use.

## Testing and evaluation
Seven runs cover the five required scenarios (Test 4 has three inputs). Each full conversation is saved in `logs/`.

- Test 1: simple task requiring agent collaboration (size 36).
- Test 2: complex task across sizes, products and cities.
- Test 3: task requiring feedback and refinement (tight limits on the customer message).
- Test 4: invalid or incomplete input (empty, too short, and a size that does not exist).
- Test 5: conversation termination with a message limit of 4, where a final response is still produced.

### Results (real run with Groq)
- **Test 1, simple task:** 4 agent messages, 5,985 tokens. The Return Analyst found size 36 at 34.1%, Joggers in size 36 at 60% and Chandigarh at 22.6%. The Advisor gave 3 actions, the Writer wrote the plan, and the Reviewer approved it the first time. Stopped because the Reviewer wrote `APPROVE_PLAN`.
- **Test 2, complex task:** 8 messages, 14,129 tokens. The Reviewer asked for changes twice. First it said the plan covered only size 36, Wide-Leg Trousers and Chandigarh, not all sizes, products and cities. Then it said the plan still did not cover all products and cities. The Message Writer rewrote the plan each time, and the third version was approved.
- **Test 3, feedback and refinement:** 6 messages, 8,198 tokens. The Writer's first plan contained numbers that were not in the data brief ("4/8 orders", "16/64 orders"). The Reviewer caught this, listed the problems, and the Writer rewrote the plan using only the brief's numbers. The Reviewer then approved it. The tight limit (customer message under 30 words, no discount or refund) was followed.
- **Test 4, invalid input:** an empty request, a too-short request ("help") and a size that does not exist (size 99) were all rejected before any agent ran. 0 tokens used, and the message for size 99 listed the valid sizes.
- **Test 5, termination:** with a limit of 4 messages the chat stopped after the Message Writer's draft (3 agent messages, 4,477 tokens). A final response was still produced and was marked as not reviewed.

### Observations and evaluation
- The Reviewer created a real feedback loop: it triggered revisions in Tests 2 and 3, and each revision fixed what it asked for.
- Giving the agents a Python-computed data brief kept most numbers correct. The Reviewer caught invented numbers in Test 3.
- Role drift: in Test 3 the Return Analyst wrote a customer message, and the Size Advisor only repeated that message instead of giving 3 actions. The Message Writer still produced a correct plan, but a stricter persona would prevent this.
- Limitation, the Reviewer is also an LLM and can miss things. In Test 2 the approved plan said every other product and city has at least 9% returns, but Cargo Pants (6.9%) and Pune (6.4%) are lower. The brief only listed the top 4 cities, so the Writer generalised. A human check or a Python check of the final numbers would catch this.
- Cost control worked: invalid input cost nothing, and the message limit and approval word stopped every run.

### Screenshots
The folder `screenshots/` has the full run in 11 images, in order: Test 1 (01 to 04), Test 2 with its two revision rounds (04 to 06), Test 3 (06 to 08), Test 4 rejections (08 and 09), Test 5 (09 and 10) and the summary of all tests (11).

![Test 2 revision rounds](screenshots/05_test2_revise_rounds.png)
![Test 3 feedback and refinement](screenshots/07_test3_feedback_revision.png)
![Test 5 message limit](screenshots/10_test5_limit_final_response.png)
![Summary](screenshots/11_summary_all_tests.png)

## Learning outcomes
- A multi-agent system splits one big job into roles, so each agent has a narrow task and a clear persona.
- A group chat needs a rule for who speaks next and a rule for when to stop, or it wastes time and API calls.
- A Reviewer agent creates a feedback loop that improves the output.
- Giving agents verified facts (computed by Python) instead of letting them calculate reduces made-up numbers.
