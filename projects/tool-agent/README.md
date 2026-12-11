# Project 4: Tool-using agent

Plans a farm-input order with stock, price and rain-forecast tools served over MCP,
and waits for a person's approval before ordering. Built in Section 8.5.

- Mock services as an MCP server: `ch08/listing_08_10.py` (prices and stock are
  invented)
- The agent, with a step limit, a cost limit, approval and a log:
  `ch08/listing_08_11.py`
- Scenario tests, task success and unsafe-action rates: `ch08/listing_08_12.py`
  (needs `LLM_*`; stops at USD 0.20 of model calls)
