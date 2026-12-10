# Listing 6.15  A bounded agent loop with an approval step  (ch06/listing_06_15.py)
import json
from dataclasses import dataclass, field

from listing_06_13 import dispatch

WRITES = {"log_scouting"}  # tools that change records need a person's approval


@dataclass
class Run:
    answer: str = ""
    steps: list = field(default_factory=list)
    stopped: str = ""


def run_agent(model, task, approve, max_steps=5):
    """Ask the model for one step at a time until it answers or a limit is hit.

    model(history) returns {"tool": name, "arguments": {...}} or {"answer": text}."""
    history, run, seen = [{"role": "user", "content": task}], Run(), set()
    for _ in range(max_steps):
        step = model(history)
        if "answer" in step:
            run.answer = step["answer"]
            return run
        name, args = step["tool"], json.dumps(step["arguments"], sort_keys=True)
        if (name, args) in seen:  # the same call again means the agent is stuck
            run.stopped = f"repeated call to {name}"
            return run
        seen.add((name, args))
        if name in WRITES and not approve(name, args):
            result = json.dumps({"error": "a person declined this action"})
        else:
            result = dispatch(name, args)
        run.steps.append((name, args, result))
        history += [{"role": "assistant", "content": json.dumps(step)},
                    {"role": "tool", "content": result}]
    run.stopped = f"no answer after {max_steps} steps"
    return run


def scripted(*steps):
    """A stand-in model that plays back prepared steps, for testing the loop."""
    queue = list(steps)
    return lambda history: queue.pop(0)


if __name__ == "__main__":
    report = {"field_id": "F012", "plants_checked": 50, "plants_damaged": 14}
    task = "Log today's scouting for field F012: 14 of 50 plants damaged."
    for label, approve in [("approved", lambda n, a: True),
                           ("declined", lambda n, a: False)]:
        model = scripted({"tool": "log_scouting", "arguments": report},
                         {"answer": "Logged: 28% damaged, so act now."})
        run = run_agent(model, task, approve)
        saved = any('"saved": true' in result for _, _, result in run.steps)
        print(f"{label}: answer={run.answer!r}")
        print(f"   record actually saved: {saved}")
    looping = scripted(*[{"tool": "get_price",
                          "arguments": {"crop": "maize", "district": "Kafue"}}] * 5)
    run = run_agent(looping, "Price of maize in Kafue?", approve=None)
    print("stuck model:", run.stopped)
