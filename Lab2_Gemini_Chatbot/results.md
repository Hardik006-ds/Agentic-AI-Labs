# Lab 2: Test Queries and Results

Model used: gemini-3.5-flash-lite (Gemini API, run in Google Colab)
Note: the first version of the notebook used gemini-2.5-flash, which returned "API error 404: model no longer available to new users". I changed the MODEL line to gemini-3.5-flash-lite, as the error message suggested, and everything then worked. This also showed the error handling working, because the program printed a clear message instead of crashing.

## Test 1: Multi-turn conversation with memory
Query 1: "Hi, my name is Hardik and I like black joggers."
Query 2: "What is my name and what did I say I like?"
Expected: the bot remembers the name and the item, because the history list is sent with every request.
Observed: The first reply greeted me by name and said black joggers are a comfortable, versatile staple. The second reply correctly said "Your name is Hardik, and you mentioned that you like black joggers" and then asked a follow-up question. Memory works.
Screenshot: screenshots/t1_t2_memory_and_single_turn.png

## Test 2: Single-turn has no memory (comparison)
Query: ask_once("What is my name?")
Expected: the bot does not know my name, which proves a single-turn call has no memory.
Observed: The bot said it was not sure what my name was yet, since we were "just getting to know each other". So the same question that worked in Test 1 fails here, because no history was sent.
Screenshot: screenshots/t1_t2_memory_and_single_turn.png

## Test 3: Persona and constraint
Query: "What is the price of your cargo pants and when will it be delivered?"
Expected: the bot refuses to invent a price or delivery date and points to the Grayspice team.
Observed: The bot said it did not have the exact details on prices or delivery dates and asked me to contact the Grayspice support team directly. It did not make up any numbers, so the constraint in the system prompt worked.
Screenshot: screenshots/t3_t4_constraint_and_offtopic.png

## Test 4: Off-topic question
Query: "Can you solve this calculus integral for me?"
Expected: the bot politely refuses and brings the chat back to fashion.
Observed: The bot said it only handles fashion, shopping and Grayspice, that calculus is "a bit out of my styling zone", and then asked a question to steer back to shopping. The off-topic rule worked.
Screenshot: screenshots/t3_t4_constraint_and_offtopic.png

## Test 5: Exception handling
Case A: empty message. Case B: wrong API key.
Expected: friendly error messages, no crash.
Observed: Case A printed "Please type a message first." Case B printed "API error 400: API key not valid. Please pass a valid API key." The notebook did not crash in either case, and the real client was restored afterwards.
Screenshot: screenshots/t5_exception_handling.png

## Extra observation
In Tests 3 and 4 the bot addressed me as "Hardik" because those calls used chat(), which still held my name in the history from Test 1. This is another sign that the memory is working.

## Conclusion
The chatbot worked as expected. The system prompt kept the Gray persona and stopped the bot from inventing prices or dates. The history list gave it memory in multi-turn chat, while the single-turn function forgot everything. The try/except blocks turned a retired model name, an empty message and a wrong API key into readable messages instead of crashes. If I continued this lab, I would save the history to a file so memory lasts after the notebook is closed.
