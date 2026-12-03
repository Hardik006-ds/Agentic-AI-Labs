"""
LCA 2: Fitness Information Agent (Groq + function calling + Semantic Kernel)
Hardik | 24215210 | BDA403-6N Agentic AI

Run:  pip install openai semantic-kernel
      set the environment variable GROQ_API_KEY (never put the key in this file)
      python fitness_agent.py
"""
import os
import json
import asyncio
import openai
from openai import OpenAI
from typing import Annotated
from openai import AsyncOpenAI
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import OpenAIChatCompletion, OpenAIChatPromptExecutionSettings
from semantic_kernel.functions import kernel_function, KernelArguments

# ===== Activity 1: connection =====

GROQ_BASE_URL = "https://api.groq.com/openai/v1"   # Groq's OpenAI-compatible address
client = OpenAI(api_key=os.environ["GROQ_API_KEY"], base_url=GROQ_BASE_URL)

# Model names on Groq change over time, so ask Groq which models your key can use
available = [m.id for m in client.models.list().data]
PREFERRED = ["llama-3.3-70b-versatile", "openai/gpt-oss-120b", "openai/gpt-oss-20b",
             "llama-3.1-8b-instant", "qwen/qwen3-32b"]
MODEL = next((m for m in PREFERRED if m in available), None)
if MODEL is None:
    print("None of the preferred models found. Set MODEL by hand from this list:", available)
else:
    print("Using model:", MODEL)
try:
    r = client.chat.completions.create(model=MODEL, messages=[{'role': 'user', 'content': 'Say hello in one short sentence.'}])
    print(r.choices[0].message.content)
except Exception as e:
    print('Connection failed:', e)

# ===== Activity 3: native functions, schemas, agent =====
# ---------- Three native Python functions (these do the real calculations) ----------

