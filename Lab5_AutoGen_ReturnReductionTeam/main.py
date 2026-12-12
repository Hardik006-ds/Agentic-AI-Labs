"""
Lab 5: AutoGen multi-agent group chat - D2C Return Reduction Team (Grayspice)

Run all 5 test scenarios :  python main.py
Run your own request     :  python main.py "Why is size 36 returned so often?"
"""
import asyncio
import sys
from datetime import datetime
from pathlib import Path

from autogen_agentchat.base import TaskResult

from agents import create_team
from config import MAX_MESSAGES, create_model_client
from data_brief import build_brief, load_orders, validate_request

LOG_DIR = Path(__file__).parent / "logs"
OUT_DIR = Path(__file__).parent / "outputs"
LOG_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)

# The five test scenarios required by the lab: (id, scenario, request, max messages)
TESTS = [
    ("test1_simple", "Test 1: Simple task requiring agent collaboration",
     "Why is size 36 returned so often and what can we do about it?", MAX_MESSAGES),
    ("test2_complex", "Test 2: Complex task requiring multiple agent interactions",
     "Make a complete plan to reduce returns across all sizes, products and cities, and include a customer message.",
     MAX_MESSAGES),
    ("test3_feedback", "Test 3: Task requiring feedback and response refinement",
     "Plan to cut returns for Straight Fit Jeans. The customer message must be under 30 words and must not "
     "mention any discount or refund.", MAX_MESSAGES),
    ("test4a_empty", "Test 4a: Invalid input (empty)", "", MAX_MESSAGES),
    ("test4b_short", "Test 4b: Incomplete input (too short)", "help", MAX_MESSAGES),
    ("test4c_wrong_size", "Test 4c: Invalid input (size that does not exist)",
     "Reduce returns for size 99 trousers please", MAX_MESSAGES),
    ("test5_termination", "Test 5: Conversation termination (message limit of 4) and final response",
     "Which product has the most returns and how do we fix it?", 4),
]


def timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


async def run_request(request: str, test_id: str, title: str, client, max_messages: int = MAX_MESSAGES) -> dict:
    """Run one request through the multi-agent team and return a summary of what happened."""
    log = [f"{title}", f"Time: {timestamp()}", f"User request: {request!r}", f"Message limit: {max_messages}", ""]
    result = {"id": test_id, "title": title, "status": "ok", "messages": 0, "stop_reason": "", "tokens": 0}

    def show(text=""):
        print(text)
        log.append(text)

    show("=" * 70)
    show(title)
    show("=" * 70)
    show(f"User request: {request!r}")

    # 1. Python checks the input BEFORE any agent is called (saves API calls)
    df = load_orders()
    problem = validate_request(request, df)
    if problem:
        show(f"\nInput rejected: {problem}")
        show("No agents were called, so no API calls were used.")
        result.update(status="rejected", stop_reason="invalid input")
        (LOG_DIR / f"{test_id}.txt").write_text("\n".join(log), encoding="utf-8")
        return result

    # 2. Python prepares the facts, the agents only reason about them
    task = f"USER REQUEST: {request}\n\nDATA BRIEF (computed from the orders file):\n{build_brief(request, df)}"
    team = create_team(client, max_messages)
    final_plan = None
    try:
        async for item in team.run_stream(task=task):
            if isinstance(item, TaskResult):
                result["stop_reason"] = item.stop_reason or ""
                continue
            if item.source == "user":
                continue                                  # the task message (data brief) is saved in the log file
            result["messages"] += 1
            if item.models_usage:
                result["tokens"] += item.models_usage.prompt_tokens + item.models_usage.completion_tokens
            show(f"\n--- Message {result['messages']}: {item.source} ---\n{item.content}")
            if item.source == "MessageWriter":
                final_plan = item.content
    except Exception as error:                            # bad key, rate limit, no internet, model error
        result["status"] = "error"
        show(f"\nERROR ({type(error).__name__}): {error}")
        show("The run was stopped safely. Check your key, internet connection and Groq rate limits, then try again.")

    # 3. Consolidated final response = the Message Writer's latest plan
    if final_plan:
        approved = "APPROVE_PLAN" in result["stop_reason"]
        note = "approved by the Reviewer" if approved else "NOT reviewed (stopped before approval)"
        show(f"\n>>> FINAL RESPONSE ({note})\n{final_plan}")
        (OUT_DIR / f"final_plan_{test_id}.md").write_text(f"# {title}\n\nRequest: {request}\n\nStatus: {note}\n\n{final_plan}\n",
                                                          encoding="utf-8")
    elif result["status"] == "ok":
        show("\nNo final plan was produced.")
    show(f"\nStopped because: {result['stop_reason'] or 'n/a'}")
    show(f"Agent messages: {result['messages']} | Tokens used: {result['tokens']}")
    log.insert(4, f"Task sent to the team:\n{task}\n")
    (LOG_DIR / f"{test_id}.txt").write_text("\n".join(log), encoding="utf-8")
    return result


def print_summary(results: list):
    print("\n" + "=" * 70 + "\nSUMMARY OF ALL TESTS\n" + "=" * 70)
    lines = []
    for r in results:
        lines.append(f"{r['title']}\n   status: {r['status']} | agent messages: {r['messages']} | "
                     f"tokens: {r['tokens']} | stopped because: {r['stop_reason'] or 'n/a'}")
    print("\n".join(lines))
    (LOG_DIR / "summary.txt").write_text("\n".join(lines), encoding="utf-8")


async def main():
    try:
        client = create_model_client()
    except Exception as error:
        print(f"Could not start: {error}")
        return
    if len(sys.argv) > 1:                                  # one custom request
        await run_request(" ".join(sys.argv[1:]), "custom_request", "Custom request", client)
        return
    results = []
    for test_id, title, request, limit in TESTS:
        results.append(await run_request(request, test_id, title, client, limit))
    print_summary(results)


if __name__ == "__main__":
    asyncio.run(main())
