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
Seven runs cover the five required scenarios. Real results, agent messages and observations are added below after running with the Groq key. Each full conversation is in `logs/`.

- Test 1: simple task requiring agent collaboration (size 36).
- Test 2: complex task across sizes, products and cities.
- Test 3: task requiring feedback and refinement (tight limits on the customer message).
- Test 4: invalid or incomplete input (empty, too short, and a size that does not exist).
- Test 5: conversation termination with a message limit of 4, where a final response is still produced.

(Results section to be filled after the run.)

## Learning outcomes
- A multi-agent system splits one big job into roles, so each agent has a narrow task and a clear persona.
- A group chat needs a rule for who speaks next and a rule for when to stop, or it wastes time and API calls.
- A Reviewer agent creates a feedback loop that improves the output.
- Giving agents verified facts (computed by Python) instead of letting them calculate reduces made-up numbers.