def to_number(value, name):
    """Convert a value to a float and make sure it is a positive number."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number, but got '{value}'.")
    if number <= 0:
        raise ValueError(f"{name} must be greater than 0, but got {number}.")
    return number


def calculate_bmi(weight_kg, height_cm):
    """BMI = weight (kg) / height (m) squared."""
    weight = to_number(weight_kg, "weight_kg")
    height = to_number(height_cm, "height_cm")
    if not 10 <= weight <= 500:
        raise ValueError("weight_kg should be between 10 and 500.")
    if not 50 <= height <= 260:
        raise ValueError("height_cm should be between 50 and 260.")
    bmi = weight / ((height / 100) ** 2)
    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal weight"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"
    return {"bmi": round(bmi, 1), "category": category}


UNIT_ALIASES = {
    "kg": "kg", "kgs": "kg", "kilogram": "kg", "kilograms": "kg",
    "lb": "lb", "lbs": "lb", "pound": "lb", "pounds": "lb",
    "cm": "cm", "centimeter": "cm", "centimeters": "cm", "centimetre": "cm", "centimetres": "cm",
    "inch": "inch", "inches": "inch", "in": "inch",
    "ft": "ft", "foot": "ft", "feet": "ft",
    "km": "km", "kilometer": "km", "kilometers": "km", "kilometre": "km", "kilometres": "km",
    "mile": "mile", "miles": "mile", "mi": "mile",
}
CONVERSION_FACTORS = {
    ("kg", "lb"): 2.20462, ("lb", "kg"): 1 / 2.20462,
    ("cm", "inch"): 1 / 2.54, ("inch", "cm"): 2.54,
    ("cm", "ft"): 1 / 30.48, ("ft", "cm"): 30.48,
    ("km", "mile"): 0.621371, ("mile", "km"): 1.609344,
}


def convert_units(value, from_unit, to_unit):
    """Convert between kg/lb, cm/inch/ft and km/mile."""
    number = to_number(value, "value")
    a = UNIT_ALIASES.get(str(from_unit).strip().lower())
    b = UNIT_ALIASES.get(str(to_unit).strip().lower())
    if a is None or b is None or (a, b) not in CONVERSION_FACTORS:
        raise ValueError(f"Cannot convert '{from_unit}' to '{to_unit}'. "
                         "Supported: kg<->lb, cm<->inch, cm<->ft, km<->mile.")
    return {"original": f"{number} {a}", "converted": f"{round(number * CONVERSION_FACTORS[(a, b)], 2)} {b}"}


def calculate_activity_duration(distance_km, speed_kmph):
    """Time needed = distance / speed."""
    distance = to_number(distance_km, "distance_km")
    speed = to_number(speed_kmph, "speed_kmph")
    if speed > 60:
        raise ValueError("speed_kmph above 60 is not realistic for walking, jogging or running.")
    minutes = distance / speed * 60
    hours, mins = divmod(round(minutes), 60)
    text = f"{hours} h {mins} min" if hours else f"{mins} min"
    return {"duration_minutes": round(minutes, 1), "duration_text": text}

# ---------- A JSON schema for each function (this is what the LLM reads) ----------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculate_bmi",
            "description": "Calculate Body Mass Index (BMI) and its category from weight in kg and height in cm.",
            "parameters": {
                "type": "object",
                "properties": {
                    "weight_kg": {"type": "number", "description": "Body weight in kilograms"},
                    "height_cm": {"type": "number", "description": "Height in centimeters"},
                },
                "required": ["weight_kg", "height_cm"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "convert_units",
            "description": "Convert a measurement between kg and lb, cm and inch, cm and ft, or km and mile.",
            "parameters": {
                "type": "object",
                "properties": {
                    "value": {"type": "number", "description": "The number to convert"},
                    "from_unit": {"type": "string", "description": "Unit to convert from, e.g. kg, lb, cm, inch, ft, km, mile"},
                    "to_unit": {"type": "string", "description": "Unit to convert to, e.g. kg, lb, cm, inch, ft, km, mile"},
                },
                "required": ["value", "from_unit", "to_unit"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_activity_duration",
            "description": "Calculate how long a walk, jog or run takes from distance in km and speed in km/h.",
            "parameters": {
                "type": "object",
                "properties": {
                    "distance_km": {"type": "number", "description": "Distance in kilometers"},
                    "speed_kmph": {"type": "number", "description": "Average speed in kilometers per hour"},
                },
                "required": ["distance_km", "speed_kmph"],
            },
        },
    },
]

# Map the function name (a string from the LLM) to the real Python function
TOOL_FUNCTIONS = {
    "calculate_bmi": calculate_bmi,
    "convert_units": convert_units,
    "calculate_activity_duration": calculate_activity_duration,
}

# ---------- The agent ----------
SYSTEM_PROMPT = (
    "You are FitBot, a fitness information assistant. "
    "You have three tools: calculate_bmi, convert_units and calculate_activity_duration. "
    "Always use a tool for any calculation and never calculate numbers yourself. "
    "If a number you need is missing, ask the user for it instead of guessing. "
    "If the question is not about BMI, unit conversion, activity duration or general fitness information, "
    "politely say you cannot help with that. "
    "If a tool returns an error, explain it in simple words and ask for corrected input. "
    "Give general information only, not medical advice. Keep answers short."
)
MAX_ROUNDS = 4   # stop the loop after 4 rounds so it can never run forever


def execute_tool(name, arguments_json):
    """Run the Python function the LLM selected and return its REAL result (or an error)."""
    if name not in TOOL_FUNCTIONS:
        return {"error": f"Unknown function '{name}'."}
    try:
        arguments = json.loads(arguments_json or "{}")
    except json.JSONDecodeError:
        return {"error": "The function arguments were not valid JSON."}
    try:
        return TOOL_FUNCTIONS[name](**arguments)
    except (ValueError, TypeError) as e:     # bad value, missing or extra argument
        return {"error": str(e)}


def run_agent(user_query, verbose=True):
    # Basic input validation
    if not isinstance(user_query, str) or not user_query.strip():
        return "Please type a question first."
    if len(user_query) > 500:
        return "Your question is too long. Please keep it under 500 characters."

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query},
    ]

    for _ in range(MAX_ROUNDS):
        try:
            response = client.chat.completions.create(
                model=MODEL, messages=messages, tools=TOOLS, tool_choice="auto", temperature=0
            )
        except openai.RateLimitError:
            return "The free API limit was reached. Please wait a minute and try again."
        except openai.APIError as e:
            return f"API error: {e}"
        except Exception as e:
            return f"Something went wrong: {e}"

        message = response.choices[0].message

        # No tool requested: this is the final answer
        if not message.tool_calls:
            return message.content

        # The LLM chose one or more functions: remember its request, then run each one
        messages.append({
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [
                {"id": c.id, "type": "function",
                 "function": {"name": c.function.name, "arguments": c.function.arguments}}
                for c in message.tool_calls
            ],
        })
        for call in message.tool_calls:
            result = execute_tool(call.function.name, call.function.arguments)
            if verbose:
                print(f"[LLM selected] {call.function.name}({call.function.arguments})")
                print(f"[Python result] {result}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})

    return "I could not finish this request. Please try a simpler question."

# ===== Activity 4: Semantic Kernel =====

# 1. Create a Kernel instance
kernel = Kernel()

# Connect the kernel to Groq through the OpenAI-compatible interface (used by the semantic function)
kernel.add_service(
    OpenAIChatCompletion(
        service_id="groq",
        ai_model_id=MODEL,
        async_client=AsyncOpenAI(api_key=os.environ["GROQ_API_KEY"], base_url=GROQ_BASE_URL),
    )
)

# 2. Register the three native functions as a plugin
class FitnessPlugin:
    """Wraps the same Python functions so that the Kernel can run them."""

    @kernel_function(name="calculate_bmi", description="Calculate BMI and its category.")
    def bmi(self, weight_kg: Annotated[float, "Weight in kg"], height_cm: Annotated[float, "Height in cm"]) -> str:
        return json.dumps(calculate_bmi(weight_kg, height_cm))

    @kernel_function(name="convert_units", description="Convert kg/lb, cm/inch/ft or km/mile.")
    def convert(self, value: Annotated[float, "Number to convert"],
                from_unit: Annotated[str, "Unit to convert from"],
                to_unit: Annotated[str, "Unit to convert to"]) -> str:
        return json.dumps(convert_units(value, from_unit, to_unit))

    @kernel_function(name="calculate_activity_duration", description="Time needed for a distance at a speed.")
    def duration(self, distance_km: Annotated[float, "Distance in km"],
                 speed_kmph: Annotated[float, "Speed in km/h"]) -> str:
        return json.dumps(calculate_activity_duration(distance_km, speed_kmph))


kernel.add_plugin(FitnessPlugin(), plugin_name="FitnessPlugin")
print("Plugin registered:", list(kernel.plugins["FitnessPlugin"].functions.keys()))

# 4. A prompt-based SEMANTIC function that interprets the numbers
INTERPRET_PROMPT = """You are a friendly fitness information assistant.
Below are results computed by Python functions. Explain what they mean in simple words,
in at most 5 sentences. Do not change any numbers. Give general information, not medical advice.

