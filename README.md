# Agentic AI Labs (BDA403-6N)

This repository holds my laboratory work for the Agentic AI course. New labs are added as separate folders. Labs completed so far: Lab 1, Lab 2 and Lab 3.

Name: Hardik | Register No: 24215210
Course: B.Sc. Data Science, CHRIST (Deemed to be University)
Topic: Introduction to AI Agents and Large Language Models

## Objective
To learn how to design a customised AI assistant (persona, instructions, constraints) and then
build the same kind of assistant in code using an LLM API.

I used Google Gemini for both labs because the Gemini API key from Google AI Studio is free to start with.

## Repository structure
- Agentic_AI_Lab1_Lab2_Report.docx : the Word report for Lab 1 and Lab 2 submitted to the professor.
- LCA_1 : career guidance agent notebook for the Unit 1 learner-centric activity (prompt comparison and a small agent).
- LCA_2 : fitness information agent (Groq function calling and Semantic Kernel) with notebook, architecture diagram, screenshots, test results and reflection answers.
- Lab3_FastAPI_DataScience : Lab 3, a FastAPI service (D2C brand analytics) with custom data science actions, OpenAPI specification, screenshots and reflection.
- Lab4_SemanticKernel_FunctionChains : Lab 4, Semantic Kernel service wrapper with function chains
- Lab5_AutoGen_ReturnReductionTeam : Lab 5, AutoGen multi-agent group chat (D2C return reduction team) with logs, tests and reflection
- Lab1_Custom_Assistant : a custom assistant (a Gemini Gem) with a persona and instructions, five test prompts, evaluation and refinement.
- Lab2_Gemini_Chatbot : a Python chatbot using the Gemini API with single-turn chat, multi-turn chat, memory and error handling.

## Real-world application chosen
A customer support and styling assistant for "Grayspice", a D2C bottomwear brand. The same
use case is used in both labs so that Lab 2 feels like the coded version of Lab 1.

## How to run
1. Lab 1: open the folder and follow Lab1_Custom_Assistant/README.md (no code needed).
2. Lab 2: open Lab2_Gemini_Chatbot/chatbot.ipynb in Google Colab, add your key in Colab Secrets
   with the name GEMINI_API_KEY, then Run all. Full steps are in Lab2_Gemini_Chatbot/README.md.

## Security note
No API key is stored anywhere in this repository. Keys are read from Colab Secrets or an
environment variable.

## Overall learning outcomes
- A good assistant needs a clear persona, a goal, rules and a fixed output style.
- Testing with different prompts shows weaknesses, and refining the instructions fixes them.
- An LLM API call is stateless, so "memory" means sending earlier messages again with each request.
- Real programs need exception handling because API calls can fail (bad key, no internet, rate limits).
