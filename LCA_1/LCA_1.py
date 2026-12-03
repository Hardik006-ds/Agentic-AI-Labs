"""
LCA 1 (Unit 1): CareerPath Agent for career guidance
Name: Hardik | Register No: 24215210 | Course: BDA403-6N Agentic AI

Part A: runs three prompts (zero-shot, role-based, structured) through the Gemini API.
Part B: a small agent with memory, reasoning, a tool (action), planning and a feedback loop.

Run:
  pip install google-genai
  export GEMINI_API_KEY="your key from Google AI Studio"    (Windows: set GEMINI_API_KEY=your key)
  python LCA_1.py
"""

import os
import time
import json
from google import genai
from google.genai import types, errors

MODEL = "gemini-3.5-flash-lite"   # change if AI Studio shows a newer free model

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("GEMINI_API_KEY not found. Set it as an environment variable first.")
client = genai.Client(api_key=api_key)


# ---------- Helper: call the LLM ----------
def ask_llm(prompt, system=None):
    """Send one prompt to Gemini and return the text. Handles errors and retries once."""
    config = types.GenerateContentConfig(system_instruction=system) if system else None
    for attempt in range(2):
        try:
            response = client.models.generate_content(model=MODEL, contents=prompt, config=config)
            return response.text or "(empty reply)"
        except errors.APIError as e:
            if attempt == 0 and e.code == 429:     # rate limit: wait and try once more
                time.sleep(20)
                continue
            return f"API error {e.code}: {e.message}"
        except Exception as e:
            return f"Something went wrong: {e}"


# ---------- Part A: three prompting techniques ----------
# The three prompts from the report
ZERO_SHOT = "Suggest a career path and internships for a second-year B.Sc. Data Science and AI student."

ROLE_BASED = (
    "You are an experienced career counsellor who helps Indian college students in data and AI. "
    "A second-year B.Sc. Data Science and AI student knows Python and basic SQL, has built one small "
    "machine learning project, and wants an internship within the next 6 months. "
    "Suggest suitable roles and what the student should do next."
)

STRUCTURED = """ROLE: Experienced career counsellor for Indian data and AI students.
STUDENT PROFILE: Second-year B.Sc. Data Science and AI. Skills: Python, basic SQL, one small machine learning project. Interests: building real products and analysing data. Goal: an internship in the next 6 months. Time available: about 8 hours per week.
TASK: Create a personalised career guidance plan.
OUTPUT FORMAT: (1) Top 3 suitable roles with one line of reason each. (2) Skill gaps for the best role. (3) A month-by-month plan for 6 months. (4) Two tips for finding and applying to internships. (5) One question you would ask the student to improve the advice.
RULES: Keep it under 350 words. Do not invent company names or salary figures. If you are unsure about something, say so."""


# PART A: run the three prompts and print the answers (take a screenshot of each output)
for name, prompt in [("PROMPT 1: ZERO-SHOT", ZERO_SHOT),
                     ("PROMPT 2: ROLE-BASED", ROLE_BASED),
                     ("PROMPT 3: STRUCTURED", STRUCTURED)]:
    answer = ask_llm(prompt)
    print("=" * 70)
    print(name)
    print("=" * 70)
    print(answer)
    print(f"\n[Word count: {len(answer.split())}]\n")


# ---------- Part B: the agent ----------
# PART B: a small career guidance AGENT

# System prompt: the agent's role and rules (this is the "persona" part)
SYSTEM_PROMPT = (
    "You are CareerPath Agent, an experienced career counsellor for Indian college students in data and AI. "
    "Be practical and honest. Do not invent company names, salaries or deadlines. "
    "If you are unsure about something, say so. Keep answers under 300 words."
)

# TOOL DATA: skills needed for each role (a small knowledge base the agent can use)
ROLE_SKILLS = {
    "Data Analyst": ["SQL", "Python", "Pandas", "Excel", "Power BI", "Statistics", "Data storytelling"],
    "Machine Learning Engineer": ["Python", "Scikit-learn", "PyTorch", "Statistics", "Git", "Deployment"],
    "Data Engineer": ["SQL", "Python", "Spark", "Airflow", "Cloud basics", "Git"],
    "Product Analyst": ["SQL", "Python", "Excel", "A/B testing", "Dashboards", "Data storytelling"],
}


# ACTION (tool): compare what the student knows with what the role needs
def skill_gap(role, known_skills):
    needed = ROLE_SKILLS[role]
    known = [s.lower() for s in known_skills]
    return [s for s in needed if not any(s.lower() in k or k in s.lower() for k in known)]


class CareerAgent:
    def __init__(self):
        # MEMORY: what the agent remembers between steps
        self.memory = {"profile": None, "role": None, "gaps": [], "plan": "", "feedback": []}

    def remember_profile(self, profile):
        self.memory["profile"] = profile
        print("[Memory] Profile saved.")

    # REASONING: the LLM decides which role fits best
    def choose_role(self):
        options = ", ".join(ROLE_SKILLS.keys())
        prompt = (f"Student profile: {self.memory['profile']}\n"
                  f"Choose the single best-fitting role from this list: {options}.\n"
                  "Reply with only the role name.")
        reply = ask_llm(prompt, SYSTEM_PROMPT)
        for role in ROLE_SKILLS:                        # match the reply to a valid role
            if role.lower() in reply.lower():
                return role
        return "Data Analyst"                           # safe default if the reply is unclear

    # PLANNING + LLM: build the final plan using the gap list and past feedback
    def make_plan(self):
        m = self.memory
        prompt = (f"Student profile: {m['profile']}\n"
                  f"Best role: {m['role']}\n"
                  f"Skill gaps found by the skill-gap tool: {m['gaps']}\n"
                  f"Feedback from the student so far: {m['feedback'] or 'none'}\n\n"
                  "Create: (1) why this role fits, (2) a month-by-month plan for 6 months that closes the "
                  "skill gaps and respects the hours per week, (3) two internship application tips, "
                  "(4) one question to ask the student.")
        m["plan"] = ask_llm(prompt, SYSTEM_PROMPT)
        return m["plan"]

    def run(self, profile):
        self.remember_profile(profile)
        self.memory["role"] = self.choose_role()
        print(f"[Reasoning] Best role chosen: {self.memory['role']}")
        self.memory["gaps"] = skill_gap(self.memory["role"], profile["skills"])       # ACTION
        print(f"[Action] Skill-gap tool found: {self.memory['gaps']}")
        print("[Planning] Building the plan...\n")
        return self.make_plan()

    # FEEDBACK LOOP: save feedback in memory and revise the plan
    def give_feedback(self, text):
        self.memory["feedback"].append(text)
        print(f"[Feedback] Saved: {text}\n[Planning] Revising the plan...\n")
        return self.make_plan()


# Run the agent for a sample student
student = {
    "year": "second-year B.Sc. Data Science and AI",
    "skills": ["Python", "SQL", "machine learning basics"],
    "interests": ["building real products", "analysing data"],
    "goal": "internship in the next 6 months",
    "hours_per_week": 8,
}

agent = CareerAgent()
plan = agent.run(student)
print(plan)


# Feedback loop: the student reacts and the agent revises the plan
# (this feedback is typed in by me as a demo of the loop)
feedback = "I only have 5 hours per week now, and I already know basic Power BI."
revised_plan = agent.give_feedback(feedback)
print(revised_plan)


# Show what the agent remembers
import json
print(json.dumps({k: v for k, v in agent.memory.items() if k != "plan"}, indent=2))
