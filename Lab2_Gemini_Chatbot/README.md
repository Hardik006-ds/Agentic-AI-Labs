# Lab 2: Chatbot with the Gemini API in Python

## Aim
Build an AI assistant in Python using an LLM API, with secure key handling, single-turn and
multi-turn chat, conversational memory and basic exception handling.

## Why Gemini
The lab mentions the OpenAI API, but the Gemini API gives a free key from Google AI Studio and
works the same way: send messages, get a reply. The concepts (client, system prompt, roles,
history, exceptions) are identical.

## Get the API key
1. Go to aistudio.google.com and sign in.
2. Click "Get API key", then "Create API key".
3. Copy it. Never paste it into code or GitHub.

## How to run in Google Colab (recommended)
1. Upload chatbot.ipynb to colab.research.google.com.
2. Click the key icon (Secrets) on the left, add a secret named GEMINI_API_KEY, paste your key
   and switch on "Notebook access".
3. Click Runtime, then Run all.

## How to run locally
```
pip install -r requirements.txt
export GEMINI_API_KEY="your key"     # Windows: set GEMINI_API_KEY=your key
python chatbot.py
```

## How the code works (short)
- Client: `genai.Client(api_key=...)` connects to Gemini.
- System prompt: the persona and rules, same idea as the Gem instructions in Lab 1.
- Single-turn: `ask_once()` sends one question. The model forgets it right after.
- Multi-turn and memory: `chat()` keeps a `history` list with roles "user" and "model" and sends
  the full list every time. That is how the bot remembers your name or earlier questions.
- Memory limit: only the last 10 messages are kept so the request does not grow forever.
- Exception handling: try/except catches API errors (wrong key, rate limit) and general errors
  (no internet), and empty input is checked before calling the API.

## Files
- chatbot.ipynb : the Colab notebook (main submission)
- chatbot.py : the same code as a plain Python script
- requirements.txt : the one library needed
- results.md : test queries and observations
- screenshots/ : output screenshots

## Learning outcomes
- LLM APIs are stateless, memory is something we build by resending history.
- A system prompt controls persona and rules in code, just like Gem instructions in the UI.
- Secrets belong in Colab Secrets or environment variables, never in the repository.
- try/except makes the program friendly when something fails instead of crashing.
