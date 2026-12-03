# LCA Unit 1: CareerPath Agent (Career Guidance)

Name: Hardik | Register No: 24215210 | Course: BDA403-6N Agentic AI

## Objective
Design and test an AI agent for career guidance and internship recommendations, and compare three
prompting techniques (zero-shot, role-based, structured).

## What is in the notebook (career_agent.ipynb (Colab) and LCA_1.py (plain Python script))
- Part A: runs the three prompts through the Gemini API and prints the answers with word counts.
- Part B: a small agent with the six components from the report.
  - Memory: a Python dictionary (profile, role, skill gaps, plan, feedback)
  - Reasoning: the LLM chooses the best role from a list
  - Actions: a skill_gap() function compares the student's skills with the role
  - Planning: the LLM builds a 6-month plan from the profile, gaps and feedback
  - LLM integration: Gemini API (model gemini-3.5-flash-lite)
  - Feedback loop: feedback is saved to memory and the plan is revised

## How to run
1. Get an API key from aistudio.google.com.
2. Open career_agent.ipynb in Google Colab (or run LCA_1.py locally with the GEMINI_API_KEY environment variable set).
3. Add a Colab Secret named GEMINI_API_KEY and switch on notebook access.
4. Click Runtime, then Run all.

## Security
No API key is stored in this repository. The key is read from Colab Secrets.

## Note
The feedback in Part B is typed in by me as a demo of the feedback loop. AI answers differ on every run.
