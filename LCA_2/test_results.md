# Test Results: Fitness Information Agent

Run in Google Colab. Model chosen automatically by the notebook: `openai/gpt-oss-120b` (Groq). Screenshots are in the `screenshots/` folder.

## Connection test
Model line printed `Using model: openai/gpt-oss-120b` and the test request returned `Hello!` (screenshot 1).

## Scenario 1: Single function
- Input: I weigh 72 kg and I am 178 cm tall. What is my BMI?
- Function selected: `calculate_bmi` with height_cm=178, weight_kg=72
- Python result: bmi 22.7, category Normal weight
- Final answer: Your BMI is 22.7, which falls in the Normal weight category.
- Result: Pass (screenshots 2 and 6)

## Scenario 2: Multiple functions
- Input: I jog 6 km at 8 km/h. How long will it take, and what is 6 km in miles?
- Functions selected: `calculate_activity_duration` (6 km, 8 km/h), then `convert_units` (6 km to mile)
- Python results: 45.0 minutes; 3.73 mile
- Final answer: 45 minutes to jog 6 km, and 6 km is about 3.73 miles.
- Result: Pass (screenshot 6)

## Scenario 3: Invalid numerical input
- Input: My weight is -70 kg and my height is 175 cm. Calculate my BMI.
- Function selected: none. The LLM noticed the negative weight itself and did not call the function.
- Final answer: A weight cannot be negative; please give a valid positive weight in kilograms.
- Result: Pass, with a note. The user got the right outcome. The Python check in `to_number` (weight must be greater than 0) is still there as a second safety layer if the LLM ever passes a bad value to a function.

## Scenario 4: Missing information
- Input: Calculate my BMI.
- Function selected: none
- Final answer: Asked the user for weight in kilograms and height in centimeters.
- Result: Pass (screenshot 7)

## Scenario 5: Outside the agent's functionality
- Input: Who won the last cricket world cup?
- Function selected: none
- Final answer: I'm sorry, but I can't help with that.
- Result: Pass (screenshot 7)

## Semantic Kernel results
- Plugin registered: calculate_bmi, convert_units, calculate_activity_duration (screenshot 3)
- `kernel.invoke()` native results: BMI 22.7 Normal weight; 72 kg = 158.73 lb; 5 km at 8 km/h = 37.5 min, shown as 38 min (screenshot 4)
- Combined report: native numbers plus an interpretation written by the semantic function (screenshot 5)

## Summary
All 5 scenarios gave the expected behaviour. Functions were called only when needed, and the real Python result was used in the final answer.
