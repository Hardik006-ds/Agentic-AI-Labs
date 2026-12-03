# LCA 2: Fitness Information Agent

**Name:** Hardik | **Reg. No.:** 24215210 | **Course:** BDA403-6N Agentic AI

## Objective
Build an AI agent that answers fitness questions using a free API (Groq) and tools. The LLM chooses which Python function to call, Python runs it, and the LLM explains the real result. Semantic Kernel is then used to organise the same functions as a plugin and generate a combined report.

## What the agent can do
1. `calculate_bmi(weight_kg, height_cm)` returns BMI and its category.
2. `convert_units(value, from_unit, to_unit)` converts kg/lb, cm/inch/ft and km/mile.
3. `calculate_activity_duration(distance_km, speed_kmph)` returns the time needed.

## Files
- `fitness_agent.py`: the same agent as one Python script
- `DETAILED_GUIDE.md`: detailed step-by-step explanation
- `fitness_agent.ipynb`: the full notebook (Activities 1 to 6)
- `architecture.png`: architecture diagram
- `screenshots/`: output screenshots from Colab
- `test_results.md`: the five test scenarios and their results
- `reflection_answers.md`: the eight reflection answers
- `requirements.txt`: packages used

## How to run
1. Get a free API key from console.groq.com.
2. Open `fitness_agent.ipynb` in Google Colab.
3. Click the key icon (Secrets), add `GROQ_API_KEY`, and turn on Notebook access.
4. Run all cells from top to bottom.

## Model used
The notebook asks Groq which models the key can use and picks one automatically. My run used `openai/gpt-oss-120b`.

## Architecture
![Architecture](architecture.png)

## Security
No API key is stored in this repository. The key is read from Colab Secrets at run time.

## Learning outcomes
- Connect to an LLM through an OpenAI-compatible API
- Define JSON schemas and use function calling
- Execute real functions and return results to the LLM
- Handle invalid input and errors safely
- Use Semantic Kernel plugins, `kernel.invoke()` and a prompt-based semantic function
