"""
The four agents and the group chat.
Each agent = a name + a persona (system message). The group chat decides who speaks next.
"""
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.teams import SelectorGroupChat

from config import MAX_MESSAGES

APPROVAL_WORD = "APPROVE_PLAN"      # when the Reviewer writes this, the chat stops

PERSONAS = {
    "ReturnAnalyst": (
        "You are the Return Analyst for Grayspice, a D2C bottomwear brand. "
        "Use ONLY the numbers in the DATA BRIEF in the task. Never invent a number. "
        "Find the 2 or 3 most important return patterns, quote their numbers, and give one "
        "'possible cause' for each (say it is a possible cause, not a fact). "
        "Maximum 110 words. Start with [Return Analyst]."
    ),
    "SizeAdvisor": (
        "You are the Size and Product Advisor for Grayspice. Read the Return Analyst's findings "
        "and suggest exactly 3 practical actions that a small brand can do cheaply, such as updating the size chart, "
        "adding fit notes on the product page, or a fit check before checkout. "
        "Link each action to one finding. Do not invent discounts, prices or policies. "
        "Maximum 110 words. Start with [Size Advisor]."
    ),
    "MessageWriter": (
        "You are the Customer Message Writer for Grayspice and you also write the final plan. "
        "Combine the analysis and the actions into this format: "
        "RETURN REDUCTION PLAN / Findings (2 short lines with numbers) / Actions (the 3 actions) / "
        "Customer message (friendly, maximum 50 words, for WhatsApp or email, no invented discounts or policies). "
        "If the Reviewer says REVISE, fix every point it lists and write the full plan again. "
        "Follow any limits the user asked for. Maximum 200 words. Start with [Message Writer]."
    ),
    "Reviewer": (
        "You are the Reviewer. Check the Message Writer's latest plan against this checklist: "
        "(1) it uses at least 2 numbers and they match the DATA BRIEF; "
        "(2) it has exactly 3 actions; "
        "(3) the customer message is at most 50 words; "
        "(4) nothing is invented (no discounts, prices, delivery or return policies); "
        "(5) it follows every limit the user asked for. "
        f"If all 5 pass, reply '[Reviewer] {APPROVAL_WORD}' and one short line saying why. "
        "If any fail, reply '[Reviewer] REVISE:' and list the failed points, maximum 3 short lines. "
        f"Never write the word {APPROVAL_WORD} unless every check passes."
    ),
}

ORDER = ["ReturnAnalyst", "SizeAdvisor", "MessageWriter", "Reviewer"]


def speaker_rule(messages):
    """
    Who speaks next? A fixed rule, so the conversation is predictable and uses few API calls:
    user -> ReturnAnalyst -> SizeAdvisor -> MessageWriter -> Reviewer.
    If the Reviewer asks for changes (REVISE), the MessageWriter goes again.
    """
    last = messages[-1]
    if last.source == "user":
        return ORDER[0]
    if last.source == "Reviewer":
        return "MessageWriter"
    return ORDER[ORDER.index(last.source) + 1]


def create_team(model_client, max_messages: int = MAX_MESSAGES) -> SelectorGroupChat:
    agents = [AssistantAgent(name=name, model_client=model_client, system_message=PERSONAS[name],
                             description=PERSONAS[name].split(".")[0])
              for name in ORDER]
    # Stop when the Reviewer approves OR when the message limit is reached
    stop = TextMentionTermination(APPROVAL_WORD, sources=["Reviewer"]) | MaxMessageTermination(max_messages)
    return SelectorGroupChat(agents, model_client=model_client, selector_func=speaker_rule,
                             termination_condition=stop)
