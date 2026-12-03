# LCA 2: Fitness Information Agent (Detailed Guide)

Hardik | Reg. No. 24215210 | BDA403-6N Agentic AI | CHRIST (Deemed to be University), Delhi NCR

## 1. What this project is
A small AI agent called FitBot. You ask it a fitness question in plain English. The LLM (served by Groq) decides whether a calculation is needed and which Python function to call. Python runs the function and gives back the exact result, and the LLM explains it in simple words.

The important idea is the split of work. The LLM understands language and chooses the tool. Python does the maths. This is why the numbers are always exact.

## 2. Files
- `fitness_agent.py`: the full agent as one Python script
- `fitness_agent.ipynb`: the same code as a Colab notebook, organised as Activities 1 to 6
- `architecture.png`: architecture diagram
- `screenshots/`: real Colab outputs from my run
- `test_results.md`: the five test scenarios with results
- `reflection_answers.md`: the eight reflection answers
- `requirements.txt`: `openai` and `semantic-kernel`
- `README.md`: short overview

## 3. How to run
**Colab (easiest):** open `fitness_agent.ipynb`, add `GROQ_API_KEY` in Colab Secrets (key icon) with Notebook access on, then run all cells from the top.

**Your own computer:**
1. `pip install openai semantic-kernel`
2. Get a free key at console.groq.com
3. Set it as an environment variable: `export GROQ_API_KEY=your_key` (Windows PowerShell: `$env:GROQ_API_KEY="your_key"`)
4. `python fitness_agent.py`

The key is never written in any file in this repository.

## 4. How it works, step by step
1. **Connection.** The OpenAI Python SDK is pointed at Groq's OpenAI-compatible address, `https://api.groq.com/openai/v1`. The code asks Groq which models the key can use and picks the first available one from a short list, because model names change over time. My run used `openai/gpt-oss-120b`.
2. **Three native functions.**
   - `calculate_bmi(weight_kg, height_cm)`: BMI = weight / height in metres squared, plus a category (Underweight, Normal weight, Overweight, Obese).
   - `convert_units(value, from_unit, to_unit)`: kg and lb, cm and inch, cm and ft, km and mile.
   - `calculate_activity_duration(distance_km, speed_kmph)`: time = distance / speed, returned in minutes and as text.
3. **JSON schemas.** Each function has a schema with a name, a description and its parameters. The LLM reads these to decide which tool fits the question.
4. **Agent loop.**
   - Validate the question (not empty, under 500 characters).
   - Send the question, a system prompt and the schemas to the LLM.
   - If the LLM asks for a function, Python runs it and sends the result back as a tool message.
   - Repeat for at most 4 rounds, then return the final answer.
5. **Error handling.**
   - A bad value (negative, not a number, unrealistic) raises a `ValueError` inside the function. `execute_tool` catches it and returns an error message to the LLM, which explains it to the user.
   - Rate limit and other API errors are caught and shown as friendly messages.
   - An unknown function name or broken arguments also return an error and never crash the agent.
6. **Semantic Kernel.**
   - A `FitnessPlugin` wraps the same three functions with `@kernel_function`.
   - `kernel.invoke(plugin_name, function_name, ...)` runs them (native functions need no API key).
   - A prompt-based semantic function, `interpret_results`, asks the LLM to explain the numbers.
   - `fitness_report()` runs the native functions for exact numbers, then the semantic function for the explanation, and prints a combined report.

## 5. Architecture
![Architecture](architecture.png)

## 6. Test results (from my Colab run)
| Scenario | What happened |
|---|---|
| 1. Single function | Chose `calculate_bmi`. BMI 22.7, Normal weight. |
| 2. Multiple functions | Chose `calculate_activity_duration` (45 min) then `convert_units` (3.73 miles). |
| 3. Invalid input (-70 kg) | The LLM noticed the negative weight itself and asked for a valid value. No function was called. |
| 4. Missing information | Asked for weight and height. No function was called. |
| 5. Out of scope (cricket) | Politely declined. No function was called. |

Details and screenshots: `test_results.md` and the `screenshots/` folder.

## 6.1 An honest note on Test 3
The negative weight was caught by the LLM, not by my Python check. The Python check (weight must be greater than 0) is still in the code as a second layer, so a bad value that reaches a function is still rejected.

## 7. Viva quick points
- The LLM only chooses the function and its arguments. Python executes it.
- JSON schemas are how the LLM knows what tools exist.
- `tool_choice="auto"` lets the model decide whether a tool is needed at all.
- Native functions give exact, repeatable results. Semantic functions are prompts, so wording can vary.
- `kernel.invoke()` runs a registered function by plugin name and function name.
- The loop stops after 4 rounds so it can never run forever.

## 8. Limitations and improvements
Free-tier rate limits, no memory between questions, and the model may occasionally pick a wrong tool. Possible improvements are conversation memory, more tools (calories, heart-rate zones) and automatic tests that check which function was chosen.

## 9. Security
No API key or confidential information is stored in this repository.
