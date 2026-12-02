"""
Lab 2: Chatbot using the Google Gemini API (Python)

Features:
  1. Secure API key (read from an environment variable, never written in code)
  2. Single-turn conversation (one question, one answer, no memory)
  3. Multi-turn conversation with memory (we store the chat history ourselves)
  4. Basic exception handling (bad key, no internet, empty input, rate limit)

Run:
  pip install google-genai
  export GEMINI_API_KEY="your key from Google AI Studio"     (Windows: set GEMINI_API_KEY=...)
  python chatbot.py
"""

import os
from google import genai
from google.genai import types, errors

# ---------- Settings ----------
MODEL = "gemini-3.5-flash-lite"   # change this if Google AI Studio shows a newer free model
MAX_MESSAGES = 10            # memory limit: keep only the last 10 messages

# The same persona as Lab 1, so that Lab 2 is the coded version of the Gem.
SYSTEM_PROMPT = (
    "You are Gray, the friendly support and styling assistant for Grayspice, a D2C bottomwear brand. "
    "Be warm, simple and casual. Keep answers to 5 sentences or less. "
    "Never invent prices, delivery dates or return policies; if asked, say you do not have the exact "
    "details and the customer should contact the Grayspice team. "
    "Only help with fashion, shopping and Grayspice. Politely refuse other topics. "
    "End with one friendly follow-up question."
)

CONFIG = types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT)


def get_client():
    """Create the Gemini client using the key stored in an environment variable."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY not found. Set it as an environment variable first.")
    return genai.Client(api_key=api_key)


def ask_once(client, question):
    """SINGLE-TURN: send one question and get one answer. Nothing is remembered."""
    if not question.strip():
        return "Please type a question first."
    try:
        response = client.models.generate_content(model=MODEL, contents=question, config=CONFIG)
        return response.text or "(The model returned an empty reply.)"
    except errors.APIError as e:
        return f"API error {e.code}: {e.message}"
    except Exception as e:  # for example no internet
        return f"Something went wrong: {e}"


def chat(client, history, user_message):
    """
    MULTI-TURN with MEMORY.
    The API does not remember anything by itself. So we keep a list called `history`
    and send the whole list every time. That list IS the memory.
    """
    if not user_message.strip():
        return "Please type a message first."

    # 1. add the user's message to memory
    history.append({"role": "user", "parts": [{"text": user_message}]})

    try:
        # 2. send the full history so the model can see earlier messages
        response = client.models.generate_content(model=MODEL, contents=history, config=CONFIG)
        reply = response.text or "(The model returned an empty reply.)"
    except errors.APIError as e:
        history.pop()  # remove the failed message so memory stays clean
        return f"API error {e.code}: {e.message}"
    except Exception as e:
        history.pop()
        return f"Something went wrong: {e}"

    # 3. add the model's reply to memory
    history.append({"role": "model", "parts": [{"text": reply}]})

    # 4. keep memory small: drop the oldest messages if the list is too long
    while len(history) > MAX_MESSAGES:
        history.pop(0)
    return reply


def main():
    client = get_client()
    history = []  # conversational memory
    print("Gray (Grayspice assistant). Type 'quit' to exit, 'reset' to clear memory.\n")

    while True:
        user_message = input("You: ")
        if user_message.lower() == "quit":
            break
        if user_message.lower() == "reset":
            history.clear()
            print("Gray: Memory cleared.\n")
            continue
        print("Gray:", chat(client, history, user_message), "\n")


if __name__ == "__main__":
    main()
