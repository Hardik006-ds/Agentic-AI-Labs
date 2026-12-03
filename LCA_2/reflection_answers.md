# Activity 6: Reflection Answers (draft, reword in your own words)

The questions were not pasted in the chat, so these are written for the eight standard topics of this activity. Match each to your sheet's numbering.

1. **How did the LLM decide which function to call?**
   It read the JSON schema of each function (name, description and parameters) and matched them to the user's question. A weight and height pointed to `calculate_bmi`, a distance and speed pointed to `calculate_activity_duration`. With `tool_choice="auto"` the model decides by itself whether a tool is needed at all.

2. **Why must the real function result be sent back to the LLM?**
   The LLM cannot calculate reliably and does not run code. Python produces the exact number and it goes back as a `role="tool"` message. The LLM then writes the final answer from that real value, so the answer is accurate and not guessed.

3. **How did you handle invalid input?**
   There are two layers. First, the agent rejects empty or very long questions before calling the API. Second, each function checks that its values are numbers, positive and in a realistic range, and raises a `ValueError` if not. `execute_tool` catches it and returns `{"error": ...}` to the LLM, which explains the problem and asks for corrected input. In my Test 3 (weight of -70 kg) the LLM spotted the negative value itself and asked for a valid weight without calling the function, so the Python check acted as a backup.

4. **What happens when information is missing?**
   The system prompt tells the LLM to ask for any missing number instead of guessing. For "Calculate my BMI" it should ask for weight and height and call no function.

5. **How does the agent handle out-of-scope questions?**
   The system prompt limits it to BMI, unit conversion, activity duration and general fitness information. For something like a cricket question it politely refuses and calls no function.

6. **What is the difference between a native function and a semantic function in Semantic Kernel?**
   A native function is normal Python code that gives exact, repeatable results (BMI, conversions). A semantic function is a prompt sent to the LLM, so it is good for explaining and writing but its wording can vary. The final report uses both: native for numbers, semantic for interpretation.

7. **What is the role of `kernel.invoke()`?**
   It runs a registered function by plugin name and function name, passing the arguments. It gives one common way to call native and semantic functions, and the result of one can be fed into the next.

8. **What limitations or improvements do you see?**
   The free tier has rate limits, the model may sometimes pick a wrong tool, and the agent has no memory between questions. Improvements: add conversation memory, more tools (calories, heart-rate zones), and tests that check the chosen function automatically.