Results:
{{$results}}
"""

interpret = kernel.add_function(
    plugin_name="FitnessSemantic",
    function_name="interpret_results",
    prompt=INTERPRET_PROMPT,
    prompt_execution_settings=OpenAIChatPromptExecutionSettings(service_id="groq", max_tokens=300, temperature=0.3),
)

# 5. Connect native and semantic functions to generate a final report
async def fitness_report(weight_kg, height_cm, distance_km, speed_kmph):
    # Native functions: exact calculations
    bmi = await kernel.invoke(plugin_name="FitnessPlugin", function_name="calculate_bmi",
                              weight_kg=weight_kg, height_cm=height_cm)
    pounds = await kernel.invoke(plugin_name="FitnessPlugin", function_name="convert_units",
                                 value=weight_kg, from_unit="kg", to_unit="lb")
    duration = await kernel.invoke(plugin_name="FitnessPlugin", function_name="calculate_activity_duration",
                                   distance_km=distance_km, speed_kmph=speed_kmph)

    results = (f"BMI result: {bmi}\nWeight in pounds: {pounds}\n"
               f"Time for {distance_km} km at {speed_kmph} km/h: {duration}")

    # Semantic function: the LLM explains the numbers
    interpretation = await kernel.invoke(interpret, KernelArguments(results=results))

    print("===== FITNESS REPORT =====")
    print(results)
    print("\n--- Interpretation (semantic function) ---")
    print(interpretation)



async def native_demo():
    for fn, kw in [('calculate_bmi', dict(weight_kg=72, height_cm=178)),
                   ('convert_units', dict(value=72, from_unit='kg', to_unit='lb')),
                   ('calculate_activity_duration', dict(distance_km=5, speed_kmph=8))]:
        print(fn, await kernel.invoke(plugin_name='FitnessPlugin', function_name=fn, **kw))

# ===== Activity 5: tests =====
# Activity 5: five test scenarios
TEST_CASES = [
    ("1. Single function", "I weigh 72 kg and I am 178 cm tall. What is my BMI?"),
    ("2. Multiple functions", "I jog 6 km at 8 km/h. How long will it take, and what is 6 km in miles?"),
    ("3. Invalid numerical input", "My weight is -70 kg and my height is 175 cm. Calculate my BMI."),
    ("4. Missing information", "Calculate my BMI."),
    ("5. Outside the agent's functionality", "Who won the last cricket world cup?"),
]

for title, query in TEST_CASES:
    print("=" * 70)
    print(title)
    print("USER:", query)
    print("-" * 70)
    print("FINAL ANSWER:", run_agent(query))
    print()

async def sk_main():
    await native_demo()
    await fitness_report(72, 178, 5, 8)


if __name__ == '__main__':
    print('Sample:', run_agent('I weigh 72 kg and I am 178 cm tall. Calculate my BMI.'))
    asyncio.run(sk_main())
