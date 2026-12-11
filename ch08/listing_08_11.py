# Listing 8.11  The agent: limits, approval and a log  (ch08/listing_08_11.py)
import asyncio
import json
import time

from mcp import Client

from listing_08_10 import server

WRITES = {"place_order"}  # tools that change something: a person must approve
SYSTEM = """You plan farm-input orders for the Kulima Trust. Use the tools to check
prices, stock and the rain forecast before ordering. Reply with JSON only: either
{"tool": name, "arguments": {...}} or {"answer": text}. Never exceed the budget.
Tools:
"""


class LLMPolicy:
    """Asks a chat model (Chapter 5's ChatAPI) for the next step as JSON."""

    def __init__(self, llm, tools):
        specs = "\n".join(f"- {t.name}{json.dumps(t.input_schema['properties'])}: "
                          f"{t.description}" for t in tools)
        self.llm, self.system = llm, SYSTEM + specs

    def __call__(self, history):
        transcript = "\n".join(f"{m['role']}: {m['content']}" for m in history)
        reply = self.llm.complete(self.system, transcript, json_mode=True).text
        # Read the first JSON object and ignore anything after it: models
        # sometimes add a second object or a note, which json.loads rejects
        action, _ = json.JSONDecoder().raw_decode(reply.strip())
        return action


async def run(task, make_model, approve, log, budget, max_steps=8):
    """Returns the answer and how the run ended. Every step goes to the log.
    The budget comes from the application, never from the model."""
    async with Client(server) as client:
        model = make_model((await client.list_tools()).tools)
        history, seen = [{"role": "user", "content": task}], set()
        for step in range(1, max_steps + 1):
            try:
                action = model(history)
            except (ValueError, KeyError, RuntimeError) as error:  # bad reply, budget
                return None, f"stopped: {error}"
            log.append({"step": step, "time": time.time(), **action})
            if "answer" in action:
                return action["answer"], "answered"
            name, args = action.get("tool"), dict(action.get("arguments", {}))
            if name == "place_order":
                args["budget_zmw"] = budget  # overrule whatever the model sent
            key = (name, json.dumps(args, sort_keys=True))
            if key in seen:
                return None, f"stopped: repeated {name}"
            seen.add(key)
            if name in WRITES and not approve(name, args):
                result = json.dumps({"error": "a person declined this order"})
            else:
                result = (await client.call_tool(name, args)).content[0].text
            log[-1]["result"] = result
            history += [{"role": "assistant", "content": json.dumps(action)},
                        {"role": "tool", "content": result}]
        return None, f"stopped: {max_steps} steps without an answer"


def scripted(*steps):
    queue = list(steps)
    return lambda tools: (lambda history: queue.pop(0))


if __name__ == "__main__":
    plan = scripted(
        {"tool": "get_prices", "arguments": {}},
        {"tool": "check_stock", "arguments": {"depot": "Chongwe"}},
        {"tool": "rain_forecast", "arguments": {"district": "Chongwe"}},
        {"tool": "place_order", "arguments": {
            "depot": "Chongwe", "budget_zmw": 20000,
            "items": {"compound_d": 8, "urea": 6, "maize_seed": 2}}},
        {"answer": "Ordered 8 Compound D, 6 urea (all in stock) and 2 seed; "
                   "rain from day 3, so collect this week."})
    log = []

    def approve(name, args):  # in the app: a button; here, print and agree
        print(f"APPROVAL NEEDED: {name} {args['items']}")
        return True

    task = "Inputs for 2 ha of maize at Chongwe, budget K20,000."
    answer, ended = asyncio.run(run(task, plan, approve, log, budget=20000))
    print(f"ended: {ended}\n" + "\n".join(
        f"  step {e['step']}: {e.get('tool', 'answer')} -> {e.get('result', '')[:44]}"
        for e in log))
