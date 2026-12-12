"""
Offline check: runs the whole group chat with a FAKE model, so it needs no API key and no internet.
It proves that the agents, speaking order, REVISE loop, termination and logging all work.
(The real answers come from Groq when you run main.py.)
Run: python offline_check.py
"""
import asyncio

from autogen_ext.models.replay import ReplayChatCompletionClient

from main import run_request

PLAN = ("[Message Writer] RETURN REDUCTION PLAN\nFindings: size 36 has 34.1% returns.\n"
        "Actions: 1 update size chart 2 add fit notes 3 fit check at checkout\nCustomer message: Hi! Not sure about your size? Reply with your waist and we will help.")


async def main():
    happy = ReplayChatCompletionClient(["[Return Analyst] Size 36 returns 34.1%.", "[Size Advisor] Three actions.",
                                        PLAN, "[Reviewer] APPROVE_PLAN all checks pass."])
    await run_request("Why is size 36 returned so often?", "offline_happy", "Offline: approved first time", happy)

    revise = ReplayChatCompletionClient(["[Return Analyst] Findings.", "[Size Advisor] Actions.", "[Message Writer] draft 1",
                                         "[Reviewer] REVISE: 1. message too long.", PLAN, "[Reviewer] APPROVE_PLAN fixed."])
    await run_request("Plan to cut returns for Joggers please", "offline_revise", "Offline: one REVISE round", revise)

    limit = ReplayChatCompletionClient(["[Return Analyst] Findings.", "[Size Advisor] Actions.", PLAN])
    await run_request("Which product has most returns?", "offline_limit", "Offline: message limit 4", limit, 4)

    await run_request("size 99 returns please", "offline_invalid", "Offline: invalid input", happy)


asyncio.run(main())
